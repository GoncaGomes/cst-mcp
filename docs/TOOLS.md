## Full tool catalog (198 tools)

This file is the Markdown tool reference for the complete registered tool catalog.
MCP tool discovery supplies the active schemas for the configured toolsets.

### Official API and saved results (4)

Read local CST Python/VBA help and complex saved results without opening CST.

| Tool | What it does |
|------|--------------|
| `cst_search_help` | Full-text search of the installed official CST Python/VBA help (offline; does not start CST). Every query word must appear in the topic's… |
| `cst_read_help` | Read a paginated official local CST help topic returned by cst_search_help. No GUI or solver. |
| `cst_list_saved_results` | List exact result tree paths and run IDs from a saved, unpacked, completed .cst file using cst.results. No connection or CST GUI is requi… |
| `cst_read_saved_result` | Read a complete complex 1D curve or native 0D scalar by exact tree path and run ID. A scalar without a native x-axis retains `x=[]`, `n=1` and `native_result_type="0D"`. No coordinate or unit is invented. |

### Explicit connection (2)

Attach to CST explicitly; disconnect without closing user projects.

| Tool | What it does |
|------|--------------|
| `cst_connect` | Explicitly attach to a running DE or start one (`any`), or start an isolated DE (`new`). Both modes handle only the recognized education notice for the target PID on supported Windows APIs. Disabled mode never connects. |
| `cst_disconnect` | Detach this MCP session without closing CST, projects, or a running solver. |

### Workflows (start here) (8)

One-shot helpers for common tasks. New users should start here.

