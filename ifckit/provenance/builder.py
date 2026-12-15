# This file was generated with the assistance of an AI coding tool.

"""
ifckit.provenance.builder
=========================

Unsigned DPP manifest construction from in-memory delivery bytes.

The single spec source of truth is the MIT ``dpp-spec`` package; this
module only feeds it the bytes the library already holds plus the
domain metadata the caller supplies. Key handling and the ``dpp sign``
step live in the calling application, never here.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

try:
    import dpp_spec
except ImportError as exc:
    raise ImportError("ifckit.provenance needs the 'dpp' extra: pip install 'ifckit[dpp]'") from exc

#: Domain identifier for IFC building deliveries.
DOMAIN_BIM_IFC = "bim-ifc/1.0"


def build_manifest(
    artifacts: Mapping[str, bytes],
    *,
    domain: str | None = None,
    description: str | None = None,
    created: str | None = None,
    meta: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build an unsigned ``dpp/1.0`` manifest over in-memory artifacts.

    Args:
        artifacts: Relative delivery paths mapped to their exact bytes,
            listed in mapping order.
        domain: Domain schema identifier (e.g. ``bim-ifc/1.0``).
        description: Human-readable description of the delivery.
        created: UTC timestamp (``YYYY-MM-DDTHH:MM:SSZ``); now when omitted.
        meta: Domain metadata, stored under
            ``extensions[<domain or "bim-ifc/1.0">]`` when given.

    Returns:
        Unsigned manifest dict: ``dpp/1.0``, no ``signature``, with a
        recomputed ``manifest_id``. Full schema validation only passes
        after the application signs it via the ``dpp`` CLI.

    Raises:
        ValueError: Empty artifact set, or a path problem (byte length,
            NFC, case-folding collision). Paths are vetted before a
            single byte is hashed, mirroring ``dpp verify``.
    """
    if not artifacts:
        raise ValueError("at least one artifact is required")
    problems = dpp_spec.check_paths([{"path": path} for path in artifacts])
    if problems:
        detail = "; ".join(f"{path}: {problems[path]}" for path in artifacts if path in problems)
        raise ValueError(f"invalid artifact paths: {detail}")
    entries = []
    for path, data in artifacts.items():
        digest, size = dpp_spec.hash_bytes(data)
        entries.append({"path": path, "hash": digest, "size": size})
    manifest = dpp_spec.new_manifest(created=created, domain=domain, description=description)
    manifest["artifacts"] = entries
    if meta is not None:
        manifest["extensions"] = {(domain or DOMAIN_BIM_IFC): dict(meta)}
    return dpp_spec.recompute_id(manifest)
