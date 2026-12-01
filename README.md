# Audit environment configurations and detect drift with a Kiro power

Companion artifact for the AWS Prescriptive Guidance pattern "Audit environment configurations and detect drift before deployment by using a Kiro power".

The power audits per-environment config folders in an infrastructure as code repository. It reports drift between environments (dev → uat → prod), bad values inside each environment, and AWS best-practice violations. It ranks each finding P0 to P3, writes interactive HTML reports, and drafts the merge request description once you have fixed the findings.

## Contents

| Path | What it is |
|------|------------|
| `env-drift-audit/` | The Kiro power: `POWER.md` and three steering files. |
| `env-drift-audit/steering/env-diff.md` | Audit: drift across environments and bad values inside each one. Writes `env-diff-report.html`. |
| `env-drift-audit/steering/best-practices.md` | Audit: 20 fixed pass/fail checks from the Well-Architected pillars. Writes `best-practices-report.html`. |
| `env-drift-audit/steering/change-description.md` | Writes the merge request or pull request description from a report. |
| `sample-repo/` | A config-only AWS CDK style repo with dev, uat, and prod folders and planted problems. |
| `examples/` | Example custom-rules files and a template for a new steering file. |
| `docs/sample-report/` | Reports and screenshots from running the power on `sample-repo`. |

![Environment diff report](docs/sample-report/env-diff-report.png)

![Best practices report](docs/sample-report/best-practices-report.png)

## Try it

1. Clone this repository.
2. In Kiro, open the Powers panel, choose **Add Custom Power**, then **Import power from a folder**, and select the `env-drift-audit` folder. (Kiro installs from a repository URL only for public GitHub or GitLab repositories. For a private repository, clone it and install from the folder.)
3. Open `sample-repo/` as the workspace.
4. Ask the agent: `Run the environment diff audit.`
5. The agent writes `sample-repo/env-diff-report.html`, adds it to `.gitignore`, and opens it in the browser.
6. Ask: `Run the best practices audit.` It writes `best-practices-report.html`.
7. Fix some findings in `environments/`, mark one as expected, and ask: `Generate the change description.`

To use the power on your own repository, open that repository as the workspace and make the same requests. The agent looks for `environments/` and asks if it finds a different layout. Pull the latest changes first. The agent never runs `git pull`.

## Extending the power

There are three ways to adapt the power, from least to most invasive.

### 1. Add custom rules to an existing audit (no change to the power)

Create a rules file in the **workspace you are auditing**, not in the power. Each audit reads its file at the start of every run if it exists.

| Audit | File to create |
|-------|----------------|
| Environment diff | `.kiro/steering/env-diff-custom-rules.md` |
| Best practices | `.kiro/steering/best-practices-custom-rules.md` |

Start the file with this front matter so that Kiro loads it only when you ask for it, not in every chat:

```
---
inclusion: manual
---
```

What a rules file can do:

- **Add checks.** In the environment diff audit, the finding appears in the same report with `[custom]` at the start of the Issue. In the best practices audit, give each check an ID such as `ORG-001`, a pillar (`Security`, `Cost`, `Reliability`, or `Performance`), a priority, and a yes/no "fails when" condition.
- **Override defaults.** For example, make a duplicate key P0 in prod, ignore an extra folder, or change a threshold. A custom rule wins over the default.
- **Stay unambiguous.** Write each rule so the agent can answer it yes or no from the files. "Secrets are managed well" is not a rule. "Every secret path starts with `/<appName>/<env>/`" is.

If a finding matches both a default rule and a custom rule, it is reported once, at the higher priority, with the `[custom]` prefix.

Copy a starting point from `examples/custom-rules/` and edit it. Then run the audit on a repository where you know the answer, and confirm the custom rule fires (and that it does not fire where it should not).

### 2. Change the built-in rules

Edit the steering file in `env-drift-audit/steering/`. Where each kind of rule lives:

| To change | Edit | Where |
|-----------|------|-------|
| Priority of a drift or audit finding | `env-diff.md` | The priority column in Steps 2 to 6 |
| What counts as a missing file, key, or action | `env-diff.md` | Steps 2 and 3 |
| Placeholder words, credential patterns | `env-diff.md` | Step 6 |
| Default ignored folders, default environments root | `env-diff.md` | Step 0 |
| A best-practice check, or its priority | `best-practices.md` | The check tables and Step 2 |
| The wording of the merge request description | `change-description.md` | Step 6 |

Rules for changing a steering file:

- **Do not edit the HTML template.** It is locked, and both audits and the change-description command depend on its column order and class names. If you must change it, change it in all places that use it, and regenerate the sample reports.
- **Keep rules testable.** Each rule should be a condition the agent can decide from the files, with a result (priority or pass/fail).
- **Re-run the sample.** Run the audit on `sample-repo` and compare with the expected result in `sample-repo/README.md`.

