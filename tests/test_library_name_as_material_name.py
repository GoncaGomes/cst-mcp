"""The library name passed as the project material name (MCP 25), fakes only."""

from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from cst_mcp.config import CSTConfig
from cst_mcp.cst_client import CSTClient
from cst_mcp.tools import materials

COPPER = """[Definition]
     .FrqType "all"
     .Type "Lossy metal"
     .SetMaterialUnit "GHz", "mm"
     .Mu "1.0"
     .Kappa "5.8e+007"
     .Create
"""


class FakeModel:
    """Non-history VBA writes canned readback output; history VBA is recorded."""

    def __init__(self, output: str = "") -> None:
        self.output = output
        self.history: list[str] = []

    def is_solver_running(self, *, timeout=None):
        return False

    def add_to_history(self, title, code, *args, **kwargs):
        self.history.append(code)

    def _execute_vba_code(self, code: str, timeout=None) -> None:
        opened = re.search(r'Open "([^"]+)" For Output', code)
        if opened:
            Path(opened[1]).write_text(self.output, encoding="ascii")


def _library(tmp_path: Path) -> Path:
    directory = tmp_path / "Materials"
    directory.mkdir()
    (directory / "Copper (annealed).mtd").write_text(COPPER, encoding="ascii")
    return directory


def _client(tmp_path: Path, model: FakeModel | None = None) -> CSTClient:
    client = CSTClient(CSTConfig(connect_mode="disabled"))
    client.config.work_dir = tmp_path
    if model is not None:
        client._de = object()
        client._project = SimpleNamespace(model3d=model)
    return client


async def _call(name: str, arguments: dict, client) -> dict:
    content = await materials.handle(name, arguments, client)
    return json.loads(content[0].text)


def _readback(*names: str) -> str:
    lines = [f"count\t{len(names)}"]
    lines += [f"material\t{i}\t{n}" for i, n in enumerate(names)]
    return "\n".join(lines) + "\n"


@pytest.mark.asyncio
async def test_library_name_as_name_loads_the_derived_name(tmp_path) -> None:
    library = _library(tmp_path)
    data = await _call(
        "cst_load_material",
        {
            "library_name": "Copper (annealed)",
            "name": "Copper (annealed)",
            "library_path": str(library),
        },
        _client(tmp_path),
    )
    assert data["name"] == data["material"] == "Copper_annealed"
    assert data["name_source"] == "derived from library_name"
    assert "not a valid project material name" in data["note"]
    assert "loaded as 'Copper_annealed'" in data["note"]
    assert '"Copper_annealed"' in data["vba"]


@pytest.mark.asyncio
async def test_other_invalid_name_is_rejected_with_the_derived_name(tmp_path) -> None:
    library = _library(tmp_path)
    content = await materials.handle(
        "cst_load_material",
        {"library_name": "Copper (annealed)", "name": "My (copper)", "library_path": str(library)},
        _client(tmp_path),
    )
    text = content[0].text
    assert "Invalid material name 'My (copper)'" in text
    assert "Omit name to load it as 'Copper_annealed'." in text


@pytest.mark.asyncio
async def test_valid_explicit_name_is_kept_without_a_note(tmp_path) -> None:
    library = _library(tmp_path)
    data = await _call(
        "cst_load_material",
        {"library_name": "Copper (annealed)", "name": "Cu", "library_path": str(library)},
        _client(tmp_path),
    )
    assert data["name"] == "Cu" and data["name_source"] == "argument"
    assert "note" not in data


@pytest.mark.asyncio
async def test_delete_with_an_invalid_name_lists_the_project_materials(tmp_path) -> None:
    model = FakeModel(_readback("Vacuum", "PEC", "Copper_annealed", "FR-4_lossy"))
    data = await _call(
        "cst_delete_material", {"name": "Copper (annealed)"}, _client(tmp_path, model)
    )
    assert data["status"] == "error"
    assert data["material_names"] == ["Vacuum", "PEC", "Copper_annealed", "FR-4_lossy"]
    assert "No project material can have this name." in data["message"]
    assert "Did you mean 'Copper_annealed'?" in data["message"]
    assert model.history == []  # nothing deleted


@pytest.mark.asyncio
async def test_delete_reports_an_existing_material_with_an_invalid_name(tmp_path) -> None:
    model = FakeModel(_readback("Vacuum", "Copper (annealed)"))
    data = await _call(
        "cst_delete_material", {"name": "Copper (annealed)"}, _client(tmp_path, model)
    )
    assert data["status"] == "error"
    assert "The project has a material with this name" in data["message"]
    assert model.history == []


@pytest.mark.asyncio
async def test_delete_offline_still_returns_the_validator_message(tmp_path) -> None:
    data = await _call("cst_delete_material", {"name": "Copper (annealed)"}, _client(tmp_path))
    assert data["status"] == "error"
    assert "Invalid material name 'Copper (annealed)'" in data["message"]
    assert "material_names" not in data and "material_names_error" in data


@pytest.mark.asyncio
async def test_delete_with_a_valid_name_is_unchanged(tmp_path) -> None:
    model = FakeModel()
    data = await _call("cst_delete_material", {"name": "Copper_annealed"}, _client(tmp_path, model))
    assert data["material"] == "Copper_annealed"
    assert any('"Copper_annealed"' in code for code in model.history)
