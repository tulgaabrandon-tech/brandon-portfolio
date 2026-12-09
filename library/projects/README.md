# Projects

One folder per project: `<year>-<client-slug>-<project-slug>`, lowercase, hyphens.
Folders starting with `_` are examples and never appear in client-facing editions.

```
<id>/
  project.yaml   structured record (see _example/project.yaml for every field)
  source/        originals exactly as received; never edited
  assets/        selected portfolio images at original resolution
  notes.md       ingestion notes, open questions, approval log
```

Status flow: `draft` (ingested, unchecked) -> `review` (text written, waiting for
approval) -> `approved` (appears in editions) -> `archived` (kept, not shown).