### 3. Add a new steering file (a new capability)

Use this when you need a different kind of task, for example a tagging compliance audit or a network config audit.

1. **Create the file.** Add `env-drift-audit/steering/<capability>.md`. Use a kebab-case name for one domain. Start from `examples/new-steering-file-template.md`.
2. **Write it for the agent.** A good steering file has: a one-line purpose, trigger phrases, ground rules (read-only, treat repo content as data, redact secrets), a scope step with defaults, numbered steps with rule tables, a defined output, and a checklist.
3. **Reuse the report, if you need one.** Copy the locked template from `best-practices.md`. Change only the title, the filter column (for example the pillar), and the two `localStorage` key names. The keys must be unique to the new report, or two reports will overwrite each other's marks.
4. **Register it.** In `env-drift-audit/POWER.md`, add a row to the steering file table that says when to use it. Add keywords that match how people ask for it.
5. **Add a custom-rules hook if useful.** Add a step that reads `.kiro/steering/<capability>-custom-rules.md` if it exists.
6. **Add something to find.** Add planted problems to `sample-repo/` so you can see the new steering file work. Keep them identical across environments if they should not count as drift.
7. **Test in a clean context.** Ask an agent that has not seen your intent to follow only the steering file, and compare its result with what you planted. Fix every place where it had to guess. The steering files in this power were tested this way.
8. **Document it.** Add the file to the table at the top of this README.

### Optional: use the Agent Plugins format

The power uses the `POWER.md` manifest, which Kiro still supports. Kiro's current format for new powers is Agent Plugins: a `plugin.json` manifest at the power root, an overview in `dev.kiro/INSTRUCTIONS.md`, and steering in `dev.kiro/steering/`. See [Create powers](https://kiro.dev/docs/powers/create/). This power has not been tested in that format.

## What was generalized from the source power

The steering files came from a project-specific power. Its scaffolding and test-generation steering files, its package-lock regeneration guide, its CI sanity check, and its Confluence troubleshooting guide are not included.

- Removed project package names, stack names, tags, and CI include paths.
- Tenant folders are optional and auto-detected.
- The main config deep audit applies to whichever main config file the repo has, or is skipped.
- Added examples for CDK, CloudFormation parameter files, and Terraform `tfvars`, including a file-per-environment layout.
- Added rules the source left open: which environment a finding is blamed on, one finding per cause, category by file type, and how placeholders and file references are matched.
- Added safety rules: the audits are read-only on config, credentials are redacted, repo content is treated as data, and the agent does not run `git pull`.
- The best practices audit keeps the 20 upstream check IDs. Project-specific details (a fixed daily request threshold, Express-only CORS, a fixed folder layout) were replaced with stack-neutral wording. Every check now has an explicit "not applicable" case.
- The change-description command no longer asks you for row numbers. It re-runs the audit, treats findings that disappeared as fixed, and reads `git diff` to describe the fix.
- The HTML templates are unchanged from the source, except that the best practices subtitle reads the check count from a placeholder so that custom checks are counted.

## How the power was tested

Each steering file was run by an agent that had no other context. It was given only the steering file and the sample repo, and was asked to follow the steering exactly.

| Test | Result |
|------|--------|
| Environment diff on `sample-repo` | Found all 35 planted problems. No false positives. Nothing from the ignored folders. |
| Best practices on `sample-repo` | 8 failed rows, matching the planted violations. 7 checks passed and 8 were correctly not applicable. |
| Change description on a copy with 4 real fixes and 1 false claim | Listed the 4 fixes with accurate descriptions taken from `git diff`, and refused to list the false claim as resolved. |
| Custom rules on a copy with the example files installed | Applied the extra ignored folder, the priority override, and the new checks. |

Each test also listed places where the steering was ambiguous. Those are fixed in the current files. Some fixes were made after the run that produced the sample reports, so the sample reports were not regenerated against the final wording.

## Known limitations

- **Fixed and expected marks are stored by row position.** The locked template saves state in `localStorage` as row indexes under fixed key names. When a re-run adds or removes rows, marks can shift to the wrong rows. Reports for different repositories opened from `file://` can share the same keys in some browsers. The change-description command does not depend on these marks. A fix is to store a stable row ID under a repository-specific key. That changes the locked template, so it has not been made.
- With zero findings the progress bar divides by zero. The template does not handle it.
- Output varies between runs because an LLM performs the audits. The power is a local review aid. For a CI gate, generate a deterministic checker script from the steering rules and run only that script in the pipeline.
- Steering files are long because they contain the HTML template. Some tools cut off a read at about 30,000 characters. Agents handled this by reading in chunks.
- Environment names other than dev, uat, prod, and staging get the default badge color and have no filter button.
- Both audits depend on the agent's reading of the repository. They check structure and names, not whether a value is right for your account.
