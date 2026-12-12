# Prototype Manifest Contract

Versioned contract for prototype mode output.
Loaded on demand by modes that reference this document.

## Purpose

The prototype manifest is the structured output of a prototype mode run.
It captures what was explored, what was decided, and what downstream modes need to consume.
It is the bridge between Paper exploration and code extraction.

## Contract Version

Current version: 1.0

Breaking changes increment the major version.
Additive changes increment the minor version.
Consumers must check the version field and reject unknown major versions.

## Manifest Shape

```json
{
  "version": "1.0",
  "feature": "string - feature identifier matching brief/design/{feature}-*.json",
  "run_id": "string - unique prototype session identifier",
  "timestamp": "ISO 8601",
  "source": {
    "brief_hash": "SHA-256 of brief/core.md at session start",
    "paper_file": "Paper file identifier",
    "paper_page": "Paper page identifier"
  },
  "parameters": {
    "breadth": "integer - number of initial variants generated",
    "device": "string - device preset used (desktop, tablet, mobile, all)",
    "passes": "integer - 1 for direct full matrix, 2 for broad-then-deep"
  },
  "directions": [
    {
      "id": "stable direction identifier (e.g. dir-A)",
      "name": "human-readable direction name",
      "thesis": "one-line interaction thesis",
      "artboard_ids": ["Paper node IDs for this direction's artboards"],
      "pass": "integer - which pass generated this direction (1 or 2)",
      "status": "active | finalist | eliminated",
      "elimination_reason": "string - why eliminated, if applicable",
      "scenarios": [
        {
          "id": "scenario identifier (e.g. default, empty, error, dense)",
          "artboard_id": "Paper node ID for this scenario's artboard",
          "device": "device preset used for this artboard"
        }
      ],
      "quality_gate_results": {
        "checks_passed": "integer",
        "checks_warned": "integer",
        "checks_blocked": "integer",
        "details": [
          {
            "check_id": "from quality gate JSON",
            "result": "pass | warn | block",
            "note": "optional detail"
          }
        ]
      }
    }
  ],
  "recommendation": {
    "direction_id": "which direction to extract",
    "rationale": "concrete reason tied to user workflow, not aesthetic preference"
  },
  "token_inventory": {
    "created": ["list of new tokens added during this run"],
    "referenced": ["list of existing tokens used"]
  }
}
```

## Producer Ownership

The prototype mode is the sole producer of this manifest.
No other mode writes to it.
Extract mode is the primary consumer.

## Staleness Detection

Downstream consumers compare `source.brief_hash` against the current brief/core.md hash.
If the brief changed after the prototype ran, the manifest is stale.
Stale manifests trigger a warning but do not block extraction.

## Stable IDs

Direction IDs are stable within a prototype session.
They are prefixed with the feature name: `{feature}-dir-A`, `{feature}-dir-B`, etc.
Scenario IDs match the feature-specific scenario contract (from brief/design/{feature}-states.json) rather than a fixed column set.

## Relationship to Showcase

The showcase panel is a project-specific consumer of this manifest.
The manifest itself is project-agnostic.
The showcase adapter reads the manifest and materializes direction files using the project's glob convention.
This separation keeps the prototype mode portable across projects.
