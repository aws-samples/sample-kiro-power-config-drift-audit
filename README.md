# Audit environment configurations and detect drift with a Kiro power

Companion artifact for the AWS Prescriptive Guidance pattern "Audit environment configurations and detect drift before deployment by using a Kiro power".

The power audits per-environment config folders in an infrastructure as code repository. It reports drift between environments (dev → uat → prod) and bad values inside each environment, ranks each finding P0 to P3, and writes an interactive HTML report.

## Contents

| Path | What it is |
|------|------------|
| `env-drift-audit/` | The Kiro power. `POWER.md` and `steering/env-diff.md` only. |
| `sample-repo/` | A config-only AWS CDK style repo with dev, uat, and prod folders and 35 planted problems. |
| `docs/sample-report/` | The report produced by running the power on `sample-repo`: `env-diff-report.html` and a screenshot. |

![Sample report](docs/sample-report/env-diff-report.png)

## Try it

1. In Kiro, open the Powers panel and add a power from a local directory. Select `env-drift-audit/`.
2. Open `sample-repo/` as the workspace.
3. Ask the agent: `Run the environment diff audit.`
4. The agent writes `sample-repo/env-diff-report.html`, adds it to `.gitignore`, and opens it in the browser.
5. Mark rows as fixed or expected. Edit a file under `environments/`, ask for the audit again, and the report updates in place.

To use the power on your own repo, open that repo as the workspace and give the same request. The agent looks for `environments/` and asks if it finds a different layout.

## What was generalized from the source power

The steering file came from the `env-diff.md` file of a project-specific power. The other steering files in that power (repo and service scaffolding, endpoint and test generation) are not included.

- Removed project package names, stack names, tags, and CI include paths.
- Tenant folders are optional and auto-detected.
- The main config deep audit (previously `app.yaml` only) applies to whichever main config file the repo has, or is skipped.
- Added examples for CDK, CloudFormation parameter files, and Terraform `tfvars`, including a file-per-environment layout.
- Added rules the source left open: which environment a finding is blamed on, one finding per cause, category by file type, and how placeholders and file references are matched.
- Added safety rules: the audit is read-only on config, credentials are redacted, and repo content is treated as data.
- The HTML template is unchanged from the source.

## How the power was tested

An agent with no other context was given only `steering/env-diff.md` and `sample-repo/` and asked to run the audit. It found all 35 planted problems, with no false positives and nothing from the ignored folders. It also reported places where the steering was ambiguous or left a choice open. Those are fixed in the current steering file. The report in `docs/sample-report/` comes from that run, so the steering fixes after it were not re-run end to end.

## Known limitations

- **Fixed and expected marks are stored by row position.** The locked template saves state in `localStorage` as row indexes under fixed key names. When a re-run adds or removes rows, marks can shift to the wrong rows. Reports for different repos opened from `file://` can also share the same keys in some browsers. A fix is to store a stable row ID (a hash of env, category, file, and issue) under a repo-specific key. That changes the locked template, so it has not been made.
- With zero findings the progress bar divides by zero. The template does not handle it.
- Output varies between runs because an LLM performs the audit. This power is a local review aid. For a CI gate, generate a deterministic checker script from the steering rules and run only that script in the pipeline.
- Environment names other than dev, uat, prod, and staging get the default badge color and have no filter button.
