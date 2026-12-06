"""Validation for source-discovery catalogues."""

import json
from pathlib import Path
from urllib.parse import urlparse


LICENSE_STATUSES = {
    "verified_open",
    "verified_restricted",
    "not_verified",
    "unknown",
}


def validate_catalogue_file(file_path):
    """Validate catalogue structure and source provenance fields."""
    path = Path(file_path)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        return ["cannot read catalogue: " + str(exc)]
    except json.JSONDecodeError as exc:
        return ["invalid catalogue JSON: " + str(exc)]

    if not isinstance(data, dict):
        return ["catalogue must be a JSON object"]

    errors = []

    if data.get("catalogue_version") != "1.0":
        errors.append("catalogue_version must be '1.0'")

    note = data.get("catalogue_note")
    if not isinstance(note, str) or not note.strip():
        errors.append("catalogue_note is required")

    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty list")
        return errors

    seen_ids = set()

    for index, source in enumerate(sources):
        prefix = "sources[" + str(index) + "]"

        if not isinstance(source, dict):
            errors.append(prefix + " must be an object")
            continue

        source_id = source.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(prefix + ".source_id is required")
        elif source_id in seen_ids:
            errors.append(prefix + ".source_id must be unique")
        else:
            seen_ids.add(source_id)

        for field in ("publisher", "title", "access_method", "reuse_note"):
            value = source.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(prefix + "." + field + " is required")

        url = source.get("url")
        parsed = urlparse(url) if isinstance(url, str) else None
        if not parsed or parsed.scheme not in {"http", "https"} or not parsed.netloc:
            errors.append(prefix + ".url must be an HTTP or HTTPS URL")

        if source.get("license_status") not in LICENSE_STATUSES:
            errors.append(prefix + ".license_status is not supported")

    return errors
