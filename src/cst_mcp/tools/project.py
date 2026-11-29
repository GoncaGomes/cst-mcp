"""Project management tools for CST Studio MCP server.

Provides tools for creating, opening, saving, closing, inspecting,
navigating and exporting CST projects, reading and setting the project units,
and checking connection status.
"""

from __future__ import annotations

import json
import logging
import re

from mcp.types import TextContent, Tool

from cst_mcp.cst_client import CSTClient
from cst_mcp.types import ExportFormat, ProjectType
from cst_mcp.validators import ValidationError, validate_file_path
from cst_mcp.vba_builder import VBABuilder, VBAScript, _escape_vba_string
from cst_mcp.vba_safety import validate_file_path as vba_path
from cst_mcp.vba_safety import vba_string_literal

# Units.SetUnit dimensions and their admissible, case-sensitive unit strings
# (CST 2025 VBA help, "Units Object").
_UNIT_CHOICES: dict[str, tuple[str, tuple[str, ...]]] = {
    "length": ("Length", ("nm", "um", "mm", "cm", "m", "mil", "in", "ft")),
    "frequency": ("Frequency", ("Hz", "kHz", "MHz", "GHz", "THz", "PHz")),
    "time": ("Time", ("fs", "ps", "ns", "us", "ms", "s")),
    "temperature": ("Temperature", ("degC", "K", "degF")),
}

# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

