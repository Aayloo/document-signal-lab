"""Document Signal Lab contract package."""

from .contracts import (
    ANNOTATION_FIELDS,
    PROJECT_ROOT,
    load_json,
    validate_annotation_header,
    validate_candidate_manifest,
    validate_integration_config,
    validate_project_config,
)

__all__ = [
    "ANNOTATION_FIELDS",
    "PROJECT_ROOT",
    "load_json",
    "validate_annotation_header",
    "validate_candidate_manifest",
    "validate_integration_config",
    "validate_project_config",
]

