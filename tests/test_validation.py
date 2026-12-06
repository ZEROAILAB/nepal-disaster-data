import json
import tempfile
import unittest
from pathlib import Path

from nepal_disaster_data.validation import (
    validate_event,
    validate_file,
    validate_records,
)

from nepal_disaster_data.catalogue import validate_catalogue_file


def valid_event():
    return {
        "schema_version": "1.0",
        "event_id": "np-example-001",
        "hazard_type": "flood",
        "event_status": "illustrative",
        "occurred_at": "2026-01-01T08:00:00+05:45",
        "recorded_at": "2026-01-01T10:00:00+05:45",
        "location": {
            "province": "Example Province",
            "district": "Example District",
            "municipality": "Example Municipality",
            "precision": "unknown",
            "latitude": None,
            "longitude": None,
        },
        "sources": [
            {
                "source_id": "example-source",
                "publisher": "Example Publisher",
                "title": "Synthetic example reference",
                "url": "https://example.org/example",
                "accessed_at": "2026-01-02T00:00:00Z",
                "source_type": "other",
            }
        ],
        "impacts": [],
    }


class TestEventValidation(unittest.TestCase):
    def test_valid_event(self):
        self.assertEqual(validate_event(valid_event()), [])

    def test_rejects_wrong_schema_version(self):
        data = valid_event()
        data["schema_version"] = "2.0"
        self.assertTrue(any("schema_version" in e for e in validate_event(data)))

    def test_rejects_invalid_event_id(self):
        data = valid_event()
        data["event_id"] = "x"
        self.assertTrue(any("event_id" in e for e in validate_event(data)))

    def test_rejects_unknown_hazard(self):
        data = valid_event()
        data["hazard_type"] = "magic"
        self.assertTrue(any("hazard_type" in e for e in validate_event(data)))

    def test_rejects_naive_timestamp(self):
        data = valid_event()
        data["occurred_at"] = "2026-01-01T08:00:00"
        self.assertTrue(any("occurred_at" in e for e in validate_event(data)))

    def test_rejects_missing_sources(self):
        data = valid_event()
        data["sources"] = []
        self.assertTrue(any("sources" in e for e in validate_event(data)))

    def test_rejects_bad_source_url(self):
        data = valid_event()
        data["sources"][0]["url"] = "not-a-url"
        self.assertTrue(any(".url" in e for e in validate_event(data)))

    def test_rejects_unzoned_access_time(self):
        data = valid_event()
        data["sources"][0]["accessed_at"] = "2026-01-02T00:00:00"
        self.assertTrue(any("accessed_at" in e for e in validate_event(data)))

    def test_rejects_coordinate_pair_mismatch(self):
        data = valid_event()
        data["location"]["latitude"] = 27.7
        self.assertTrue(any("provided together" in e for e in validate_event(data)))

    def test_rejects_out_of_range_coordinates(self):
        data = valid_event()
        data["location"]["latitude"] = 120
        data["location"]["longitude"] = 85
        self.assertTrue(any("latitude" in e for e in validate_event(data)))

    def test_accepts_valid_coordinates(self):
        data = valid_event()
        data["location"]["latitude"] = 27.7172
        data["location"]["longitude"] = 85.3240
        data["location"]["precision"] = "approximate"
        self.assertEqual(validate_event(data), [])

    def test_rejects_boolean_impact_value(self):
        data = valid_event()
        data["impacts"] = [{
            "metric": "people_affected",
            "value": True,
            "unit": "people",
            "status": "reported",
            "source_id": "example-source",
        }]
        self.assertTrue(any("non-negative finite number" in e for e in validate_event(data)))

    def test_rejects_unreferenced_impact_source(self):
        data = valid_event()
        data["impacts"] = [{
            "metric": "people_affected",
            "value": 10,
            "unit": "people",
            "status": "reported",
            "source_id": "missing-source",
        }]
        self.assertTrue(any("must reference a source" in e for e in validate_event(data)))

    def test_rejects_unknown_impact_with_value(self):
        data = valid_event()
        data["impacts"] = [{
            "metric": "people_affected",
            "value": 10,
            "unit": "people",
            "status": "unknown",
            "source_id": "example-source",
        }]
        self.assertTrue(any("must be null" in e for e in validate_event(data)))

    def test_rejects_inconsistent_uncertainty(self):
        data = valid_event()
        data["impacts"] = [{
            "metric": "people_affected",
            "value": 10,
            "unit": "people",
            "status": "estimated",
            "source_id": "example-source",
            "uncertainty_low": 12,
            "uncertainty_high": 15,
        }]
        self.assertTrue(any("cannot exceed value" in e for e in validate_event(data)))

    def test_rejects_duplicate_event_ids(self):
        event = valid_event()
        errors = validate_records([event, event])
        self.assertTrue(any("duplicate event_id" in e for e in errors))

    def test_rejects_non_object_record(self):
        self.assertTrue(validate_event("not an object"))


class TestFileValidation(unittest.TestCase):
    def test_valid_json_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.json"
            path.write_text(json.dumps([valid_event()]), encoding="utf-8")
            self.assertEqual(validate_file(path), [])

    def test_valid_jsonl_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text(json.dumps(valid_event()) + "\n", encoding="utf-8")
            self.assertEqual(validate_file(path), [])

    def test_rejects_invalid_jsonl_line(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text('{"event_id":\n', encoding="utf-8")
            self.assertTrue(any("line 1" in e for e in validate_file(path)))

    def test_rejects_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            self.assertTrue(any("cannot read file" in e for e in validate_file(path)))


if __name__ == "__main__":
    unittest.main()


class TestCatalogueValidation(unittest.TestCase):
    def valid_catalogue(self):
        return {
            "catalogue_version": "1.0",
            "catalogue_note": "Test catalogue; license status must be checked.",
            "sources": [
                {
                    "source_id": "test-source",
                    "publisher": "Test Publisher",
                    "title": "Test dataset",
                    "url": "https://example.org/data",
                    "access_method": "public_website",
                    "license_status": "not_verified",
                    "reuse_note": "Check provider terms before reuse."
                }
            ]
        }

    def write_catalogue(self, directory, data):
        path = Path(directory) / "sources.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_valid_catalogue(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_catalogue(directory, self.valid_catalogue())
            self.assertEqual(validate_catalogue_file(path), [])

    def test_rejects_invalid_url(self):
        with tempfile.TemporaryDirectory() as directory:
            data = self.valid_catalogue()
            data["sources"][0]["url"] = "not-a-url"
            path = self.write_catalogue(directory, data)
            self.assertTrue(any(".url" in e for e in validate_catalogue_file(path)))

    def test_rejects_duplicate_source_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            data = self.valid_catalogue()
            data["sources"].append(dict(data["sources"][0]))
            path = self.write_catalogue(directory, data)
            self.assertTrue(any("must be unique" in e for e in validate_catalogue_file(path)))

    def test_rejects_unknown_license_status(self):
        with tempfile.TemporaryDirectory() as directory:
            data = self.valid_catalogue()
            data["sources"][0]["license_status"] = "open"
            path = self.write_catalogue(directory, data)
            self.assertTrue(any("license_status" in e for e in validate_catalogue_file(path)))
