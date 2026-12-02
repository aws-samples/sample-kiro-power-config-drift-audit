#!/usr/bin/env python3
"""Summarize env-drift-audit HTML reports as Markdown for a merge request.

Usage:
    summarize_report.py REPORT.html [REPORT2.html ...] [--max-rows N]

The summary comes from the report's table rows, not from anything the agent said.
Text taken from the report can come from repository files, so it is escaped before
it is written: Markdown and HTML characters are neutralized and @ mentions are broken.

Exit codes: 0 on success, 2 if a report is missing or has no findings table.
Standard library only.
"""
import argparse
import html
import re
import sys

MARKER = "<!-- env-drift-audit -->"
ROW_RE = re.compile(r"<tr data-priority=.*?</tr>", re.S)
CELL_RE = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
TAG_RE = re.compile(r"<[^>]+>")
H1_RE = re.compile(r"<h1>(.*?)</h1>", re.S)
PRIORITY_RE = re.compile(r'data-priority="(P[0-3])"')
PRIORITIES = ["P0", "P1", "P2", "P3"]
LABELS = {"P0": "Critical", "P1": "High", "P2": "Medium", "P3": "Low"}


def clean(text, limit=220):
    """Make text from a report safe to put in a Markdown table cell."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > limit:
        text = text[: limit - 1] + "\u2026"
    text = text.replace("\\", "\\\\").replace("&", "&amp;")
    for ch in "|`*_[]<>!#~":
        text = text.replace(ch, "\\" + ch)
    return text.replace("@", "@\u200b")


def parse(path):
    with open(path, encoding="utf-8") as fh:
        doc = fh.read()
    if "<tbody>" not in doc:
        raise ValueError("no findings table in " + path)
    title = H1_RE.search(doc)
    title = html.unescape(TAG_RE.sub("", title.group(1))).strip() if title else path
    rows = []
    for raw in ROW_RE.findall(doc):
        cells = [html.unescape(TAG_RE.sub("", c)).strip() for c in CELL_RE.findall(raw)]
        if len(cells) < 9:
            continue
        rows.append(
            {
                "priority": PRIORITY_RE.search(raw).group(1),
                "scope": cells[3],  # environment, or pillar in the best practices report
                "kind": cells[4],  # category, or check ID
                "file": cells[5],
                "issue": cells[6],
            }
        )
    return title, rows


def summarize(path, max_rows):
    title, rows = parse(path)
    out = ["### " + clean(title, 80), ""]
    out += ["| Priority | Findings |", "|----------|----------|"]
    for p in PRIORITIES:
        out.append("| %s %s | %d |" % (p, LABELS[p], sum(1 for r in rows if r["priority"] == p)))
    out.append("| **Total** | **%d** |" % len(rows))
    top = [r for r in rows if r["priority"] in ("P0", "P1")]
    if top:
        shown = top[:max_rows]
        out += ["", "**P0 and P1 findings**", ""]
        out += ["| Priority | Scope | Check | File | Issue |", "|---|---|---|---|---|"]
        for r in shown:
            out.append(
                "| %s | %s | %s | %s | %s |"
                % (r["priority"], clean(r["scope"], 40), clean(r["kind"], 40), clean(r["file"], 90), clean(r["issue"]))
            )
        if len(top) > len(shown):
            out += ["", "%d more P0 and P1 findings are in the report." % (len(top) - len(shown))]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("reports", nargs="+")
    ap.add_argument("--max-rows", type=int, default=15)
    args = ap.parse_args()
    lines = [MARKER, "## Environment audit (advisory, does not block the merge)", ""]
    failed = False
    for path in args.reports:
        try:
            lines += summarize(path, args.max_rows) + [""]
        except (OSError, ValueError) as err:
            failed = True
            lines += ["### %s" % clean(path, 80), "", "Report not available: %s" % clean(str(err), 120), ""]
    lines.append("The audits are run by an LLM. Wording and row order can vary between runs. Open the report artifact for the full list.")
    print("\n".join(lines))
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
