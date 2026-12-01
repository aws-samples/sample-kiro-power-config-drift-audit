---
inclusion: manual
---

# Best practices: custom rules

Copy this file to `.kiro/steering/best-practices-custom-rules.md` in the repository you want to audit, then edit it.
The best practices audit reads it at the start of every run. Custom checks are added to the 20 fixed checks and use the same pass, fail, or not applicable result.

Each custom check needs:
- an ID of the form `ORG-001`
- one pillar: `Security`, `Cost`, `Reliability`, or `Performance` (the report filters on these four)
- a priority, `P0` to `P3`
- a "Fails when" condition that can be answered yes or no from the files in the repository

## Custom checks

| Check ID | Pillar | Priority | Check | Fails when |
|----------|--------|----------|-------|------------|
| ORG-001 | Cost | P2 | Dev Lambda memory capped | A function in the first environment sets memory above 1024 MB. |
| ORG-002 | Cost | P2 | Cost allocation tags present | An environment's main config has no `CostCenter` tag. |
| ORG-003 | Reliability | P1 | Prod log retention at least 90 days | Prod log retention is set below 90 days. This replaces the 30-day limit in REL-004 for this repository. |

## Overrides

- COST-003 does not apply to functions whose name ends in `-service-dev`.
