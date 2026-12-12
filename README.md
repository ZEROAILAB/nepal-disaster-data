<div align="center">

  <img src="https://raw.githubusercontent.com/ZEROAILAB/ZEROAILAB/main/zero-ai-lab.svg" alt="ZERO AI Lab" width="320"/>

  <h1>Nepal Disaster Data</h1>
  <p><strong>Open-source validation and provenance tools for structured disaster-event data in Nepal.</strong></p>
  <p>
    <a href="https://github.com/ZEROAILAB"><img src="https://img.shields.io/badge/ZERO%20AI%20LAB-RESEARCH-0E7490?style=for-the-badge" alt="ZERO AI Lab"/></a>
    <img src="https://img.shields.io/badge/category-Disaster%20Data-334155?style=for-the-badge" alt="Disaster Data"/>
    <img src="https://img.shields.io/badge/status-early%20development-64748B?style=for-the-badge" alt="early development"/>
  </p>
  <p><a href="https://github.com/ZEROAILAB">Organization</a> · <a href="https://github.com/ZEROAILAB/nepal-disaster-data">Repository</a></p>

</div>

---

<div align="center">

  <img src="https://raw.githubusercontent.com/ZEROAILAB/ZEROAILAB/main/zero-ai-lab.svg" alt="ZERO AI Lab" width="320"/>

  <h1>Nepal Disaster Data</h1>
  <p><strong>Open-source validation and provenance tools for structured disaster-event data in Nepal.</strong></p>
  <p>
    <a href="https://github.com/ZEROAILAB"><img src="https://img.shields.io/badge/ZERO%20AI%20LAB-RESEARCH-0E7490?style=for-the-badge" alt="ZERO AI Lab"/></a>
    <img src="https://img.shields.io/badge/category-Disaster%20Data-334155?style=for-the-badge" alt="Disaster Data"/>
    <img src="https://img.shields.io/badge/status-early%20development-64748B?style=for-the-badge" alt="early development"/>
  </p>
  <p><a href="https://github.com/ZEROAILAB">Organization</a> · <a href="https://github.com/ZEROAILAB/nepal-disaster-data">Repository</a></p>

</div>

---

Open-source validation and provenance tools for structured disaster-event data in Nepal.

**ZEROAILAB is an independent open-source project. It is not an official government system, emergency service, warning service or source of authoritative incident records.**

## Project goals

- Make disaster-event records easier to validate and exchange.
- Preserve source attribution and evidence references.
- Keep reported, verified, disputed, retracted and illustrative records distinct.
- Record location precision rather than pretending every coordinate is exact.
- Keep estimated impacts and uncertainty explicit.
- Make data quality checks accessible to Nepali developers and researchers.

This repository provides validation tooling and a source-discovery catalogue. It does not yet provide a complete national incident dataset, a forecast model or an early-warning system.

## Install

Python 3.9 or later:

```bash
python -m pip install -e .
```

## Validate a dataset

```bash
ndd validate examples/sample_event.json
ndd validate examples/sample_event.json --json
ndd catalogue catalog/sources.json
ndd catalogue catalog/sources.json --json
```

JSON files may contain one event, a list of events, or an object with an `events` list. JSONL files contain one event object per non-empty line.

## Event record structure

Each event includes:

- `schema_version` and unique `event_id`
- `hazard_type` and `event_status`
- `occurred_at` and `recorded_at` as timezone-aware ISO 8601 timestamps
- `location`, including location precision and optional latitude/longitude
- `sources`, with publisher, title, URL, access time and source type
- optional `impacts`, each linked to a source ID and carrying a reported, estimated or unknown status

Impact values are not evidence by themselves. Each impact entry must reference a source included in the event record. Estimates may include uncertainty bounds.

## Source catalogue

See [`catalog/sources.json`](catalog/sources.json).

The initial catalogue identifies official discovery routes, including BIPAD and DHM. A listed source is not automatically an open dataset. License status is deliberately marked `not_verified` until the terms for the specific resource have been checked.

Before collecting or republishing data, verify:
- the provider's current access and API terms
- licensing and attribution requirements
- whether redistribution is permitted
- whether personal or sensitive information must be excluded

## Data integrity principles

1. Never invent incident records, impacts or coordinates.
2. Preserve the original provider and source reference.
3. Do not convert a reported incident into a verified incident without evidence.
4. Do not treat missing values as zero.
5. Keep estimates distinguishable from measured or reported values.
6. Preserve uncertainty and location precision.
7. Keep corrections and retractions traceable in downstream datasets.

## Limitations

See [event schema and evidence model](docs/event-schema-and-evidence.md) for field semantics, source traceability, and the distinction between schema validation and event verification.

The validator checks structure and selected consistency rules. It does not independently verify whether an event occurred, whether a source is truthful, whether coordinates are geographically correct, or whether an impact estimate is accurate.

This software must not be used as the sole basis for emergency response or public safety decisions.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT for the software in this repository. This license does not grant rights to external datasets, provider websites or linked materials.