| Tool | What it does |
|------|--------------|
| `cst_workflow_patch_antenna` | END-TO-END / Uçtan uca: size a rectangular microstrip patch, build substrate/ground/patch/feed, frequency, open BCs, waveguide port, farf… |
| `cst_workflow_run_and_s11` | Run solver and return structured S11/Sij with metrics (min dB, bandwidth). BLOCKING: waits for the whole solve (up to timeout_s) inside o… |
| `cst_design_patch_only` | Calculate microstrip patch dimensions only (offline, no CST). Sadece boyut hesabı — CST gerekmez. |
| `cst_export_structure_views` | Export structure screenshots (perspective/xy/xz/yz) via Plot.ExportImage. Yapı görünüm görsellerini dışa aktarır. Connected mode required. |
| `cst_workflow_design_report` | ONE-SHOT design package after modeling/simulation: project status, parameters/dimensions, S-parameters (+metrics), best-effort farfield e… |
| `cst_workflow_simulate_and_report` | Run the solver, then immediately build a design report (S-params + views + optional farfield). BLOCKING: waits for the whole solve (up to… |
| `cst_discover_farfield_monitors` | Discover farfield monitors from the project Result folder and tree-path heuristics. Uzak alan monitörlerini disk + path sezgisiyle listeler. |
| `cst_get_farfield_metrics` | Read antenna metrics after a solve: S11 + radiation/total efficiency from 1D Results, plus max realized gain via official FarfieldPlot.Ge… |

### Project & connection (10)

Create, open, save projects and check CST connection.

| Tool | What it does |
|------|--------------|
| `cst_create_project` | Create a new CST Studio Suite project file. In connected mode the project is created directly; in offline mode a VBA script is returned f… |
| `cst_open_project` | Open an existing CST Studio Suite project. In connected mode the project is opened in the running instance; in offline mode a reference i… |
| `cst_save_project` | Save the currently open CST project. Optionally provide a new path to 'Save As'. Refused with status 'busy' while a solver runs or its state is unknown, since CST's save cannot be interrupted. A saved result has verified=true when the project files on disk changed, or verified=false with unverified_reason when they could not be read. If CST accepts the save but writes nothing, the result is status 'error' with code 'save_not_written': keep the project open, because the model is not on disk. |
| `cst_close_project` | Close the currently open CST project and release its resources. |
| `cst_project_info` | Get information about the currently open CST project, including connection mode, project path, and status. |
| `cst_get_units` | Read the project length, frequency, time and temperature units and their SI factors (read-only, no model history). |
| `cst_set_units` | Set any of the project length, frequency, time and temperature units, then read them back. Set them before building; existing values are not converted. |
| `cst_project_tree` | List items in the CST project navigation tree. Optionally specify a subtree path such as 'Components', 'Materials', 'Ports', 'Monitors', … |
| `cst_export_project` | Export the current CST project or its geometry to another format such as STL, STEP, IGES, SAT, OBJ, or NASTRAN. |
| `cst_connection_status` | Get the current CST Studio connection status, including mode (connected/offline), CST availability, version, and work directory. |

### Geometry (16)

3D shapes: bricks, cylinders, spheres, extrusions, wires… measured solid bounds, and deleting solids or components

| Tool | What it does |
|------|--------------|
| `cst_create_brick` | Create a rectangular brick (box) in CST Studio. |
| `cst_create_cylinder` | Create a cylinder in CST Studio. Use inner_radius=0 for a solid cylinder. |
| `cst_create_cone` | Create a cone or truncated cone in CST Studio. |
| `cst_create_sphere` | Create a sphere in CST Studio. |
| `cst_create_torus` | Create a torus in CST Studio. |
| `cst_create_extrude` | Pointlist extrusion with numeric/mixed CST expressions in height, profiles/holes and active offset; down reverses the plane normal. |
| `cst_create_loft` | Create a capped LoftCurves solid from at least two explicit [x, y, z] profiles; finite numbers or CST expressions. Legacy 2D rejected. Fails if the solid exists; profile groups left by a gone loft of that name are deleted. |
| `cst_create_wire` | Create a bondwire / wire between two points in CST Studio. |
| `cst_create_polygon3d` | Create a 3D polygon curve in CST Studio. |
| `cst_create_analytical_curve` | Create a parametric analytical curve in CST Studio using expressions of parameter t. t_min and t_max accept finite numbers or CST expressions preserved in model history. |
| `cst_create_curve_wire` | Round solid wire of given radius along an existing curve (helix, loop, wire spiral). Solid-model Wire, then ConvertToSolidShape; consumes the curve item; deletes the wire if the conversion fails; returns measured bounds and volume. |
| `cst_create_trace_from_curve` | Flat trace of given width and thickness (+Z) along an existing curve (printed spiral, meander). TraceFromCurve; consumes the curve item; returns measured bounds and volume. |
| `cst_create_face_from_curves` | Create a planar sheet consisting of one face from exactly one qualified closed planar curve reference (curvegroup:curveitem) in CST Studio. CST reports native geometric errors. Connected curve items may be included by CST. |
| `cst_create_ecylinder` | Create an elliptical cylinder in CST Studio. |
| `cst_create_polygon_extrude` | Polygon extrusion with numeric/mixed CST expressions and independent profile/hole winding evaluation on every rebuild. |
| `cst_get_solid_bounds` | Read-only, no history: measured loose bounding box (an outer bound from CST), material and volume of named solids, in project units. |
| `cst_delete_solid` | Delete one solid by 'Component:Solid' (Solid.Delete). A missing solid is rejected before CST is changed, with similar names; a loft's profile curve groups are deleted in the same history entry; returns the solids left in the component. |
| `cst_delete_component` | Delete a component with its solids and sub-components (Component.Delete), plus the curve groups of its lofts. A component without solids is rejected before CST is changed; returns the deleted solids. |

Both extrusion tools support expressions in height, every profile/hole coordinate
and the active-axis offset. Inactive symbolic offsets are rejected. Double-valued
arguments use native Evaluate in stored history. For positive height, up spans
offset..offset+height and down spans offset-height..offset; the formerly ignored
pointlist down option is corrected. Response endpoints are input predictions,
not measured bounds. Live CST validation remains pending; see
[`capabilities_test/02_parameters/README.md`](../capabilities_test/02_parameters/README.md).

The selected dimensions of cylinder, cone, sphere, elliptical cylinder and torus,
and each Polygon3D point coordinate, accept finite numbers or single-line CST
expressions. Expressions stay quoted in model history. Other fields keep their
existing contracts. CST torus radii are the outer and inner surface extents, not
the major radius and tube radius. See
[`Batch 02`](../capabilities_test/02_parameters/README.md) for fields and commands.

### Boolean operations (4)

Combine solids: add, subtract, intersect, insert.

| Tool | What it does |
|------|--------------|
| `cst_boolean_add` | Unite/add two solids together. The result replaces solid1 with the combined volume of both shapes. |
| `cst_boolean_subtract` | Subtract solid2 from solid1. The overlapping volume of solid2 is removed from solid1. Solid2 is deleted. |
| `cst_boolean_intersect` | Intersect two solids. Only the overlapping volume is kept, replacing solid1. Solid2 is deleted. |
| `cst_boolean_insert` | Insert solid2 into solid1. Solid2 is embedded within solid1, maintaining both material regions at the overlap. |

### Transforms (4)

Move, rotate, mirror, and scale solids.

| Tool | What it does |
|------|--------------|
| `cst_transform_translate` | Translate (move) a solid by a displacement vector (dx, dy, dz). Optionally create a translated copy. |
| `cst_transform_rotate` | Rotate a solid by a given angle around an axis (x, y, or z). An optional center point can be specified. |
| `cst_transform_mirror` | Mirror a solid across a plane (xy, xz, or yz). An optional center point can be specified. |
| `cst_transform_scale` | Scale a solid by independent factors along each axis. An optional center point can be specified. |

### Materials (15)

Metals, dielectrics, and advanced material models.

| Tool | What it does |
|------|--------------|
| `cst_create_material` | Create a new material with electromagnetic properties in CST Studio. Specify relative permittivity (epsilon), relative permeability (mu),… |
| `cst_create_lossy_metal` | Create a lossy metal material in CST Studio. Lossy metals model finite conductivity skin-effect losses, essential for accurate loss calcu… |
| `cst_create_anisotropic_material` | Create an anisotropic material with per-axis permittivity, permeability, and loss tangent values. Used for crystals, metamaterials, and c… |
| `cst_load_material` | Import all properties from a native CST `.mtd` library definition under a project name (`name`, derived from `library_name` when omitted and returned in the response). Optionally select a library directory with `library_path`. An unknown `library_name` returns up to five close names in `similar`. A `name` equal to an invalid `library_name` loads the derived name and says so in `note`; any other invalid `name` is an error that names the derived name. |
| `cst_list_library_materials` | List the native `.mtd` entries `cst_load_material` loads, read from disk: exact `library_name`, type, εr, μr, conductivity, tanδ with its frequency (Hz) and model, dispersion model, and the library directory and CST version. Optional word `filter`, `max_results`, `include_properties`, `library_path`. No CST connection, no history entry. |
| `cst_list_materials` | Bundled reference database, not the CST library (values can differ from CST's). List available materials from the bundled material database. Optionally filter by category: 'metals', 'dielectrics', or 'substrates'. Ret… |
| `cst_assign_material` | Assign a material to an existing solid in CST Studio. The solid is specified as 'Component:SolidName'. |
| `cst_get_material_info` | Bundled reference database, not the CST library. Get electromagnetic properties of a material from the bundled database. Returns epsilon_r, mu_r, conductivity, loss tangent, and usage no… |
| `cst_get_project_materials` | Read back the materials in the open project as CST reports them (not the bundled database): type, background flag, εr, μr, conductivity and magnetic conductivity per axis; loss tangent, its frequency and dispersion model are `null` with a reason (no CST getter). Optional `names`. Read-only, no history entry. |
| `cst_delete_material` | Delete a material from the current CST project. An invalid name (e.g. a library name such as `Copper (annealed)`) returns an error with the project's `material_names`. |
| `cst_create_debye_material` | Create a frequency-dependent dielectric material using the Debye relaxation model. Models polar dielectrics where permittivity decreases … |
| `cst_create_lorentz_material` | Create a Lorentz oscillator dispersive material. Models resonant dielectric behaviour near absorption bands: eps(w) = eps_inf + delta_eps… |
| `cst_create_drude_material` | Create a Drude metal model material for plasmonic and metamaterial simulations. Models free-electron metals: eps(w) = 1 - wp^2 / (w^2 + j… |
| `cst_create_ferrite_material` | Create a ferrite material with gyrotropic permeability tensor (Polder model). Essential for circulators, isolators, and phase shifters. T… |
| `cst_create_temperature_dependent_material` | Create a material with temperature-dependent electromagnetic properties. Specify base properties and temperature coefficients for thermal… |
| `cst_create_cole_cole_material` | Create a Cole-Cole dispersive material. Generalisation of the Debye model with a distribution parameter alpha (0-1) that broadens the rel… |
| `cst_list_ferrite_materials` | List available ferrite materials from the bundled database. Returns name, permittivity, saturation magnetisation, linewidth, loss tangent… |

`cst_load_material` requires `library_name` (a single native library entry name, such as
`Copper (annealed)`, without the `.mtd` extension). `name`, the destination project material
name, is optional: when omitted, each run of characters a project name may not contain
becomes `_` (`Copper (annealed)` loads as `Copper_annealed`), and the response returns the
name used. An explicit invalid `name` is rejected, not renamed. The optional string `library_path` selects the
directory containing native `.mtd` files, rather than an individual file.
Otherwise, the directory is `client.config.cst_path / "Library" / "Materials"`.
If the installation path is unavailable, configure `CST_PATH` or supply
`library_path`.

The tool reads `<library_name>.mtd` and imports the complete `[Definition]`
section in command order, including frequency regimes, units, electromagnetic,
thermal, mechanical, and appearance properties. Later metadata sections are
excluded. A single `Material` history block starts with `.Reset`, the requested
`.Name`, and `.Folder ""`, then includes the native commands and their terminating
`.Create`. Source identity settings cannot override the requested name.
Missing or unreadable files and malformed or unsupported definitions return
errors without a fallback material. The block uses the existing VBA execution
route and preserves its execution errors and offline status.

```json
{"name": "DipoleCopper", "library_name": "Copper (annealed)"}
```

```json
{
  "name": "DipoleCopper",
  "library_name": "Copper (annealed)",
  "library_path": "C:\\Program Files (x86)\\CST Studio Suite 2025\\Library\\Materials"
}
```

### Ports & excitations (8)

Waveguide, discrete, plane wave, Floquet…

| Tool | What it does |
|------|--------------|
| `cst_add_waveguide_port` | Add a waveguide port for S-parameter excitation. Optional `port_on_bound` defaults to `true`. Set it to `false` with `coordinates="Free"` to preserve the supplied normal coordinate inside the domain. CST ignores this setting for picked ports. `mode_number` is the number of calculated modes. The response reads the port back (`readback.window`, mesh-snapped) and warns when the port is not on the requested plane, e.g. moved to an expanded open boundary. |
| `cst_add_discrete_port` | Add a discrete (lumped) port between two points. Used for circuit-level excitation with a defined impedance. |
| `cst_add_lumped_element` | Add a lumped R, L, C, or RLC element between two points. Value is in ohms for R, henries for L, farads for C. |
| `cst_add_plane_wave` | Add a plane wave excitation source. Defines an incident plane wave with given direction and polarization for scattering / RCS analysis. |
| `cst_add_floquet_port` | Add a Floquet port for periodic structures such as frequency selective surfaces, metamaterials, and phased arrays. |
| `cst_list_ports` | List the ports and read back how each is defined, as CST reports it: type, label and centre; for waveguide ports the orientation, mesh-snapped window, modes and per-mode line impedance; for discrete ports the end points or face shape, excitation type and impedance. Values CST does not expose are null with a reason in `unavailable`. Optional `port_numbers` filter. Read-only query through output capture (no history). |
| `cst_delete_port` | Delete a port of any type by its port number (`Port.Delete`). A missing port is rejected with the existing numbers before CST is changed; the response lists the remaining ports. |
| `cst_add_multipin_port` | Add a waveguide port with multiple mode monitoring for higher-order mode analysis. Used for multimode waveguides, mode converters, and st… |

### Boundaries & setup (7)

Open/electric walls, background, symmetry, frequency range.

| Tool | What it does |
|------|--------------|
| `cst_set_boundary` | Set boundary conditions for the simulation domain. Each face of the bounding box can be assigned an independent boundary type (open, elec… |
| `cst_get_boundaries` | Read back the boundary type on each face, the symmetry on each plane, the calculation and structure boxes and the space added between them on each face. Background material and open-boundary distance settings have no CST getter and are listed in `unavailable`. Read-only query through output capture (no history). |
| `cst_set_background` | Set the background material properties of the simulation domain. The background fills all space not occupied by defined solids. |
| `cst_set_symmetry` | Set symmetry planes to reduce computation time. Each axis can be assigned electric or magnetic symmetry, or none. Requires the model geom… |
| `cst_set_frequency_range` | Set the simulation frequency range in GHz. This determines the bandwidth over which the solver computes results. |
| `cst_set_periodic_boundary` | Configure periodic boundary conditions with optional phase shift for unit cell simulation. Sets X and Y boundaries to periodic and config… |
| `cst_set_floquet_port_advanced` | Configure advanced Floquet port settings for periodic structures. Controls the number of Floquet modes and scan angle for phased array el… |

### Mesh (8)

Mesh type, density, refinement, adaptive meshing.

| Tool | What it does |
|------|--------------|
| `cst_set_mesh_type` | Set the mesh type for the simulation. Hexahedral is used for time-domain, Tetrahedral for frequency-domain, Surface for integral-equation… |
| `cst_set_mesh_density` | Set global mesh density: cells per wavelength and `min_cells` (steps along the model bounding box's longest edge, a whole-domain setting; use `cst_add_mesh_refinement` for small features). For the Hex map it returns an estimated cell count (free-space, from the model box and maximum frequency), warns above `CST_MESH_WARN_CELLS` and rejects above `CST_MESH_MAX_CELLS` without changing CST. |
| `cst_add_mesh_refinement` | Add local mesh refinement to a specific solid. This creates finer mesh around critical geometry features like feed points, gaps, or thin … |
| `cst_set_adaptive_mesh` | Configure time-domain adaptive mesh refinement, the maximum pass count, and the linear complex S-parameter difference threshold (0 to 1). |
| `cst_get_mesh_info` | Get current mesh statistics and settings. In connected mode this queries the live mesh data; in offline mode it returns the VBA to retrie… |
| `cst_get_mesh_quality` | Extract mesh quality metrics including total cells, aspect ratios, and cells per wavelength. In connected mode this queries actual mesh s… |
| `cst_set_pml_properties` | Configure PML (Perfectly Matched Layer) absorbing boundary properties. Controls the number of absorbing layers and the target reflection … |
| `cst_add_fixpoint_mesh` | Add a fixed mesh point at specific coordinates for precise field sampling. Ensures the mesh contains a node exactly at the specified loca… |

### Solvers (8)

Time domain, frequency domain, eigenmode, IE…

| Tool | What it does |
|------|--------------|
| `cst_configure_time_domain_solver` | Configure the time domain (transient) solver. This is CST's flagship solver for broadband simulations — it excites the structure with a p… |
| `cst_configure_frequency_domain_solver` | Configure CST 2025 volume-mesh frequency-domain methods, native sampling intervals, adaptation, monitor samples and impedance normalization. Does not start a solve. |
| `cst_configure_eigenmode_solver` | Configure the eigenmode solver. Computes resonant frequencies and field distributions of cavity structures. Used for filter design, reson… |
| `cst_configure_integral_equation_solver` | Configure the integral equation (IE) solver. Best for electrically large, open-boundary problems like antenna placement on vehicles, RCS … |
| `cst_get_solver_info` | Get current solver configuration and status. In connected mode this queries the active solver settings; in offline mode it describes expe… |
| `cst_configure_eigenmode_advanced` | Advanced eigenmode solver configuration for higher-order modes. Use this for waveguide mode analysis, cavity resonator design, and filter… |
| `cst_configure_ie_solver_advanced` | Advanced Integral Equation solver configuration for electrically large structures. Provides control over preconditioner, MLFMM accelerati… |
| `cst_configure_multilayer_solver` | Configure the solver for planar multilayer structures. Optimised for antenna-on-PCB, frequency selective surfaces (FSS), and radome analy… |

#### Frequency-domain configuration

`cst_configure_frequency_domain_solver` retains required `f_min` and `f_max` in
the project's frequency unit, conventionally GHz. It sets the global interval
through the documented `Solver.FrequencyRange` route. It does not call
`FDSolver.FrequencyMin`, `FrequencyMax`, `Accuracy`, `Samples` or `SweepType`.

| Argument | Default | Native mapping |
| --- | --- | --- |
| `accuracy` | 1e-6 | `AccuracyTet` or `AccuracyHex`, residual target from 1e-12 to 1e-3 |
| `samples` | 1001 | At least 2, interpreted according to the sweep table below |
| `sweep_type` | `Interpolated` | `SetMethod` sweep selection |
| `mesh_type` | `Tetrahedral` | `Tetrahedral` or `Hexahedral` volume mesh in `SetMethod` |
| `adaptive_mesh` | true | `MeshAdaptionTet` or `MeshAdaptionHex`, plus the interval adaptation flag |
| `include_monitor_frequencies` | true | `AddMonitorSamples`, which can add solved frequencies |
| `normalize_to_fixed_impedance` | true | Emits `AutoNormImpedance=False` when true |
| `fixed_impedance` | 50 | Positive `NormingImpedance` in ohms |

| Exposed sweep | Native method | Sampling semantics |
| --- | --- | --- |
| `Discrete` | `Discrete samples only` | `AddSampleInterval` with `Equidistant` and the requested solved-sample count. Broadband interpolation is disabled. |
| `Interpolated` | `Fast reduced order model` | Tetrahedral only. `Automatic` interval sampling uses `samples` as the solved-sample cap. `SetNumberOfResultDataSamples` sets the interpolated output count. |
| `General purpose` | `General purpose` | Either volume mesh. `Automatic` interval sampling uses `samples` as the solved-sample cap. `SetNumberOfResultDataSamples` sets the interpolated output count. |

All choices call `ResetSampleIntervals("all")` before adding their interval.
Automatic frequency sampling is distinct from adaptive mesh refinement.
Interpolated output points are not independently solved frequency samples.
Enabled monitor frequencies can increase the total number of solved samples.
Native execution errors and offline responses are preserved.

The installed CST 2025 FDSolver help describes `AutoNormImpedance=False` as using
the stimulation-port impedance and says `NormingImpedance` is considered when
the flag is true. The rectangular patch baseline explicitly requests false and
`NormingImpedance=50` with a 50 ohm discrete port. The exposed normalization
option emits that requested flag convention. Do not infer actual normalization
from it alone. Validate the native curve against the 50 ohm Touchstone export.

The documented source is
`Online Help/mergedProjects/VBA_3D/special_vbasolver/special_vbasolver_fdsolver_object.htm`
in the selected CST 2025 installation.

### Simulation control (7)

Run, pause, resume, stop simulations.

| Tool | What it does |
|------|--------------|
| `cst_run_simulation` | Start a CST simulation with the current solver settings and block until it completes (up to timeout_s). The server stays responsive, but … |
| `cst_run_simulation_async` | Start a CST simulation asynchronously (non-blocking). The simulation launches and control returns immediately. Then call cst_wait_for_sim… |
| `cst_get_simulation_status` | Read whether a CST simulation is running and return any solver-run metadata exposed by the CST Python API. This does not show a dialog or… |
| `cst_wait_for_simulation` | Wait a bounded time for the running CST solve to finish, polling only the read-only 'is solver running' flag about every 2 s. Returns sta… |
| `cst_pause_simulation` | Pause a currently running CST simulation. The simulation can be resumed later with cst_resume_simulation. |
| `cst_resume_simulation` | Resume a previously paused CST simulation. Use after cst_pause_simulation to continue from where it stopped. |
| `cst_stop_simulation` | Stop and abort a running CST simulation. Unlike pause, a stopped simulation cannot be resumed — it must be restarted from the beginning. If CST does not acknowledge the stop during a pending async solve, returns status 'unresponsive' with delivered='unknown'. |

### Results (22)

S-parameters, far-field, VSWR, gain, Smith, bandwidth…

| Tool | What it does |
|------|--------------|
| `cst_get_s_parameters` | Extract S-parameter results from a completed CST simulation. Returns S-parameter data (magnitude, phase, real/imaginary) for the specifie… |
| `cst_get_farfield` | Get far-field radiation pattern results from a completed CST simulation at a specific frequency. Returns gain, directivity, radiation eff… |
| `cst_add_field_monitor` | Add a field monitor at a specific frequency to the CST project. Field monitors must be defined before running a simulation to capture fie… |
| `cst_get_impedance` | Return complex impedance: `mode=input` (default) derives Zin from Spp using `z0` (default 50 ohms) with other ports matched; `mode=z_parameter` reads native Zpp with other ports open-circuited. Includes source and assumptions. |
| `cst_get_vswr` | Get Voltage Standing Wave Ratio (VSWR) for a port from a completed CST simulation. VSWR indicates impedance matching quality: 1.0 is perf… |
| `cst_get_gain` | Get antenna gain at a specific frequency from a completed CST simulation. Returns peak gain in dBi and the direction (theta, phi) of maxi… |
| `cst_get_efficiency` | Get antenna radiation efficiency from a completed CST simulation at a specific frequency. Returns total efficiency (including mismatch), … |
| `cst_list_results` | List all available results in the CST result tree. Optionally specify a subtree path to narrow the listing. Useful for discovering what s… |
| `cst_export_result` | Export results as CSV, Touchstone or text. E/H field CSV/TXT exports use configurable `field_samples` (`x`, `y`, `z`; default 32 each), and report the sampling settings used. |
| `cst_get_result_summary` | Get a summary of all key simulation results from a completed CST simulation. Returns an overview of S-parameters, gain, efficiency, and i… |
| `cst_get_s_parameter_phase` | Extract S-parameter phase response from a completed CST simulation. Returns the phase of the specified S-parameter vs frequency. Optional… |
| `cst_get_group_delay` | Compute group delay from S-parameter phase for a port pair. Group delay is defined as tau = -d(phase)/d(2*pi*f) and represents the signal… |
| `cst_get_pattern_cut` | Extract an E-plane, H-plane, or custom radiation pattern cut from a completed CST simulation at a specific frequency. Returns gain vs ang… |
| `cst_get_cross_polarization` | Extract cross-polarization level and cross-polarization discrimination (XPD) from a completed CST simulation. Supports Ludwig-3, Ludwig-2… |
| `cst_get_axial_ratio` | Extract axial ratio for circularly polarized antennas from a completed CST simulation. Axial ratio (AR) indicates the quality of circular… |
| `cst_get_surface_current` | Extract surface current density distribution from a completed CST simulation at a specific frequency. Useful for understanding current fl… |
| `cst_get_efficiency_breakdown` | Get a detailed efficiency breakdown with loss budget from a completed CST simulation. Returns radiation efficiency, total efficiency, and… |
| `cst_get_time_domain_signal` | Extract time-domain port signal waveforms from a completed CST time-domain simulation. Returns incident, reflected, or transmitted signal… |
| `cst_get_smith_chart_data` | Extract Smith chart formatted impedance data from a completed CST simulation. Computes normalized impedance from S11 reflection coefficie… |
| `cst_get_bandwidth` | Calculate impedance bandwidth from S-parameter results. Finds the frequency range where S11 (or VSWR) meets the specified threshold. Retu… |
| `cst_get_radiation_pattern_3d` | Export full 3D radiation pattern data from a completed CST simulation at a specific frequency. Returns gain values over the full sphere i… |
| `cst_get_current_distribution` | Extract volume current distribution from a completed CST simulation at a specific frequency. Complements surface current extraction by pr… |

### Import / export (5)

CAD and Touchstone import/export, far-field export.

| Tool | What it does |
|------|--------------|
| `cst_import_cad` | Import a CAD file into CST Studio. Supports STEP (.stp/.step), IGES (.igs/.iges), STL (.stl), SAT/ACIS (.sat), DXF (.dxf), and OBJ (.obj)… |
| `cst_export_cad` | Export the current CST model (or a specific component) to a CAD format. Supports STL, SAT/ACIS, STEP, IGES, OBJ, and NASTRAN. |
| `cst_import_touchstone` | Import a Touchstone S-parameter file (.s1p, .s2p, .snp) into CST Studio for use as a reference or circuit element. |
| `cst_export_touchstone` | Export S-parameter simulation results to a Touchstone file. Requires a completed simulation with S-parameter data. |
| `cst_export_farfield` | Export far-field radiation pattern data to a file. Requires a completed simulation with far-field monitor results. |

### Parameters & optimizers (11)

Design parameters, sweeps, optimizers, sensitivity, yield.

| Tool | What it does |
|------|--------------|
| `cst_set_parameter` | Set or create a design parameter in CST Studio. Parameters can hold numeric values or string expressions referencing other parameters. Th… |
| `cst_get_parameter` | Get the current value of a design parameter. Returns both the stored expression and the evaluated numeric value. |
| `cst_list_parameters` | List all design parameters in the current CST project with their names, expressions, and evaluated numeric values. |
| `cst_delete_parameter` | Delete a design parameter from the CST project. The parameter must not be referenced by other parameters or geometry. Uses the parameter … |
| `cst_parameter_sweep` | Configure a CST parameter sweep (ParameterSweep object; not a model-history step) that solves once per sample of the parameter. By defaul… |
| `cst_optimizer` | Configure the native CST optimizer (Optimizer object; not a model-history step). Define a goal (minimize, maximize, or target a value for… |
| `cst_multi_objective_optimizer` | Set up a multi-objective optimization with weighted goals and optional constraints. Uses a weighted sum of goals with an evaluation cap; … |
| `cst_sensitivity_analysis` | Set up a one-at-a-time sensitivity analysis to rank parameters by their impact on a result. Varies each parameter individually while keep… |
| `cst_yield_analysis` | Set up a Monte Carlo yield analysis to estimate manufacturing yield. Randomly varies parameters according to their tolerances and evaluat… |
| `cst_constrained_optimizer` | Single-objective optimization with explicit inequality constraints. Example: minimize S11 subject to gain > 8 dBi and bandwidth > 100 MHz… |
| `cst_parameter_interpolation` | Read-only: linearly interpolate a saved 1D result between the two parameter sweep runs that bracket target_value (runs come from a finish… |

### Antenna evaluation (3)

Goal-driven evaluation and refinement helpers.

| Tool | What it does |
|------|--------------|
| `cst_evaluate_antenna` | Evaluate current antenna simulation results against performance goals. Exports S-parameter data and checks VSWR (or return loss) against … |
| `cst_analyze_impedance` | Analyze antenna impedance match quality across frequency bands using S-parameter data. Exports S11 from a completed simulation, computes … |
| `cst_refine_antenna` | Run an automated Nelder-Mead optimization loop to tune CST design parameters toward VSWR goals across specified frequency bands. Each ite… |

### Diagnostics (7)

Logs, delete results, auto-dismiss blocking CST dialogs.

| Tool | What it does |
|------|--------------|
| `cst_delete_results` | Delete simulation results from the current CST project. This prevents the 'Results May Get Incompatible With Model' dialog that blocks au… |
| `cst_read_project_log` | Read solver log files and project status information from the current CST project. Returns solver running state and the contents of the m… |
| `cst_dismiss_dialogs` | Find and dismiss any visible CST dialog windows (error popups, 'Results Incompatible' dialogs, solver warnings). Returns the title and te… |
| `cst_start_dialog_watcher` | Start a background thread that automatically detects and dismisses CST dialog windows as they appear. Essential for long-running operatio… |
| `cst_stop_dialog_watcher` | Stop the background dialog watcher and return its log of all dialogs that were auto-dismissed. Use after completing an operation that req… |
| `cst_check_power_balance` | Read-only power-balance diagnostic. From 1D Results\Power\Excitation [n]\ (Power Stimulated/Accepted/Radiated, Loss in Dielectrics/Metals… |
| `cst_check_model_setup` | Read-only sanity check of a described setup (nothing is sent to CST). Warns when a waveguide port sits on an 'open' (no added space) boun… |

### Antenna templates (13)

Parametric antennas: patch, dipole, horn, Yagi, helix…

| Tool | What it does |
|------|--------------|
| `cst_antenna_patch` | Create a rectangular microstrip patch antenna with calculated dimensions for a target frequency. Supports inset, microstrip, and probe fe… |
| `cst_antenna_dipole` | Create a half-wave dipole antenna at a target frequency. Generates two wire arms with a discrete port at the feed gap. |
| `cst_antenna_monopole` | Create a quarter-wave monopole antenna over a ground plane. Generates a vertical wire element, ground plane, and feed port. |
| `cst_antenna_horn` | Create a pyramidal horn antenna for a target frequency and gain. Generates the waveguide section, flared horn, and waveguide port. |
| `cst_antenna_yagi` | Create a Yagi-Uda antenna with a reflector, driven element, and configurable number of directors. Generates wire elements and a discrete … |
| `cst_antenna_helix` | Create an axial-mode helical antenna for circular polarization. Generates helix coil, ground plane, and feed. |
| `cst_antenna_vivaldi` | Create a Vivaldi (tapered slot) antenna on a dielectric substrate. Generates substrate, exponential taper metallisation, and feed. |
| `cst_antenna_slot` | Create a slot antenna in a ground plane. Generates the ground plane with a resonant slot and microstrip feed. |
| `cst_antenna_ifa` | Create an Inverted-F antenna (IFA) suitable for mobile devices. Generates ground plane, radiating arm, shorting pin, and feed. |
| `cst_antenna_pifa` | Create a Planar Inverted-F Antenna (PIFA) for compact wireless devices. Generates ground plane, top patch, shorting wall, and feed. |
| `cst_antenna_spiral` | Create a wideband Archimedean spiral antenna. Generates two spiral arms with a discrete port feed at the center. |
| `cst_antenna_bowtie` | Create a planar bowtie antenna. Generates two triangular arms with a discrete port at the feed gap. |
| `cst_list_antenna_templates` | List all available parametric antenna templates with descriptions and typical use cases. No arguments required. |

### Antenna arrays (8)

Linear/planar/circular arrays, beam steering, taper.

| Tool | What it does |
|------|--------------|
| `cst_array_linear` | Create a linear antenna array by replicating an element along a chosen axis. Uses Transform.Translate to produce copies named Element_1 t… |
| `cst_array_planar` | Create a 2D planar antenna array with rectangular or triangular lattice. Replicates an element in X and Y using Transform.Translate. |
| `cst_array_circular` | Create a circular antenna array by placing elements at equal angular intervals around a circle of given radius. |
| `cst_array_compute_factor` | Compute the array factor analytically for a linear or planar array. Returns AF(theta) in dB, half-power beamwidth, first null beamwidth, … |
| `cst_array_beam_steering` | Calculate progressive phase weights to steer the main beam to a specified angle. Returns phase weights and VBA to set port phases in CST. |
| `cst_array_taper_design` | Design amplitude taper weights for sidelobe control. Supports uniform, cosine, Hamming, Hanning, Blackman, Taylor, and Chebyshev window f… |
| `cst_array_grating_lobe_analysis` | Analyse whether grating lobes exist for a given element spacing and maximum scan angle. Returns safe spacing and grating lobe angles. |
| `cst_array_mutual_coupling` | Set up a multi-port S-parameter simulation in CST for mutual coupling extraction between array elements. |

### PCB / SI (13)

Stackups, traces, vias, ground planes, Gerber import.

| Tool | What it does |
|------|--------------|
| `cst_pcb_create_stackup` | Create a PCB layer stackup in CST Studio. Generates brick geometry for each layer (signal, ground, power, dielectric) positioned vertical… |
| `cst_pcb_create_trace` | Create a PCB trace (microstrip, stripline, coplanar waveguide, or grounded CPW) in CST Studio. Optionally calculates trace width from a t… |
| `cst_pcb_create_via` | Create a PCB via (through, blind, or buried) in CST Studio. Generates the cylindrical via barrel with specified drill and pad dimensions.… |
| `cst_pcb_create_ground_plane` | Create a ground or power plane with optional cutouts (split planes, isolation slots) in CST Studio. Generates a solid copper brick and su… |
| `cst_pcb_import_gerber` | Import a Gerber/ODB++/DXF file for PCB analysis in CST Studio. Generates VBA for the CST Gerber import wizard. In offline mode, explains … |
| `cst_pcb_list_stackup_templates` | List predefined PCB stackup templates with complete layer definitions. Includes standard 2/4/6-layer FR-4 and RF-grade Rogers stackups. U… |
| `cst_pcb_differential_pair` | Create a differential pair of PCB traces in CST Studio. Generates two parallel bricks separated by a gap and calculates the differential … |
| `cst_pcb_via_model` | Create a detailed PCB via model in CST Studio with parasitic inductance and capacitance estimates. Uses the Goldfarb model for via induct… |
| `cst_pcb_via_fence` | Create a row (or multiple rows) of vias along a path for isolation or Substrate Integrated Waveguide (SIW) construction. Generates an arr… |
| `cst_pcb_cpw_transition` | Create a coplanar waveguide (CPW) to microstrip transition in CST Studio. Generates a tapered geometry that linearly tapers the center co… |
| `cst_pcb_calculate_coupling` | Calculate electromagnetic coupling between parallel PCB traces. Computes even/odd mode impedances, coupling coefficient, and near-end/far… |
| `cst_pcb_siw_waveguide` | Create a Substrate Integrated Waveguide (SIW) in CST Studio. Generates top and bottom copper planes with two rows of via fences forming t… |
| `cst_add_sma_edge_connector` | Add a parametric edge-launch SMA connector at a board edge: PEC body (default 9.5 x 9.5 x 6 mm) standing off the edge by 'gap', PTFE coax… |

### Matching networks (8)

L / Pi / T networks, stubs, quarter-wave, Smith transforms.

| Tool | What it does |
|------|--------------|
| `cst_matching_l_network` | Design an L-section impedance matching network. Computes inductor and capacitor values for matching a source impedance to a load impedanc… |
| `cst_matching_pi_network` | Design a Pi-section impedance matching network (C-L-C or L-C-L). Uses two back-to-back L-sections via a virtual resistance for controllab… |
| `cst_matching_t_network` | Design a T-section impedance matching network (L-C-L). Dual of Pi-network, uses two back-to-back L-sections. Pure Python computation. |
| `cst_matching_stub` | Design a single-stub impedance matching network. Computes the stub length and distance from the load using Smith chart transmission-line … |
| `cst_matching_quarter_wave` | Design a quarter-wave transformer matching network. Supports single and multi-section designs with maximally flat (binomial) or Chebyshev… |
| `cst_matching_create_lumped` | Generate CST VBA code to create a lumped-element matching network. Each component (inductor, capacitor, resistor) is placed as a CST Lump… |
| `cst_impedance_smith_transform` | Apply a reactive element transformation to an impedance on the Smith chart. Supports series L/C, shunt L/C, and transmission line operati… |
| `cst_matching_microstrip_impedance` | Calculate microstrip transmission line characteristic impedance from physical dimensions using the Hammerstad-Jensen model with optional … |

### Publication figures (1)

IEEE-style 1D result and farfield figures from saved projects (PDF/SVG/PNG).

| Tool | What it does |
|------|--------------|
| `cst_plot_1d_results` | Publication-quality (IEEE column, serif, PDF/SVG/PNG) figures of 1D results read offline from a saved .cst via cst.results (no GUI, no so… |

### Farfield figures (2)

Polar cuts, heatmaps and 3D patterns with gain/HPBW/F-B metrics.

| Tool | What it does |
|------|--------------|
| `cst_plot_farfield` | Publication-quality farfield figures (IEEE sizes, serif, grayscale-safe): polar dB cuts (E/H-plane, co/cross-pol when Ludwig-3/spherical … |
| `cst_plot_surface_current` | Top-view surface-current \|J\| map(s) in dB with matplotlib (shared scale across panels optional, maximum marked) plus metrics (max A/m a… |

### Technical drawings (1)

Dimensioned orthographic views of the model with title block and parameter table.

| Tool | What it does |
|------|--------------|
| `cst_technical_drawing` | Render an academic, dimensioned orthographic technical drawing (third-angle top/front/side views, optional isometric) of the CST model. C… |

### VBA escape hatch (3)

Raw VBA execution and built-in VBA object reference.

| Tool | What it does |
|------|--------------|
| `cst_execute_vba` | Execute raw VBA code in CST Studio Suite (history VBA). DISABLED BY DEFAULT in connected mode: it only runs when the server process has t… |
| `cst_vba_help` | Get VBA reference documentation for a CST Studio object. Returns the object description and a list of its common methods and properties. |
| `cst_list_vba_objects` | List available CST Studio VBA objects, optionally filtered by category. Returns object names with brief descriptions. |
