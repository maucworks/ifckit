# This file was generated with the assistance of an AI coding tool.
"""Provenance builder tests (unsigned invariants + library isolation)."""

import ast
import re
import sys
from pathlib import Path

import pytest

dpp_spec = pytest.importorskip("dpp_spec", reason="needs the ifckit[dpp] extra")

from ifckit.provenance import DOMAIN_BIM_IFC, build_manifest  # noqa: E402

IFC_BYTES = b"wall-1"
CFG_BYTES = b"config-1"
# sha256 vectors for the fixtures above (lengths 6 and 8).
IFC_HASH = "sha256:da03a89c4684c6b94ca48ce731bdf5e4e57e39ac755fe519211e09bb39e916e9"
CFG_HASH = "sha256:44b25fd6993edeb3b8ded5d90a7ed24479b70103fe0653e3cf5facadbfb1d1df"
CREATED = "2026-12-15T12:00:00Z"


def test_build_minimal_manifest_matches_spec_shape():
    manifest = build_manifest(
        {"project.ifc": IFC_BYTES, "config.json": CFG_BYTES}, created=CREATED
    )
    assert manifest["schema"] == "dpp/1.0"
    assert manifest["created"] == CREATED
    assert manifest["artifacts"] == [
        {"path": "project.ifc", "hash": IFC_HASH, "size": 6},
        {"path": "config.json", "hash": CFG_HASH, "size": 8},
    ]
    assert manifest["metadata"] == {}
    assert manifest["extensions"] == {}
    assert manifest["supersedes"] is None
    assert "signature" not in manifest and "signed_by" not in manifest
    assert manifest["manifest_id"] == dpp_spec.recompute_id(manifest)["manifest_id"]


def test_build_with_domain_and_meta():
    meta = {"authoring_tool": "ifckit 0.5.0", "project": "demo"}
    manifest = build_manifest(
        {"project.ifc": IFC_BYTES},
        domain=DOMAIN_BIM_IFC,
        description="demo delivery",
        created=CREATED,
        meta=meta,
    )
    assert manifest["domain"] == "bim-ifc/1.0"
    assert manifest["description"] == "demo delivery"
    assert manifest["extensions"] == {"bim-ifc/1.0": meta}


def test_meta_follows_custom_domain():
    manifest = build_manifest(
        {"project.ifc": IFC_BYTES},
        domain="x-custom/1.0",
        created=CREATED,
        meta={"k": "v"},
    )
    assert manifest["extensions"] == {"x-custom/1.0": {"k": "v"}}


def test_empty_artifacts_rejected():
    with pytest.raises(ValueError, match="at least one artifact"):
        build_manifest({})


def test_casefold_collision_rejected_before_hashing():
    with pytest.raises(ValueError, match="Model.IFC.*model.ifc|model.ifc.*Model.IFC"):
        build_manifest({"Model.IFC": b"a", "model.ifc": b"b"})


def test_oversize_segment_rejected():
    with pytest.raises(ValueError, match="segment longer than"):
        build_manifest({f"{'a' * 300}.ifc": b"a"})


def test_tamper_is_evident():
    manifest = build_manifest({"project.ifc": IFC_BYTES}, created=CREATED)
    digest, _ = dpp_spec.hash_bytes(b"wall-2")
    assert digest != manifest["artifacts"][0]["hash"]


def test_unsigned_manifest_awaits_application_signature():
    """Full schema validation needs ``signed_by``/``signature`` (app-only)."""
    manifest = build_manifest({"project.ifc": IFC_BYTES}, created=CREATED)
    with pytest.raises(Exception, match="signed_by"):
        dpp_spec.validate(manifest)


def _provenance_sources() -> list[Path]:
    import ifckit.provenance

    root = Path(ifckit.provenance.__file__).parent
    return sorted(root.glob("*.py"))


def test_only_spec_and_stdlib_imports():
    """The subpackage imports only ``dpp-spec``, stdlib and itself."""
    stdlib = set(sys.stdlib_module_names)
    for path in _provenance_sources():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    continue  # relative: inside the subpackage itself
                mods = [node.module or ""]
            else:
                continue
            for mod in mods:
                if mod.startswith("ifckit.provenance"):
                    continue  # absolute self-import inside the subpackage
                assert mod.split(".")[0] in stdlib | {"dpp_spec"}, f"{path.name}: {mod}"


def test_no_signing_tooling_names():
    """No key/tooling names in the lib path (signing is app-only)."""
    banned = re.compile(
        r"\b(gpg|gnupg|openssl|pinentry|passphrase|privkey|keyring|secret"
        r"|subprocess|shutil)\b|data.provenance.protocol",
        re.IGNORECASE,
    )
    offenders = [
        f"{p.name}:{i + 1}"
        for p in _provenance_sources()
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines())
        if banned.search(line)
    ]
    assert offenders == []