TOOLS: list[Tool] = [
    Tool(
        name="cst_create_project",
        description=(
            "Create a new CST Studio Suite project file. "
            "In connected mode the project is created directly; "
            "in offline mode a VBA script is returned for manual execution."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": (
                        "Full file path for the new project, e.g. 'C:/cst_projects/MyAntenna.cst'."
                    ),
                },
                "project_type": {
                    "type": "string",
                    "description": (
                        "CST project type. One of: MWS (Microwave Studio), "
                        "EMS (EM Studio), PS (Particle Studio), "
                        "MPS (Mphysics Studio), CS (Cable Studio), "
                        "DS (Design Studio), PCB (PCB Studio)."
                    ),
                    "default": "MWS",
                    "enum": [e.value for e in ProjectType],
                },
            },
            "required": ["path"],
        },
    ),
    Tool(
        name="cst_open_project",
        description=(
            "Open an existing CST Studio Suite project. "
            "In connected mode the project is opened in the running instance; "
            "in offline mode a reference is stored for subsequent operations."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Full file path of the existing .cst project to open.",
                },
            },
            "required": ["path"],
        },
    ),
    Tool(
        name="cst_save_project",
        description=(
            "Save the currently open CST project. Optionally provide a new path to 'Save As'. "
            "Refused with status 'busy' while a solver runs or its state is unknown, "
            "since CST's save cannot be interrupted. A saved result has verified=true when "
            "the project files on disk changed, or verified=false with unverified_reason when "
            "they could not be read. If CST accepts the save but writes nothing, the result is "
            "status 'error' with code 'save_not_written': keep the project open, because the "
            "model is not on disk."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": (
                        "Optional file path for 'Save As'. "
                        "If omitted, saves to the current project path."
                    ),
                },
            },
            "required": [],
        },
    ),
    Tool(
        name="cst_close_project",
        description=("Close the currently open CST project and release its resources."),
        inputSchema={
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    Tool(
        name="cst_project_info",
        description=(
            "Get information about the currently open CST project, "
            "including connection mode, project path, and status."
        ),
        inputSchema={
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    Tool(
        name="cst_get_units",
        description=(
            "Read the units of the open project: length, frequency, time and temperature "
            "(e.g. mm, GHz, ns, K), plus the factors that convert length, frequency and time "
            "to SI. Every coordinate, dimension and frequency the other tools take is in these "
            "units. Read-only: a VBA query through output capture that adds no model-history "
            "entry. Refused while a solver is running or its state is unknown."
        ),
        inputSchema={
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    Tool(
        name="cst_set_units",
        description=(
            "Set the project units with CST's Units.SetUnit, for any of length, frequency, "
            "time and temperature (omitted ones are left unchanged), then read them back. "
            "Set units on a new project before building: this tool does not convert "
            "coordinates, parameter values or solver settings that already exist. Adds one "
            "model-history entry ('define units')."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "length": {
                    "type": "string",
                    "enum": list(_UNIT_CHOICES["length"][1]),
                    "description": "Length unit (case-sensitive).",
                },
                "frequency": {
                    "type": "string",
                    "enum": list(_UNIT_CHOICES["frequency"][1]),
                    "description": "Frequency unit (case-sensitive).",
                },
                "time": {
                    "type": "string",
                    "enum": list(_UNIT_CHOICES["time"][1]),
                    "description": "Time unit (case-sensitive).",
                },
                "temperature": {
                    "type": "string",
                    "enum": list(_UNIT_CHOICES["temperature"][1]),
                    "description": "Temperature unit (case-sensitive).",
                },
            },
            "required": [],
            "minProperties": 1,
            "additionalProperties": False,
        },
    ),
    Tool(
        name="cst_project_tree",
        description=(
            "List items in the CST project navigation tree. "
            "Optionally specify a subtree path such as 'Components', "
            "'Materials', 'Ports', 'Monitors', or 'Results'."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "tree_path": {
                    "type": "string",
                    "description": (
                        "Navigation tree path to list, e.g. 'Components', "
                        "'Results', or '2D/3D Results'. "
                        "Omit for the root tree."
                    ),
                },
                "max_depth": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10,
                    "default": 3,
                    "description": "How many levels below tree_path to enumerate (default 3).",
                },
            },
            "required": [],
        },
    ),
    Tool(
        name="cst_export_project",
        description=(
            "Export the current CST project or its geometry to another format "
            "such as STL, STEP, IGES, SAT, OBJ, or NASTRAN."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Destination file path for the exported file.",
                },
                "format": {
                    "type": "string",
                    "description": ("Export format. One of: stl, sat, stp, igs, obj, nas."),
                    "enum": [e.value for e in ExportFormat],
                },
            },
            "required": ["path", "format"],
        },
    ),
    Tool(
        name="cst_connection_status",
        description=(
            "Get the current CST Studio connection status, including mode "
            "(connected/offline), CST availability, version, and work directory."
        ),
        inputSchema={
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _text(data: dict) -> list[TextContent]:
    """Wrap a dict as a single JSON TextContent response."""
    return [TextContent(type="text", text=json.dumps(data, indent=2))]


def _build_create_vba(path: str, project_type: str) -> str:
    """Build VBA script for creating a new CST project."""
    script = VBAScript()
    script.add_comment(f"Create new CST {project_type} project: {path}")
    script.add_blank()

    # The VBA to create a project from scratch uses the application object.
    # Different project types map to different CST template strings.
    type_templates = {
        "MWS": "MW & RF & Optical",
        "EMS": "EDA / Electronics",
        "PS": "Charged Particle Dynamics",
        "MPS": "Statics and Low Frequency",
        "CS": "Cable & Harness",
        "DS": "Design Studio",
        "PCB": "EDA / Electronics",
    }
    template = type_templates.get(project_type, "MW & RF & Optical")

    lines = [
        "Sub Main()",
        "  Dim sPath As String",
        f'  sPath = "{vba_path(path, "path")}"',
        "",
        "  ' Open a new project from the appropriate template",
        f'  StoreTemplateSetting "TemplateType", "{template}"',
        "  OpenNewProject",
        "",
        "  ' Save the project to the specified path",
        "  SaveAs sPath, False",
        "End Sub",
    ]
    script.add_raw("\n".join(lines))
    return script.build()


def _build_open_vba(path: str) -> str:
    """Build VBA script for opening a CST project."""
    script = VBAScript()
    script.add_comment(f"Open CST project: {path}")
    script.add_blank()
    lines = [
        "Sub Main()",
        f'  OpenFile("{vba_path(path, "path")}")',
        "End Sub",
    ]
    script.add_raw("\n".join(lines))
    return script.build()


def _build_save_vba(path: str | None) -> str:
    """Build VBA script for saving a CST project."""
    script = VBAScript()
    if path:
        script.add_comment(f"Save CST project as: {path}")
        script.add_blank()
        lines = [
            "Sub Main()",
            f'  SaveAs "{vba_path(path, "path")}", False',
            "End Sub",
        ]
    else:
        script.add_comment("Save current CST project")
        script.add_blank()
        lines = [
            "Sub Main()",
            "  Save",
            "End Sub",
        ]
    script.add_raw("\n".join(lines))
    return script.build()


# Regex for valid tree paths: alphanumeric, spaces, backslashes, forward slashes,
# underscores, hyphens, dots, and commas (for result paths like "S1,1")
_VALID_TREE_PATH_RE = re.compile(r"^[A-Za-z0-9 \\/_.,-]{0,200}$")


def _validate_tree_path(path: str) -> str:
    """Validate a CST navigation tree path."""
    if not _VALID_TREE_PATH_RE.match(path):
        raise ValidationError(
            f"Invalid tree path '{path}': must contain only alphanumeric, "
            "spaces, backslashes, forward slashes, underscores, hyphens, "
            "dots, and commas (max 200 chars)"
        )
    return path


def _build_tree_vba(tree_path: str | None, max_depth: int = 3, max_items: int = 2000) -> str:
    """Build VBA script for listing navigation tree items."""
    script = VBAScript()
    root = tree_path or ""
    if root:
        _validate_tree_path(root)
        script.add_comment(f"List CST navigation tree items under: {root}")
    else:
        script.add_comment("List CST navigation tree root items")
    script.add_blank()

    # Breadth-first walk with ResultTree.GetFirstChildName / GetNextItemName
    # (official VBA: both return full tree paths, "" when exhausted). The
    # capture wrapper only supports a single Sub, so no recursive helper Sub
    # is used; a queue array keeps sibling order. Each line: depth<TAB>path.
    if root:
        seeds = [root]
    else:
        seeds = _DEFAULT_TREE_ITEMS[""] + ["1D Results", "Parameters"]
    lines = [
        "Sub Main()",
        "  Dim q() As String",
        "  Dim qd() As Integer",
        "  Dim head As Long",
        "  Dim tail As Long",
        "  Dim printed As Long",
        "  Dim cur As String",
        "  Dim d As Integer",
        "  Dim child As String",
        f"  Const maxDepth = {int(max_depth)}",
        f"  Const maxItems = {int(max_items)}",
        "  ReDim q(0 To 63)",
        "  ReDim qd(0 To 63)",
        "  head = 0",
        "  tail = 0",
        "  printed = 0",
    ]
    lines.insert(-5, "  Dim present As Boolean")
    for seed in seeds:
        lines += [
            f'  q(tail) = "{_escape_vba_string(seed)}"',
            "  qd(tail) = 0",
            "  tail = tail + 1",
        ]
    # Seed folders are printed only if CST reports them (exists or has
    # children), so absent default folders are not fabricated.
    lines += [
        "  Do While head < tail And printed < maxItems",
        "    cur = q(head)",
        "    d = qd(head)",
        "    head = head + 1",
        "    child = Resulttree.GetFirstChildName(cur)",
        "    present = True",
        "    If d = 0 Then",
        '      present = (child <> "") Or Resulttree.DoesTreeItemExist(cur)',
        "    End If",
        "    If present Then",
        "      Debug.Print CStr(d) & vbTab & cur",
        "      printed = printed + 1",
        "    End If",
        "    If present And d < maxDepth Then",
        '      Do While child <> "" And tail < maxItems',
        "        If tail > UBound(q) Then",
        "          ReDim Preserve q(0 To 2 * tail)",
        "          ReDim Preserve qd(0 To 2 * tail)",
        "        End If",
        "        q(tail) = child",
        "        qd(tail) = d + 1",
        "        tail = tail + 1",
        "        child = Resulttree.GetNextItemName(child)",
        "      Loop",
        "    End If",
        "  Loop",
        "  If head < tail Then",
        '    Debug.Print "TRUNCATED" & vbTab & CStr(tail - head)',
        "  End If",
        "End Sub",
    ]
    script.add_raw("\n".join(lines))
    return script.build()


def _parse_tree_output(text: str, root: str) -> dict:
    """Parse depth<TAB>path lines produced by the tree walk VBA."""
    items: list[dict] = []
    truncated = False
    for line in text.splitlines():
        depth, sep, path = line.strip("\r").partition("\t")
        if not sep:
            continue
        if depth == "TRUNCATED":
            truncated = True
            continue
        try:
            level = int(depth)
        except ValueError:
            continue
        if root and level == 0:
            continue  # the requested folder itself
        name = path.rsplit("\\", 1)[-1]
        items.append({"path": path, "name": name, "depth": level if not root else level - 1})
    return {"items": items, "count": len(items), "truncated": truncated}


def _build_export_vba(path: str, fmt: str) -> str:
    """Build VBA script for exporting project geometry."""
    script = VBAScript()
    script.add_comment(f"Export CST geometry to {fmt.upper()}: {path}")
    script.add_blank()

    # Map format to the CST VBA export command
    format_commands = {
        "stl": "STL",
        "sat": "SAT",
        "stp": "STEP",
        "igs": "IGES",
        "obj": "OBJ",
        "nas": "NASTRAN",
    }
    cst_format = format_commands.get(fmt, fmt.upper())

    builder = VBABuilder(f"{cst_format}").set("FileName", path).call("Write")
    script.add_block(builder)
    return script.build()


# Unit-to-SI factors, used when Units.GetUnit is unavailable but the factor is.
_FACTOR_UNITS: dict[str, dict[float, str]] = {
    "length": {
        1e-9: "nm",
        1e-6: "um",
        1e-3: "mm",
        1e-2: "cm",
        1.0: "m",
        2.54e-5: "mil",
        0.0254: "in",
        0.3048: "ft",
    },
    "frequency": {1.0: "Hz", 1e3: "kHz", 1e6: "MHz", 1e9: "GHz", 1e12: "THz", 1e15: "PHz"},
    "time": {1e-15: "fs", 1e-12: "ps", 1e-9: "ns", 1e-6: "us", 1e-3: "ms", 1.0: "s"},
}
_TO_SI_QUERIES = {
    "length": "Units.GetGeometryUnitToSI()",
    "frequency": "Units.GetFrequencyUnitToSI()",
    "time": "Units.GetTimeUnitToSI()",
}


def _units_query_fields() -> list[tuple[str, str]]:
    fields = [
        (key, f'Units.GetUnit("{dimension}")') for key, (dimension, _) in _UNIT_CHOICES.items()
    ]
    fields += [(f"{key}_to_si", expr) for key, expr in _TO_SI_QUERIES.items()]
    return fields


def _unit_for_factor(key: str, factor: float) -> str | None:
    for si, unit in _FACTOR_UNITS[key].items():
        if abs(factor - si) <= 1e-9 * si:
            return unit
    return None


def _parse_units(values: dict[str, str], errors: dict[str, str]) -> dict:
    """Shape a units query into ``{"units", "to_si", "unavailable"}``."""
    to_si: dict[str, float] = {}
    for key in _TO_SI_QUERIES:
        text = values.get(f"{key}_to_si")
        if text is None:
            continue
        try:
            # CStr follows the Windows locale, which may use a decimal comma.
            to_si[key] = float(text.strip().replace(",", "."))
        except ValueError:
            errors.setdefault(f"{key}_to_si", f"unreadable factor {text!r}")
    units: dict[str, str] = {}
    for key in _UNIT_CHOICES:
        unit = (values.get(key) or "").strip()
        if not unit and key in to_si:
            unit = _unit_for_factor(key, to_si[key]) or ""
        if unit:
            units[key] = unit
    result: dict = {"units": units, "to_si": to_si}
    missing = {k: v for k, v in errors.items() if k.removesuffix("_to_si") not in units}
    if missing:
        result["unavailable"] = missing
    return result


def _read_units(client: CSTClient) -> dict:
    query = client.query_values(_units_query_fields())
    if query.get("status") != "ok":
        return query
    parsed = _parse_units(dict(query.get("values", {})), dict(query.get("errors", {})))
    return {
        "status": "ok" if parsed["units"] else "error",
        **parsed,
        "source": "Units.GetUnit / Units.Get*UnitToSI via output capture (no model history)",
    }


def _set_units_request(arguments: dict) -> dict[str, str]:
    requested: dict[str, str] = {}
    for key, value in arguments.items():
        if key not in _UNIT_CHOICES:
            raise ValueError(f"Unknown unit dimension {key!r}; use {sorted(_UNIT_CHOICES)}")
        allowed = _UNIT_CHOICES[key][1]
        if value not in allowed:
            raise ValueError(f"Invalid {key} unit {value!r}; must be one of {list(allowed)}")
        requested[key] = value
    if not requested:
        raise ValueError(f"Give at least one of {sorted(_UNIT_CHOICES)}")
    return requested


def _build_set_units_vba(requested: dict[str, str]) -> str:
    lines = ["With Units"]
    for key, unit in requested.items():
        dimension = _UNIT_CHOICES[key][0]
        lines.append(
            f"  .SetUnit {vba_string_literal(dimension, key)}, {vba_string_literal(unit, key)}"
        )
    lines.append("End With")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Common tree items returned in offline mode
# ---------------------------------------------------------------------------

_DEFAULT_TREE_ITEMS: dict[str, list[str]] = {
    "": [
        "Components",
        "Materials",
        "Ports",
        "Excitation Signals",
        "Boundary Conditions",
        "Monitors",
        "Lumped Elements",
        "Mesh",
        "Solver",
        "2D/3D Results",
        "Tables",
        "Farfields",
    ],
    "Components": [
        "component1",
    ],
    "Materials": [
        "Vacuum",
        "PEC",
    ],
    "Ports": [],
    "Monitors": [],
    "Results": [],
    "2D/3D Results": [],
    "Mesh": [
        "Global Mesh Properties",
        "Local Mesh Properties",
    ],
    "Solver": [
        "Time Domain Solver",
        "Frequency Domain Solver",
        "Eigenmode Solver",
        "Integral Equation Solver",
    ],
}

# ---------------------------------------------------------------------------
# Tool handler
# ---------------------------------------------------------------------------


async def handle(name: str, arguments: dict, client: CSTClient) -> list[TextContent]:
    """Handle a project management tool call.

    Returns a list of TextContent with JSON-encoded results.
    """
    try:
        return _handle_impl(name, arguments, client)
    except Exception as e:
        logging.getLogger(__name__).debug("Handled error in project.handle", exc_info=True)
        return [
            TextContent(
                type="text",
                text=json.dumps({"tool": name, "status": "error", "message": str(e)}, indent=2),
            )
        ]


def _handle_impl(name: str, arguments: dict, client: CSTClient) -> list[TextContent]:
    # ------------------------------------------------------------------
    # cst_create_project
    # ------------------------------------------------------------------
    if name == "cst_create_project":
        path = arguments["path"]
        project_type = arguments.get("project_type", "MWS")

        validate_file_path(path)
        # Validate project_type against the enum
        valid_types = [e.value for e in ProjectType]
        if project_type not in valid_types:
            return _text(
                {
                    "status": "error",
                    "message": f"Invalid project_type '{project_type}'. Must be one of: {valid_types}",
                }
            )

        result = client.new_project(path, project_type)

        if not client.connected:
            vba = _build_create_vba(path, project_type)
            result["vba_script"] = vba
            result["instructions"] = (
                "Copy the VBA script above and run it in CST Studio Suite "
                "(Macros > Run Macro) on a Windows machine with CST installed."
            )

        return _text(result)

    # ------------------------------------------------------------------
    # cst_open_project
    # ------------------------------------------------------------------
    if name == "cst_open_project":
        path = arguments["path"]
        validate_file_path(path)

        result = client.open_project(path)

        if not client.connected:
            vba = _build_open_vba(path)
            result["vba_script"] = vba
            result["instructions"] = (
                "In offline mode the project path has been stored as a reference. "
                "To actually open this project, run the VBA script in CST Studio Suite."
            )

        return _text(result)

    # ------------------------------------------------------------------
    # cst_save_project
    # ------------------------------------------------------------------
    if name == "cst_save_project":
        path = arguments.get("path")
        if path:
            validate_file_path(path)

        result = client.save_project(path)

        if not client.connected:
            vba = _build_save_vba(path)
            result["vba_script"] = vba
            result["instructions"] = (
                "Save requires a connected CST instance. "
                "Run the VBA script in CST Studio Suite to perform the save."
            )

        return _text(result)

    # ------------------------------------------------------------------
    # cst_close_project
    # ------------------------------------------------------------------
    if name == "cst_close_project":
        result = client.close_project()
        return _text(result)

    # ------------------------------------------------------------------
    # cst_project_info
    # ------------------------------------------------------------------
    if name == "cst_project_info":
        status = client.status()
        info = {
            "mode": status["mode"],
            "project_path": status["project_path"],
            "project_open": status["project_open"],
            "cst_version": status["cst_version"],
            "work_dir": status["work_dir"],
        }

        if not client.connected:
            info["note"] = (
                "Running in offline mode. VBA scripts are generated but not "
                "executed. Connect to a Windows machine with CST installed for "
                "live project interaction."
            )

        return _text(info)

    # ------------------------------------------------------------------
    # cst_project_tree
    # ------------------------------------------------------------------
    if name == "cst_project_tree":
        tree_path = arguments.get("tree_path", "") or ""
        max_depth = max(0, min(int(arguments.get("max_depth", 3)), 10))
        vba = _build_tree_vba(tree_path or None, max_depth=max_depth)

        if client.connected and client.has_project:
            # Read-only query: output capture path, never the model history.
            result = client.capture_vba_output(vba)
            if result.get("status") != "ok":
                return _text({**result, "tree_path": tree_path or "(root)"})
            parsed = _parse_tree_output(result.get("output", ""), tree_path)
            return _text(
                {
                    "status": "ok",
                    "tree_path": tree_path or "(root)",
                    "max_depth": max_depth,
                    **parsed,
                    "source": "ResultTree.GetFirstChildName/GetNextItemName",
                }
            )

        # Offline mode: return known default tree items and a VBA script
        items = _DEFAULT_TREE_ITEMS.get(tree_path, [])
        return _text(
            {
                "status": "offline",
                "tree_path": tree_path or "(root)",
                "items": items,
                "note": (
                    "These are default tree items for a new project. "
                    "The actual tree depends on your project content."
                ),
                "vba_script": vba,
                "instructions": (
                    "Run the VBA script in CST Studio Suite to get the actual "
                    "project tree contents."
                ),
            }
        )

    # ------------------------------------------------------------------
    # cst_export_project
    # ------------------------------------------------------------------
    if name == "cst_export_project":
        path = arguments["path"]
        fmt = arguments["format"]

        validate_file_path(path)
        valid_formats = [e.value for e in ExportFormat]
        if fmt not in valid_formats:
            return _text(
                {
                    "status": "error",
                    "message": f"Invalid format '{fmt}'. Must be one of: {valid_formats}",
                }
            )

        vba = _build_export_vba(path, fmt)

        if client.connected:
            result = client.execute_vba(vba)
            if result.get("status") != "error":
                result["exported_path"] = path
                result["format"] = fmt
            return _text(result)

        return _text(
            {
                "status": "offline",
                "path": path,
                "format": fmt,
                "vba_script": vba,
                "instructions": (
                    "Export requires a connected CST instance with an open project. "
                    "Run the VBA script in CST Studio Suite to export the geometry."
                ),
            }
        )

    # ------------------------------------------------------------------
    # cst_get_units
    # ------------------------------------------------------------------
    if name == "cst_get_units":
        if client.connected and not client.has_project:
            return _text({"status": "error", "message": "No project open"})
        result = _read_units(client)
        if result.get("status") == "offline":
            result["message"] = "Not connected; units are only read from a live CST project."
        return _text(result)

    # ------------------------------------------------------------------
    # cst_set_units
    # ------------------------------------------------------------------
    if name == "cst_set_units":
        requested = _set_units_request(arguments)
        vba = _build_set_units_vba(requested)
        if client.connected and not client.has_project:
            return _text({"status": "error", "message": "No project open"})
        result = client.execute_vba(vba, history_label="define units")
        result["requested"] = requested
        if result.get("status") != "executed" or result.get("execution_state") == "unknown":
            return _text(result)
        readback = _read_units(client)
        if readback.get("status") != "ok":
            result["readback"] = readback
            result["warning"] = "Units were set but could not be read back; call cst_get_units."
            return _text(result)
        result["units"] = readback["units"]
        result["to_si"] = readback["to_si"]
        mismatched = {
            key: {"requested": unit, "read_back": readback["units"].get(key)}
            for key, unit in requested.items()
            if readback["units"].get(key) != unit
        }
        if mismatched:
            result["status"] = "error"
            result["message"] = "CST reports different units than requested."
            result["mismatched"] = mismatched
        return _text(result)

    # ------------------------------------------------------------------
    # cst_connection_status
    # ------------------------------------------------------------------
    if name == "cst_connection_status":
        return _text(client.status())

    # ------------------------------------------------------------------
    # Unknown tool
    # ------------------------------------------------------------------
    return _text(
        {
            "status": "error",
            "message": f"Unknown project tool: {name}",
        }
    )


# ---------------------------------------------------------------------------
# Registration helper (used by tools/__init__.py)
# ---------------------------------------------------------------------------


from cst_mcp.vba_safety import guard_handler as _guard_handler

handle = _guard_handler(TOOLS, handle)
