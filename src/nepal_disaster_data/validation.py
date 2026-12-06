"""Schema and provenance validation for disaster event records."""

from datetime import datetime
import json
import math
from pathlib import Path
import re
from urllib.parse import urlparse


HAZARD_TYPES = {
    "earthquake", "flood", "landslide", "fire", "storm",
    "lightning", "drought", "avalanche", "epidemic",
    "heatwave", "coldwave", "high_altitude", "other",
}

EVENT_STATUSES = {
    "reported", "verified", "disputed", "retracted", "illustrative",
}

LOCATION_PRECISIONS = {
    "point", "approximate", "municipality", "district",
    "province", "unknown",
}

SOURCE_TYPES = {
    "official_record", "government_report", "research",
    "news_report", "community_report", "other",
}

IMPACT_STATUSES = {"reported", "estimated", "unknown"}


def _valid_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except ValueError:
        return False


def _valid_url(value):
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _valid_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def validate_event(record):
    """Return a list of validation errors for one event dictionary."""
    errors = []

    if not isinstance(record, dict):
        return ["event must be a JSON object"]

    if record.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'")

    event_id = record.get("event_id")
    if not isinstance(event_id, str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._:-]{2,79}", event_id
    ):
        errors.append("event_id must be 3-80 safe identifier characters")

    if record.get("hazard_type") not in HAZARD_TYPES:
        errors.append("hazard_type is not in the supported vocabulary")

    if record.get("event_status") not in EVENT_STATUSES:
        errors.append("event_status must be reported, verified, disputed, retracted, or illustrative")

    for field in ("occurred_at", "recorded_at"):
        if not _valid_timestamp(record.get(field)):
            errors.append(field + " must be an ISO 8601 timestamp with timezone")

    location = record.get("location")
    if not isinstance(location, dict):
        errors.append("location must be an object")
        location = {}

    if location.get("precision") not in LOCATION_PRECISIONS:
        errors.append("location.precision is not supported")

    latitude = location.get("latitude")
    longitude = location.get("longitude")

    if (latitude is None) != (longitude is None):
        errors.append("latitude and longitude must be provided together")

    if latitude is not None and longitude is not None:
        if not _valid_number(latitude) or not -90 <= latitude <= 90:
            errors.append("location.latitude must be between -90 and 90")
        if not _valid_number(longitude) or not -180 <= longitude <= 180:
            errors.append("location.longitude must be between -180 and 180")

    sources = record.get("sources")
    source_ids = set()

    if not isinstance(sources, list) or not sources:
        errors.append("sources must contain at least one evidence source")
        sources = []

    for index, source in enumerate(sources):
        prefix = "sources[" + str(index) + "]"
        if not isinstance(source, dict):
            errors.append(prefix + " must be an object")
            continue

        source_id = source.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(prefix + ".source_id is required")
        elif source_id in source_ids:
            errors.append(prefix + ".source_id must be unique")
        else:
            source_ids.add(source_id)

        for field in ("publisher", "title"):
            if not isinstance(source.get(field), str) or not source[field].strip():
                errors.append(prefix + "." + field + " is required")

        if not _valid_url(source.get("url")):
            errors.append(prefix + ".url must be an HTTP or HTTPS URL")

        if not _valid_timestamp(source.get("accessed_at")):
            errors.append(prefix + ".accessed_at must include a timezone")

        if source.get("source_type") not in SOURCE_TYPES:
            errors.append(prefix + ".source_type is not supported")

    impacts = record.get("impacts", [])
    if not isinstance(impacts, list):
        errors.append("impacts must be a list")
        impacts = []

    for index, impact in enumerate(impacts):
        prefix = "impacts[" + str(index) + "]"
        if not isinstance(impact, dict):
            errors.append(prefix + " must be an object")
            continue

        if not isinstance(impact.get("metric"), str) or not impact["metric"].strip():
            errors.append(prefix + ".metric is required")

        if not isinstance(impact.get("unit"), str) or not impact["unit"].strip():
            errors.append(prefix + ".unit is required")

        status = impact.get("status")
        if status not in IMPACT_STATUSES:
            errors.append(prefix + ".status must be reported, estimated, or unknown")

        source_id = impact.get("source_id")
        if source_id not in source_ids:
            errors.append(prefix + ".source_id must reference a source in this event")

        value = impact.get("value")
        if status == "unknown":
            if value is not None:
                errors.append(prefix + ".value must be null when status is unknown")
        elif not _valid_number(value) or value < 0:
            errors.append(prefix + ".value must be a non-negative finite number")

        low = impact.get("uncertainty_low")
        high = impact.get("uncertainty_high")

        if low is not None and (not _valid_number(low) or low < 0):
            errors.append(prefix + ".uncertainty_low must be non-negative")
        if high is not None and (not _valid_number(high) or high < 0):
            errors.append(prefix + ".uncertainty_high must be non-negative")

        if low is not None and high is not None:
            if _valid_number(low) and _valid_number(high) and low > high:
                errors.append(prefix + ".uncertainty_low cannot exceed uncertainty_high")

        if status == "estimated" and _valid_number(value):
            if low is not None and _valid_number(low) and low > value:
                errors.append(prefix + ".uncertainty_low cannot exceed value")
            if high is not None and _valid_number(high) and high < value:
                errors.append(prefix + ".uncertainty_high cannot be below value")

    return errors


def validate_records(records):
    """Validate a collection and detect duplicate event identifiers."""
    errors = []
    seen_ids = set()

    if not isinstance(records, list):
        return ["dataset must contain a list of event records"]

    for index, record in enumerate(records):
        prefix = "record[" + str(index) + "]"
        for error in validate_event(record):
            errors.append(prefix + ": " + error)

        if isinstance(record, dict):
            event_id = record.get("event_id")
            if isinstance(event_id, str):
                if event_id in seen_ids:
                    errors.append(prefix + ": duplicate event_id " + event_id)
                seen_ids.add(event_id)

    return errors


def validate_file(file_path):
    """Validate a JSON or JSONL dataset file and return errors."""
    path = Path(file_path)

    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        return ["cannot read file: " + str(exc)]

    try:
        if path.suffix.lower() == ".jsonl":
            records = []
            for line_number, line in enumerate(content.splitlines(), start=1):
                if not line.strip():
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    return [
                        "line " + str(line_number) + ": invalid JSON: " + str(exc)
                    ]
        else:
            document = json.loads(content)
            if isinstance(document, dict) and "events" in document:
                records = document["events"]
            elif isinstance(document, list):
                records = document
            else:
                records = [document]
    except json.JSONDecodeError as exc:
        return ["invalid JSON: " + str(exc)]

    return validate_records(records)
