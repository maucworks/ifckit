# Changelog

All notable changes to this project will be documented in this file.
Format: [Conventional Commits](https://www.conventionalcommits.org/) — `type(scope): description`

## [Unreleased]

### Added — unsigned DPP manifest building (opt-in)

- `feat(provenance)`: new `ifckit.provenance.build_manifest` constructs
  unsigned `dpp/1.0` manifests from in-memory delivery bytes via the MIT
  `dpp-spec` 1.0.x package (`pip install ifckit[dpp]`). Paths are vetted
  before hashing, `manifest_id` is recomputed, domain metadata lands
  under `extensions["bim-ifc/1.0"]`. Signing stays app-only: no key
  handling, no signing backends, no subprocess in the library path.

## [0.5.0]

### Changed — hard ifcopenshell dependency

- `feat(deps)!`: `pip install ifckit` now brings `ifcopenshell` as a core
  install dependency (same proven pin: `>=0.8.4.post1,<=0.9.0`). The
  builder core imports ifcopenshell unconditionally, so the previous
  "without ifcopenshell (JSON/schema tools only)" install was a broken
  promise; the `[ifc]` extra remains as a compatibility alias for the
  same pin.

### Changed — geometrykit 0.6.1 adoption

- `deps(geometry)`: proven band `>=0.6.0,<0.6.2`; upper bound moved only
  after the new version proved green over the full suite. geometrykit
  0.6.1 fixes the `Path.plane` frame (z-axis carries the path normal
  where 0.6.0 stood the plane edge-on) and the line-path `Path.normal`;
  the mirrored `TestPathPlane` expectation aligns with upstream and the
  frame-dependent downstream suites (tapered extrusion, frames,
  rhinokit) re-verified green.

### Added — Rhino path assembly and repo-boundary enforcement

- `feat(rhinokit)`: explode-free Rhino → Path assembly. `polyline_to_path`
  handles point sequences, `TryGetPolyline` curves, and PolyCurve/
  PolylineCurve segment walks (`SegmentCount`/`SegmentCurve`, no
  `Explode()` reliance); closed inputs drop the duplicate end point.
  `curves_to_path` routes polyline curves fast and classifies segments
  through one shared appender.
- `chore(release)`: repo-boundary enforcement — `tools/check_boundary.py`
  scans tracked content and pending commit messages for check-out/plan
  vocabulary; `tests/test_repo_boundary.py` runs it in the default
  suite; check-out mentions were removed from tracked content.

### Fixed — reload order

- `fix(reload)`: `ifckit.profiles.derived` and `ifckit.profiles.sections`
  join `_RELOAD_ORDER`. Concrete profile modules missing from the order
  silently dropped out of `RegisterProfileType._registry` after a
  Grasshopper live-reload, failing `dispatch_from_dict` ("Unknown
  profile_type 'derived'"). Coverage: the order must list every concrete
  profile module (discovered structurally) and dispatch must survive
  `reload_all()` — checked in a child process, since `reload_all()`
  re-executes ifckit modules and rebinds enum/class identities.

## [0.4.0]

### Changed — geometry ownership move

- `feat(geometry)!`: `ifckit.geometry` resolves to geometrykit
  (`geometrykit>=0.6.0,<0.6.1`, the single required runtime
  dependency): primitives, biarc, spiral, transform, subdivision,
  patterns, path (+ installed IFC bridge), field, surface, curve,
  intersection and panel_report are facades over the promoted
  implementations. Deliberate, suite-covered kernel deltas: kernel
  evaluation/projection/interpolation, P-0 Coons default for C0
  four-curve patches, kernel 2D intersection. OCC oracle paths stay
  available; IFC-coupled code (`profiles`, builders, `ifc_geom`)
  stays in ifckit by design.

## [0.3.3]

### Added — geometry reports and identity

- `feat(geometry): id and free-form meta on Vec/Plane/Line/Arc/Curve/`
  `Surface/Path` (uuid4 default, except value-semantic Vec). `to_dict`/
  `from_dict` roundtrip both. Copies and rigid transforms preserve
  identity; trim/tessellate/fillet/offset derive with `derived_from`.
- `feat(geometry): homogeneous .report()` objects (immutable, `to_dict()`
  at the JSON boundary, human `__str__`). New measures: `Path.area` and
  `Curve.area` (closed only, Newell-projected), `Surface.area` (OCC
  tessellation sum, `None` without OCC). `Path.find()` searches segments
  and nested holes by id and metadata subset-match.

## [0.3.2]

### Fixed — Rhino 8 support

- `fix(compat): support Python 3.9 and ifcopenshell 0.8.4` (Rhino 8
  ships CPython 3.9; 0.8.4.post1 is the last release with 3.9 wheels).
  `make_serializer()` handles the 0.8 serializer API via capability
  detection; `require_version()` accepts `>=0.8.4,<0.10`;
  `requires-python` back to `>=3.9`. Proven by the local matrix
  (1714 passed on 3.9 + 0.8.4.post1).
- `fix(packaging): ifcopenshell band >=0.8.4.post1,<=0.9.0` (was exact
  `==0.9.0`). Min is the proven Rhino line, max the current version at
  release; resolvers pick 0.8.4.post1 on 3.9 and 0.9.0 on 3.10+
  automatically. Max moves only after matrix proof at release time.

## [0.3.1]

### Fixed — geom ownership

- `fix(model): export skips IfcOpeningElement voids by default`
  (`serialize_to_file()`/`export()` take `skip_openings=True`; void boxes
  no longer render as solid). `serialize_to_file()` also takes
  `num_threads` (default 1, status quo).
- `fix(packaging): occ out of the all extra` — `pip install ifckit[all]`
  resolves again (pythonocc-core is conda-forge only; documented in
  AGENTS.md). `require_version()` enforces the 0.9 line (`>=0.9,<0.10`).

## [Unreleased]

### Added — interactive preview (patch API, selective tessellation)

- `feat(model): IfcModel.apply_delta(elements)` mutates the same `IfcFile`
  in place: new elements are built, changed ones rebuilt with preserved
  `GlobalId` (`global_id` wins, else `guid_for_id(id)`), unchanged ones
  skipped via signature cache. Returns changed GUIDs for selective
  re-tessellation. Host replacement cascades to openings/fills (resend
  them in the same delta).
- `feat(model): iter_mesh_dicts(include_guids=...)` diff-contract —
  selective tessellation yields dicts identical to a full pass for those
  GUIDs, so callers can splice by `guid` (regression-tested).
- `feat(geom_backend): tessellation presets "final" (0.05/0.8, status quo)`
  and `"interactive" (0.5/1.5)` via `make_settings(preset=...)` (or
  positionally) and `iter_mesh_dicts/to_mesh_dicts(preset=...)`; explicit
  dict keys win. Opening booleans dominate cost (~48x a bare wall), curves
  gain most from coarse (~44 ms → ~0.6 ms on a 270° beam).
- `feat(geom_backend): shapes_to_chunks` + `IfcModel.iter_chunks/to_chunks`
  serialise the same shapes as float32/uint32 bytes with a
  translation-invariant `profile_key` (sha1 of offset-normalised positions)
  and `offset`, so viewers can instance identical products and diff by
  `guid`. Binary payload is smaller than the JSON mesh dicts.
- `fix(model): export serialises the in-memory file directly`
  (`serialize_to_file` already accepted file objects); the
  write-temp-`.ifc`-and-reread roundtrip is gone, so preview/export ticks
  perform no scratch-file I/O (regression-tested).
- `feat(model): add(validate=False)` / `apply_delta(validate=False)` skip
  rebuild-time validation for pre-validated preview ticks (default True).
  cProfile on a 20-wall rebuild tick: 56602 → 56137 calls, 17.0 → 16.7 ms —
  validation is a small share of a tick; the switch trims object churn,
  tessellation still dominates.
- `feat(model): ModelSession` holds one model and bundles `apply_delta`
  with selective tessellation per tick (`tick()` returns changed GUIDs +
  chunks/dicts, `full=True` for everything), caching geometry settings.
  `examples/preview_session.py` drives 3 ticks on one session.
  End-to-end tick (5 walls, 1 changed, interactive): apply 1.2 ms +
  tessellate 1.9 ms + JSON-serialise ~0.0 ms; 354 B JSON vs 240 B chunks.

### Added — plane tweening

- `feat(geometry): Plane.tween(plane0, plane1, num)` interpolates `num`
  right-handed frames strictly between two frames (origins lerped,
  orientations quaternion-slerped along the shortest arc). Raises on
  exactly 180°-apart frames (undefined shortest arc) and on `num` < 1.
- `feat(geometry): Path.tween(path0, path1, num)` interpolates `num`
  paths strictly between two identically structured paths (same segment
  count/types/order, open/closed, hole count and hole structure —
  else `ValueError`). Lines lerp endpoints, arcs lerp start/mid/end
  and are re-fit through those points (shared vertices stay exactly
  shared); full circles use parameter fallback. Holes tween pairwise.

### Fixed — ifcopenshell 0.9

- `fix(model): export via geom_backend op ifcopenshell 0.9 serializer-API`.
  New module `ifckit/geom_backend.py` is the single touchpoint for
  `ifcopenshell.geom` (settings, serializers, GUID shape iteration, viewer
  mesh dicts);   `IfcModel.export()` delegates to it. Pinned to ifcopenshell == 0.9.0
  (exact pin: the 0.8 → 0.9 minor bump broke the serializer API, so the
  range is deliberately not left open; no 0.8 fallback).
- Version bumped to 0.3.0 (ifcopenshell 0.9 baseline).
- `feat(model): iter_mesh_dicts/to_mesh_dicts` stream guid-keyed viewer
  mesh dicts from the in-memory file (no temp roundtrip).
- `feat(geom_backend): guid_for_id` derives a deterministic 22-char
  GlobalId from a stable element id; `iter_shapes`/`iter_mesh_dicts`
  accept `include_guids` for selective re-tessellation.
- `fix(model): export skips IfcOpeningElement voids by default`.
  `serialize_to_file()`/`IfcModel.export()` take `skip_openings=True`
  (void boxes no longer render as solid in viewer files); pass
  `skip_openings=False` for the old behavior. `serialize_to_file()`
  also takes `num_threads` (default 1, status quo).

### Added — doors, windows, openings (M1–M6)

**Elements**
- `ifckit/elements/opening.py`: `PendingOpening`, `PendingDoor`, `PendingWindow`
  with full `to_dict`/`from_dict`, enum validation, and auto-registration.
  Constants: `DOOR_OPERATION_TYPES`, `WINDOW_TYPES`, `OPENING_HOST_IFC_CLASSES`.
- `ifckit/elements/types.py`: `PendingTypeObject`, `PendingDoorType`,
  `PendingWindowType` with all IFC lining/panel pset fields as optional floats
  and deterministic SHA-256 `type_key`.

**Builders**
- `ifckit/builders/opening.py`: `build_opening()` — creates `IfcOpeningElement`
  + `IfcRelVoidsElement` + spatial containment.
- `ifckit/builders/door_window.py`: `build_door()`, `build_window()` — creates
  fill entities, `IfcRelFillsElement`, containment, optional `IfcRelDefinesByType`.
  `_assign_type()` reuses an existing relation rather than creating duplicates.
- `ifckit/builders/types.py`: `build_door_type()`, `build_window_type()` —
  IFC4 `IfcDoorType`/`IfcWindowType`; IFC2X3 `IfcDoorStyle`/`IfcWindowStyle`;
  all lining + panel psets written via `IfcRelDefinesByProperties`.

**Model API**
- `IfcModel.add_opening(pending, host, container)` — validated, host-class-
  checked, returns `EntityHandle`.
- `IfcModel.add_door(pending, opening, container, door_type=None)`.
- `IfcModel.add_window(pending, opening, container, window_type=None)`.
- `IfcModel.add_door_type(pending)` / `add_window_type(pending)` — model-local
  type cache keyed by `type_key`; collision detection on mismatched parameters.

**JSON build (3-pass)**
- `validate_json()` extended: validates `door_types`, `window_types`,
  per-storey `openings`, `doors`, `windows` sections.
- `build()` now runs a 3-pass build:
  1. Spatial hierarchy + host elements (unchanged); elements with an `"id"`
     field are registered in a flat `id_map`.
  2. Door/window types (root-level) + openings (per-storey, `host_ref` →
     host `id`).
  3. Doors + windows (per-storey, `opening_ref` → opening `id`, optional
     `type_ref` → type name/key).
- `build_from_json()` unchanged.

**Grasshopper components**
- `gh_create_opening.py` — insert plane + width/height + host_id → opening JSON.
- `gh_create_door.py` — opening_id + dimensions + operation_type + type_ref → door JSON.
- `gh_create_window.py` — opening_id + dimensions + window_type + type_ref → window JSON.
- `gh_create_door_type.py` — type parameters → door type JSON (root `door_types`).
- `gh_create_window_type.py` — type parameters → window type JSON (root `window_types`).
- `gh_build_json.py` extended: new inputs `openings_in`, `doors_in`, `windows_in`,
  `door_types_in`, `window_types_in`; flat inputs merged into first storey.

**Tests** — 887 tests total (up from 801):
- `tests/elements/test_opening.py` (64 tests)
- `tests/elements/test_doors_windows_types.py` (48 tests)
- `tests/builders/test_opening_builder.py`
- `tests/builders/test_door_window_builder.py`
- `tests/builders/test_type_builders.py`
- `tests/test_model_doors_windows.py`
- `tests/test_json_build_openings.py` (24 tests)

### Added — earlier milestones
- `ifckit/geometry`: `Vec`, `Plane`, `Line`, `Arc`, `Polyline`, `Path`,
  `parallel_transport_frames` — framework-agnostic geometry primitives
- `pyproject.toml` with `ifcopenshell` dependency and dev extras
- `PLAN.md` — full milestone-based implementation plan
