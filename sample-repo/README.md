# orders-platform (sample repo)

> **Warning: intentionally misconfigured.** Every environment folder contains deliberate security and
> configuration problems (for example an AWS Identity and Access Management (IAM) statement with `Resource: "*"`, a trust policy without an
> `ExternalId` condition, and a credential-shaped value in `prod/app.env`) so that the power has something
> to find. Do not deploy these files and do not copy them as a template.

A small, config-only sample of an AWS CDK repository that keeps one config folder per environment. It exists to demonstrate the `env-drift-audit` Kiro power. All account IDs, ARNs, and keys are fake.

```
environments/
├── common/           # ignored by the audit
├── sandbox-alice/    # ignored by the audit (name starts with "sand")
├── dev/
├── uat/
└── prod/
    ├── app.yaml               # main config (CDK app: packages, secrets, roles, tags)
    ├── app.env                # AWS Lambda environment variables
    ├── parameters.json        # AWS CloudFormation parameter file
    ├── network.tfvars         # Terraform variables
    ├── api/openapi.yaml       # Amazon API Gateway spec
    ├── iam/*.json             # IAM policy and trust policy
    ├── tables/*.yaml          # Amazon DynamoDB table config (missing in prod)
    ├── scripts/*.sh
    └── docs/*.md
```

## Audits to run

| Request | Expected result |
|---------|-----------------|
| `Run the environment diff audit.` | 35 findings: 10 P0, 10 P1, 13 P2, 2 P3 |
| `Run the best practices audit.` | 8 failed rows from 5 failed checks. 7 checks pass and 8 do not apply. Run the environment diff audit first, so that REL-005 can use its report. |
| `Generate the change description.` | Fix some findings first. The description lists the findings that disappeared from the audit. |

Wording and row order can vary between runs. The reports from one run are in `../docs/sample-report/`.

## Deliberate drift (environment diff)

The environments contain 35 planted problems.

| Area | Planted problems |
|------|------------------|
| Structure | prod has no `tables/`; uat lacks `scripts/rotate-keys.sh`; prod lacks `docs/RUNBOOK.md`; `debug.env` exists only in dev |
| `app.env` | prod lacks `FEATURE_FLAG_NEW_CHECKOUT`; uat has duplicate `LOG_LEVEL` and `TABLE_NAME=CHANGEME`; dev has `NOTIFICATION_TOPIC_ARN=TODO`; prod points at the dev queue, uses a sandbox payment URL, and hardcodes a payment key |
| `parameters.json` | prod lacks `EnableXRay` and has a `TODO` alarm email; uat has `Environment: dev` |
| `network.tfvars` | prod has 3 private subnets, dev and uat have 2 (probably intended: mark it Expected) |
| IAM | prod lacks `dynamodb:Query` and `sqs:DeleteMessage` and reads `/uat/` secrets; uat trust policy lacks the `ExternalId` condition |
| OpenAPI | prod lacks `/health`; uat lacks `DELETE /orders/{orderId}` and the `limit` parameter, and its `/health` integration calls the dev account |
| Table config | uat has one global secondary index, dev has two |
| `app.yaml` | prod lacks `notifications-service`, the `payment-api-key` secret, `logRetentionDays`, the deployer role, `burstLimit`, and the `CostCenter` tag; prod uses a `/uat/` secret; uat references a missing policy file and an AWS Systems Manager Parameter Store path under `/dev/`; prod references the missing table config |
| Empty file | `prod/scripts/seed-data.sh` is zero bytes |

The ignored folders (`common/`, `sandbox-alice/`) contain a `TODO` on purpose. It must not appear in the report.

## Deliberate best-practice violations

These are identical in all three environments, so they are not drift.

| Check | What is planted |
|-------|-----------------|
| SEC-001 | `iam/lambda-policy.json` has a `WriteLogs` statement with `Resource: "*"` in every environment (3 rows) |
| SEC-004 | The hardcoded payment key in `prod/app.env` (shared with the environment diff audit) |
| COST-003 | No reserved or provisioned concurrency in prod |
| COST-004 | No gradual deployment strategy in prod |
| PERF-002 | Prod API throttling has `rateLimit` but no `burstLimit` |
| REL-005 | The environment diff report has P0 rows |

## Running an audit

1. Install the power from `../env-drift-audit` (see the top-level README).
2. Open this folder (`sample-repo`) as the workspace in Kiro.
3. Ask for one of the audits above.

Each audit writes its report here and adds it to `.gitignore`.
