# Contributing

Thank you for helping improve Nepal Disaster Data.

## Principles

- Do not submit fabricated disaster events or impact figures.
- Every real-world record must preserve its original source and source identifier where available.
- Do not claim a dataset is open or redistributable unless its license and terms have been checked.
- Do not commit personal information, credentials or private contact details.
- Keep estimated, reported, disputed and verified information distinct.
- Explain schema changes and add tests for new validation rules.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Pull requests

Describe the change, its evidence and any limitations. Include tests for bug fixes and new behavior.
