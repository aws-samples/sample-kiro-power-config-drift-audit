---
inclusion: manual
---

# Environment diff: custom rules

Copy this file to `.kiro/steering/env-diff-custom-rules.md` in the repository you want to audit, then edit it.
The environment diff audit reads it at the start of every run. Rules here win over the defaults in `env-diff.md`.

## Extra ignored folders

- Ignore any folder named `scratch` under the environments folder.

## Overrides

- A duplicate key in the last environment is P0, not P1.
- A missing `docs/RUNBOOK.md` is P2, not P3.

## Additional checks

Report each failure with the category shown and start the Issue text with `[custom]`.

1. **Required tags** (category: Main Config, priority P2). Every environment's main config must have the tags `Project`, `Owner`, `CostCenter`, and `Environment`. Report each missing tag, per environment.
2. **Secret path convention** (category: Secrets, priority P2). Every secret and SSM parameter path must start with `/<appName>/<env>/`, where `<appName>` is the `appName` in the main config and `<env>` is the environment's own name.
3. **Environment tag matches folder** (category: Main Config, priority P1). The `Environment` tag and the `environment` field in the main config must equal the name of the folder they sit in.
