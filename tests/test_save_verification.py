"""A save that CST accepts but does not write is reported as an error (MCP 24)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from cst_mcp.config import CSTConfig
from cst_mcp.cst_client import CSTClient
from cst_mcp.session import CSTSession
from cst_mcp.tools import project as project_tools

OLD_NS = 1_700_000_000 * 10**9  # files from the create, long before the save


class FakeProject:
    """Project fake whose save writes both files, only one, nothing, or raises."""

    def __init__(self, path: Path, mode: str = "write") -> None:
        self.path = path
        self.mode = mode
        self.calls: list[str | None] = []
        self.model3d = SimpleNamespace(is_solver_running=lambda **kw: False)

    def filename(self) -> str:
        return str(self.path)

    def save(self, path: str = "") -> None:
        self.calls.append(path or None)
        if self.mode == "raise":
            raise RuntimeError("Failed to save project.")
        if self.mode == "nothing":
            return
        cst, history = CSTSession._project_files(path or str(self.path))
        if self.mode in ("write", "cst_only"):
            cst.write_text(f"save {len(self.calls)}", encoding="utf-8")
        if self.mode in ("write", "history_only"):
            history.parent.mkdir(parents=True, exist_ok=True)
            history.write_text('{"history": []}', encoding="utf-8")


def _created_project(tmp_path: Path) -> Path:
    """The files cst_create_project leaves on disk, dated well before the save."""
    cst = tmp_path / "horn.cst"
    history = tmp_path / "horn" / "Model" / "3D" / "ModelHistory.json"
    history.parent.mkdir(parents=True)
    cst.write_text("created", encoding="utf-8")
    history.write_text('{"history": null}', encoding="utf-8")
    for file in (cst, history):
        os.utime(file, ns=(OLD_NS, OLD_NS))
    return cst


def _client(project: FakeProject) -> CSTClient:
    client = CSTClient(CSTConfig(connect_mode="disabled"))
    client._de = object()
    client._project = project
    client._project_path = str(project.path)
    return client


@pytest.mark.parametrize("mode", ["write", "cst_only", "history_only"])
def test_save_in_place_that_writes_is_verified(tmp_path, mode) -> None:
    cst = _created_project(tmp_path)
    result = _client(FakeProject(cst, mode)).save_project()
    assert result == {"status": "saved", "path": str(cst), "verified": True}


def test_save_in_place_that_writes_nothing_is_an_error(tmp_path) -> None:
    cst = _created_project(tmp_path)
    project = FakeProject(cst, "nothing")
    result = _client(project).save_project()
    assert result["status"] == "error" and result["code"] == "save_not_written"
    assert "CST reported the save, but the project file was not updated" in result["message"]
    assert "keep the project open" in result["message"]
    assert result["path"] == str(cst)
    assert [f["path"] for f in result["files"]] == [
        str(p) for p in CSTSession._project_files(str(cst))
    ]
    for f in result["files"]:
        assert f["before"] == f["after"] is not None
    assert project.calls == [None]  # no retry


def test_save_with_the_current_path_is_checked_too(tmp_path) -> None:
    cst = _created_project(tmp_path)
    result = _client(FakeProject(cst, "nothing")).save_project(str(cst))
    assert result["code"] == "save_not_written"


def test_save_as_that_creates_the_file_is_verified(tmp_path) -> None:
    cst = _created_project(tmp_path)
    new = tmp_path / "copy" / "copy.cst"
    new.parent.mkdir()
    client = _client(FakeProject(cst))
    assert client.save_project(str(new)) == {
        "status": "saved",
        "path": str(new),
        "verified": True,
    }


@pytest.mark.parametrize("mode", ["nothing", "history_only"])
def test_save_as_without_a_new_cst_file_is_an_error(tmp_path, mode) -> None:
    cst = _created_project(tmp_path)
    new = tmp_path / "copy.cst"
    result = _client(FakeProject(cst, mode)).save_project(str(new))
    assert result["status"] == "error" and result["code"] == "save_not_written"
    assert "copy.cst was not written" in result["message"]
    assert result["path"] == str(new)
    assert result["files"][0] == {"path": str(new), "before": None, "after": None}


def test_save_that_raises_is_still_an_error(tmp_path) -> None:
    cst = _created_project(tmp_path)
    result = _client(FakeProject(cst, "raise")).save_project()
    assert result == {"status": "error", "message": "Failed to save project."}


def test_unreadable_files_are_saved_but_unverified(tmp_path, monkeypatch) -> None:
    cst = _created_project(tmp_path)
    real_stat = Path.stat

    def stat(self, *args, **kwargs):
        if self.name == "ModelHistory.json":
            raise PermissionError("access denied")
        return real_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", stat)
    result = _client(FakeProject(cst)).save_project()
    assert result["status"] == "saved" and result["verified"] is False
    assert "access denied" in result["unverified_reason"]


def test_unknown_project_path_is_saved_but_unverified(tmp_path) -> None:
    project = SimpleNamespace(
        save=lambda path="": None,
        model3d=SimpleNamespace(is_solver_running=lambda **kw: False),
    )
    client = CSTClient(CSTConfig(connect_mode="disabled"))
    client._de = object()
    client._project = project
    client._project_path = None
    result = client.save_project()
    assert result["status"] == "saved" and result["verified"] is False
    assert result["unverified_reason"] == "the project path is unknown"


async def test_save_tool_returns_the_error(tmp_path) -> None:
    cst = _created_project(tmp_path)
    content = await project_tools.handle(
        "cst_save_project", {}, _client(FakeProject(cst, "nothing"))
    )
    data = json.loads(content[0].text)
    assert data["status"] == "error" and data["code"] == "save_not_written"


def test_description_mentions_the_check() -> None:
    tool = next(t for t in project_tools.TOOLS if t.name == "cst_save_project")
    assert "verified=true" in tool.description
    assert "'save_not_written'" in tool.description
