# orders-platform (sample repo)

A small, config-only sample of an AWS CDK repository that keeps one config folder per environment. It exists to demonstrate the `env-drift-audit` Kiro power. All account IDs, ARNs, and keys are fake.

```
environments/
├── common/           # ignored by the audit
├── sandbox-alice/    # ignored by the audit (name starts with "sand")
├── dev/
├── uat/
└── prod/
    ├── app.yaml               # main config (CDK app: packages, secrets, roles, tags)
    ├── app.env                # Lambda environment variables
    ├── parameters.json        # CloudFormation parameter file
    ├── network.tfvars         # Terraform variables
    ├── api/openapi.yaml       # API Gateway spec
    ├── iam/*.json             # IAM policy and trust policy
    ├── tables/*.yaml          # DynamoDB table config (missing in prod)
    ├── scripts/*.sh
    └── docs/*.md
```

## Deliberate drift

The environments contain 35 planted problems. Run the audit to find them:

> Run the environment diff audit.

Expected result: 9 P0, 10 P1, 14 P2, and 2 P3 (35 total). Wording and row order can vary between runs. See `../docs/sample-report/env-diff-report.html` for the report from one run.

| Area | Planted problems |
|------|------------------|
| Structure | prod has no `tables/`; uat lacks `scripts/rotate-keys.sh`; prod lacks `docs/RUNBOOK.md`; `debug.env` exists only in dev |
| `app.env` | prod lacks `FEATURE_FLAG_NEW_CHECKOUT`; uat has duplicate `LOG_LEVEL` and `TABLE_NAME=CHANGEME`; dev has `NOTIFICATION_TOPIC_ARN=TODO`; prod points at the dev queue, uses a sandbox payment URL, and hardcodes a payment key |
| `parameters.json` | prod lacks `EnableXRay` and has a `TODO` alarm email; uat has `Environment: dev` |
| `network.tfvars` | prod has 3 private subnets, dev and uat have 2 (probably intended: mark it Expected) |
| IAM | prod lacks `dynamodb:Query` and `sqs:DeleteMessage` and reads `/uat/` secrets; uat trust policy lacks the `ExternalId` condition |
| OpenAPI | prod lacks `/health`; uat lacks `DELETE /orders/{orderId}` and the `limit` parameter, and its `/health` integration calls the dev account |
| Table config | uat has one global secondary index, dev has two |
| `app.yaml` | prod lacks `notifications-service`, the `payment-api-key` secret, `logRetentionDays`, the deployer role, `burstLimit`, and the `CostCenter` tag; prod uses a `/uat/` secret; uat references a missing policy file and an SSM path under `/dev/`; prod references the missing table config |
| Empty file | `prod/scripts/seed-data.sh` is zero bytes |

The ignored folders (`common/`, `sandbox-alice/`) contain a `TODO` on purpose. It must not appear in the report.

## Running the audit

1. Install the power from `../env-drift-audit` (see the top-level README).
2. Open this folder (`sample-repo`) as the workspace in Kiro.
3. Ask: `Run the environment diff audit.`

The audit writes `env-diff-report.html` here and adds it to `.gitignore`.
