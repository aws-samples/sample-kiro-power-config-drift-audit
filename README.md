# Audit environment configurations and detect drift with a Kiro power

Companion artifact for the AWS Prescriptive Guidance pattern "Audit environment configurations and detect drift before deployment by using a Kiro power".

> **Important:** This is sample code for demonstration and education. It is not intended for production use
> without your own security review and testing. The audits are performed by an AI agent and are advisory;
> verify every finding before you act on it.

The power audits per-environment config folders in an infrastructure as code repository. It reports drift between environments (dev → uat → prod), bad values inside each environment, and AWS best-practice violations. It ranks each finding P0 to P3, writes interactive HTML reports, and drafts the merge request description once you have fixed the findings.

## Contents

| Path | What it is |
|------|------------|
| `env-drift-audit/` | The Kiro power: `POWER.md` and three steering files. |
| `env-drift-audit/steering/env-diff.md` | Audit: drift across environments and bad values inside each one. Writes `env-diff-report.html`. |
| `env-drift-audit/steering/best-practices.md` | Audit: 20 fixed pass/fail checks from the AWS Well-Architected Framework pillars. Writes `best-practices-report.html`. |
| `env-drift-audit/steering/change-description.md` | Writes the merge request or pull request description from a report. |
| `sample-repo/` | A config-only AWS CDK style repo with dev, uat, and prod folders and planted problems. |
| `examples/` | Files to copy into the repository you audit: the `/pre-mr-check` steering file, a hook, a GitLab CI job, custom-rules files, and a template for a new steering file. |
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

## Automating checks before a merge request

There are four ways to run the audits without asking for them one by one. They differ in how reliable they are, so pick by what you need.

| Option | Runs | Use it for | Tested |
|--------|------|------------|--------|
| `/pre-mr-check` | When you type it | One command that runs both audits, your team's own checks, and gives a verdict | Yes, on a throwaway repository |
| Hook that reminds you | After the agent saves a file under `environments/` | A nudge to run the check at the end of a task | Firing and matching tested. Developer saves not tested. |
| Non-blocking CI job | On merge requests that change config | A report and summary for reviewers, with no effect on the merge | Script, YAML, and escaping tested. The job itself was not run. |
| Deterministic CI gate | On every merge request | A check that must give the same answer every time | Not built. Use a rule-based tool. |

### `/pre-mr-check`

Copy `examples/pre-mr-check.md` to `.kiro/steering/pre-mr-check.md` in the repository you audit. Its `inclusion: manual` front matter keeps it out of normal chats and makes it available as a `/pre-mr-check` slash command. Install the `env-drift-audit` power first.

What it does, in order:
1. Reports the branch, whether there are uncommitted changes, and which config files changed. It warns if you are on the default branch.
2. Runs the environment diff audit.
3. Runs the best practices audit.
4. Runs the team checks you list in the table inside the file. The table is empty by default. The file has examples for lint, tests, `npm audit`, and JSON validation. The agent runs only the commands in the table, from the workspace root.
5. Gives a verdict. **Not ready** means a P0 finding or a failed team check. **Review needed** means no P0 but a P1 finding. **No blocking findings** means neither. The verdict is advice, not proof that the change is correct.
6. Offers the change description.

It does not commit, push, pull, or change any file except the two reports and `.gitignore`. It does not open the reports in the browser.

Add your own chores as rows in the team checks table, for example your linter and unit tests. To keep a check out of the verdict, remove its row.

### A hook that reminds you

`examples/hooks/remind-audit-on-config-change.json` is a `PostFileSave` hook with an agent action. When the agent saves a file under an `environments/` folder, it asks the agent to list the files it changed at the end of the task and offer `/pre-mr-check`. It does not run the audits by itself, because an audit on every save is slow and costly.

Copy it to `.kiro/hooks/` in the repository you audit. What was tested in the Kiro IDE:
- An agent-type `PostFileSave` hook fires when the agent saves a file with its file tool. The hook receives the file path, and the injected prompt reaches the agent.
- It does **not** fire when a file is changed by a shell command.
- A hook file copied into `.kiro/hooks/` by hand did not load in a running session. Start a new session after adding one.
- Not tested: whether a save by you in the editor fires it. The docs say the trigger fires when the agent saves or modifies files. Do not rely on this hook to catch hand edits. Use `/pre-mr-check` or CI for that.

Hook files can run shell commands without a prompt. Review `.kiro/hooks/` in any repository you did not write before you open it in Kiro.

### A non-blocking CI job for merge requests

