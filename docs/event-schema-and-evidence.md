# Disaster event schema and evidence model

The package validates structured event records and source references. It is a data-integrity tool, not an incident verification service or live emergency feed.

```mermaid
flowchart TD
  E[Event record] --> I[Identifier + schema version]
  E --> H[Hazard vocabulary + status]
  E --> T[Timezone-aware timestamps]
  E --> L[Location + stated precision]
  E --> S[One or more source records]
  S --> U[Publisher, title, URL, access time]
  E --> M[Impact metric and unit]
  M --> R[reported / estimated / unknown]
  R --> Q[Reference source + uncertainty]
  I --> V[Validation result]
  H --> V
  T --> V
  L --> V
  U --> V
  Q --> V
```

## Status distinctions

Event status (`reported`, `verified`, `disputed`, `retracted`, `illustrative`) describes the record's evidentiary state. Impact status (`reported`, `estimated`, `unknown`) describes a particular measured or reported quantity. These are separate axes. The validator checks allowed vocabulary and structural consistency; it cannot independently establish that a source is credible or that an event occurred.

Every event needs at least one source. Each source identifies publisher, title, URL, source type, and access timestamp. An impact points to one of the event's sources. Estimated impacts can include uncertainty bounds; unknown impacts require a null value. Preserve the difference between a missing measurement and a measured zero.

## Provenance and responsible use

Store source citations and access timestamps so another maintainer can inspect the evidence. Do not silently collapse conflicting reports or convert estimates into verified counts. Keep location precision explicit to avoid implying exact coordinates where the source only supports a district or municipality. Document corrections and retractions in version control and avoid publishing sensitive personal details.

Passing validation means the record satisfies implemented schema checks. It does not imply external fact-checking, completeness, emergency suitability, or fitness for operational decisions.
