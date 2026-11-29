"""Fixes from the 2026-11-24 live-run assessment (docs/tasks/mcp 01-03), fakes only."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from jsonschema import ValidationError, validate

from cst_mcp.config import CSTConfig
from cst_mcp.cst_client import CSTClient
from cst_mcp.tools import simulation, solvers
from cst_mcp.tools.registry import _tool_schema

# --- 01: a failed solver selection must surface its own error -----------------------------


class SelectionClient:
    def __init__(self, selection: dict) -> None:
        self.selection = selection
        self.started = False

    def solver_status(self, timeout_s: float = 30.0) -> dict:
        return {"status": "ok", "running": False}

    def execute_vba(self, code: str, history_label: str | None = None) -> dict:
        return dict(self.selection)

    def start_solver(self, timeout_s: float = 30.0) -> dict:
        self.started = True
        return {"status": "started"}

    def run_solver(self, timeout_s: float = 3600.0) -> dict:
        self.started = True
        return {"status": "finished"}


@pytest.mark.asyncio
@pytest.mark.parametrize("name", ["cst_run_simulation", "cst_run_simulation_async"])
async def test_failed_solver_selection_returns_its_own_error(name) -> None:
    client = SelectionClient({"status": "error", "message": "Solver type not licensed"})
    content = await simulation.handle(name, {"solver_type": "Frequency Domain"}, client)
    data = json.loads(content[0].text)  # valid JSON, no circular reference

    assert data["status"] == "error"
    assert data["message"] == "Solver type not licensed"
    assert data["solver_selection"] == {
        "status": "error",
        "message": "Solver type not licensed",
    }
    assert client.started is False


@pytest.mark.asyncio
async def test_successful_solver_selection_is_still_attached() -> None:
    client = SelectionClient({"status": "executed"})
    content = await simulation.handle(
        "cst_run_simulation_async", {"solver_type": "Time Domain"}, client
    )
    data = json.loads(content[0].text)
    assert data["status"] == "started"
    assert data["solver_selection"] == {"status": "executed"}
    assert client.started is True


# --- 02: relative accuracy ranges are published in the schemas ----------------------------


def _schema(name: str) -> dict:
    tool = next(t for t in solvers.TOOLS if t.name == name)
    return _tool_schema(tool, "inputSchema", "input_schema")


def test_frequency_domain_accuracy_range_is_published() -> None:
    field = _schema("cst_configure_frequency_domain_solver")["properties"]["accuracy"]
    assert field["minimum"] == 1e-12 and field["maximum"] == 1e-3
    assert "not db" in field["description"].lower()

    base = {"f_min": 1, "f_max": 2}
    validate({**base, "accuracy": 1e-6}, _schema("cst_configure_frequency_domain_solver"))
    for bad in (-40, 1e-2, 1e-13):
        with pytest.raises(ValidationError):
            validate({**base, "accuracy": bad}, _schema("cst_configure_frequency_domain_solver"))


@pytest.mark.parametrize(
    "name",
    [
        "cst_configure_eigenmode_solver",
        "cst_configure_eigenmode_advanced",
        "cst_configure_integral_equation_solver",
        "cst_configure_ie_solver_advanced",
    ],
)
def test_other_relative_accuracies_reject_db_values(name) -> None:
    field = _schema(name)["properties"]["accuracy"]
    assert field["exclusiveMinimum"] == 0
    assert "not db" in field["description"].lower()
    with pytest.raises(ValidationError):
        validate({"accuracy": -40}, _schema(name))


def test_time_domain_accuracy_stays_in_db() -> None:
    field = _schema("cst_configure_time_domain_solver")["properties"]["accuracy"]
    assert field["minimum"] == -80 and field["maximum"] == 0


# --- 03: saving to the project's own path saves in place ----------------------------------


class FakeProject:
    def __init__(self, filename: str) -> None:
        self._filename = filename
        self.calls: list[str | None] = []
        # Saving needs an idle solver (MCP 07).
        self.model3d = SimpleNamespace(is_solver_running=lambda **kw: False)

    def filename(self) -> str:
        return self._filename

    def save(self, path: str = "") -> None:
        # Mirrors CST: an explicit existing path is refused (allow_overwrite=False).
        self.calls.append(path or None)
        if path and Path(path).exists():
            raise RuntimeError(f"Failed to save project. The given path already exists: {path}")
        Path(path or self._filename).write_text(f"save {len(self.calls)}", encoding="utf-8")


def _client(project: FakeProject) -> CSTClient:
    client = CSTClient(CSTConfig(connect_mode="disabled"))
    client._de = object()
    client._project = project
    client._project_path = project.filename()
    return client


@pytest.fixture
def current(tmp_path) -> str:
    path = tmp_path / "Vivaldi" / "vivaldi.cst"
    path.parent.mkdir()
    path.write_text("created", encoding="utf-8")
    return str(path)


@pytest.mark.parametrize(
    "variant",
    [
        lambda p: p,
        lambda p: p.upper(),
        lambda p: p.replace("\\", "/"),
        lambda p: str(Path(p).parent / ".." / "Vivaldi" / "vivaldi.cst"),
        lambda p: None,
    ],
    ids=["same", "case", "slashes", "dotdot", "none"],
)
def test_save_with_current_path_saves_in_place(current, variant) -> None:
    project = FakeProject(current)
    client = _client(project)
    result = client.save_project(variant(current))
    assert result == {"status": "saved", "path": current, "verified": True}
    assert project.calls == [None]


def test_save_to_a_different_existing_path_still_fails(current, tmp_path) -> None:
    other = tmp_path / "other.cst"
    other.write_text("another project", encoding="utf-8")
    project = FakeProject(current)
    client = _client(project)
    result = client.save_project(str(other))
    assert result["status"] == "error"
    assert "already exists" in result["message"]
    assert project.calls == [str(other)]
    assert client.project_path == current


def test_save_as_new_path_updates_the_project_path(current, tmp_path) -> None:
    new = str(tmp_path / "copy.cst")
    project = FakeProject(current)
    client = _client(project)
    assert client.save_project(new) == {"status": "saved", "path": new, "verified": True}
    assert project.calls == [new]


def test_live_filename_wins_over_a_stale_cached_path(current) -> None:
    project = FakeProject(current)
    client = _client(project)
    client._project_path = r"C:\stale\requested.cst"
    assert client.save_project(current)["path"] == current
    assert project.calls == [None]


def test_save_without_filename_support_uses_cached_path(current) -> None:
    project = SimpleNamespace(
        calls=[], model3d=SimpleNamespace(is_solver_running=lambda **kw: False)
    )

    def save(path=""):
        project.calls.append(path or None)
        Path(current).write_text("saved", encoding="utf-8")

    project.save = save
    client = CSTClient(CSTConfig(connect_mode="disabled"))
    client._de = object()
    client._project = project
    client._project_path = current
    result = client.save_project(current.lower())
    assert result == {"status": "saved", "path": current, "verified": True}
    assert project.calls == [None]