`examples/ci/` has a GitLab CI job that runs both audits on a merge request and shows the result to reviewers without ever blocking the merge.

| File | Purpose |
|------|---------|
| `gitlab-ci.yml` | The job definition |
| `audit-prompt.md` | The instruction sent to Kiro CLI in headless mode |
| `summarize_report.py` | Builds a Markdown summary from the report tables. Standard library only. |

How it stays non-blocking and safe:
- **`allow_failure: true`.** Findings never change the job status. If the run itself fails, or a report is missing, the job shows a warning and the merge is still allowed.
- **Same-project merge requests only.** The job rules skip merge requests from forks. They never receive the API key or run an agent over untrusted files.
- **Only when config changes.** The job runs when files under `environments/` change.
- **Read, search, and write tools only.** The job trusts `read,grep,glob,write` and no shell tool, so the agent cannot run commands in the runner. The checkout is disposable. This needs a Kiro CLI version that accepts those names (3.3.0 or later, per the docs).
- **The summary does not come from the agent's words.** `summarize_report.py` reads the report's table rows. It escapes all text, so a hostile line in a repository file cannot add links, images, HTML, headings, or `@` mentions to the summary.
- **A pinned rule set.** Put the power in `.kiro-power/env-drift-audit` as a copy or a submodule pinned to a tag. The rules then do not change under you.
- **The API key is a masked CI/CD variable** named `KIRO_API_KEY`. Do not mark it protected unless your merge request source branches are protected, or the job will not receive it.

The summary is written to `audit-summary.md` and printed in the job log. The two reports and the summary are job artifacts, linked from the merge request. The file has a commented-out `curl` step that posts the summary as an MR comment. It needs a project access token and posts a new comment on every run.

**Status.** The summary script was tested on the real reports, on a hostile report, and on a missing report. The YAML parses. The job was **not run** in GitLab, because the Kiro CLI is not available where this was written. Run it once on a test branch against `sample-repo`. The environment diff audit should find 35 problems and the best practices audit 8 rows. The check will show whether the agent can do the comparisons without a shell as well as it did locally. If it cannot, you can trust a shell tool (`run_command`) for the job. That gives the agent a shell on the runner, so only do it in a project that does not expose secrets to merge request pipelines.

**It is not a gate.** An LLM run can differ from one run to the next. If a check must block a merge, implement it in a rule-based tool such as AWS CloudFormation Guard or Conftest, and keep this job for the developer's review.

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
| Consistency: environment diff audit, 10 independent runs on clean copies | All 10 runs found all 35 planted problems at the intended priority, with no unplanted findings. The report wording differed in every run. |
| `/pre-mr-check` on a throwaway repository with an uncommitted edit and two team checks | Flagged the default branch and the edit, ran both audits and both checks, and gave a Not ready verdict. |
| Hook that reminds you, in the IDE | Fires on agent saves under `environments/`. Does not fire on shell edits. |
| CI summary script | Correct on the real reports, safe on a hostile report, exit code 2 on a missing report. |

The consistency test used a keyword scorer (`docs/evaluation/score.py`) against a reference list of the planted problems. The steering was refined against this sample, so the result shows that the instructions are clear, not that the audit is accurate on your repository. The CI job itself was not run.

Each test also listed places where the steering was ambiguous. Those are fixed in the current files. Some fixes were made after the run that produced the sample reports, so the sample reports were not regenerated against the final wording.

## Known limitations

- **Fixed and expected marks are stored by row position.** The locked template saves state in `localStorage` as row indexes under fixed key names. When a re-run adds or removes rows, marks can shift to the wrong rows. Reports for different repositories opened from `file://` can share the same keys in some browsers. The change-description command does not depend on these marks. A fix is to store a stable row ID under a repository-specific key. That changes the locked template, so it has not been made.
- With zero findings the progress bar divides by zero. The template does not handle it.
- Output varies between runs because an LLM performs the audits. The power is a local review aid. For a CI gate, generate a deterministic checker script from the steering rules and run only that script in the pipeline.
- Steering files are long because they contain the HTML template. Some tools cut off a read at about 30,000 characters. Agents handled this by reading in chunks.
- Environment names other than dev, uat, prod, and staging get the default badge color and have no filter button.
- Both audits depend on the agent's reading of the repository. They check structure and names, not whether a value is right for your account.

## Security

See [CONTRIBUTING](CONTRIBUTING.md#security-issue-notifications) and [SECURITY.md](SECURITY.md).

## License

This library is licensed under the MIT-0 License. See the LICENSE file.
