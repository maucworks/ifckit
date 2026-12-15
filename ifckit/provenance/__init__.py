# This file was generated with the assistance of an AI coding tool.

"""
ifckit.provenance
================

Delivery provenance: unsigned DPP manifest construction (spec: MIT ``dpp-spec``).

Importing this subpackage never pulls signing into the library: key
handling and the ``dpp sign`` step live in the calling application.
"""

from ifckit.provenance.builder import DOMAIN_BIM_IFC, build_manifest

__all__ = ["DOMAIN_BIM_IFC", "build_manifest"]
