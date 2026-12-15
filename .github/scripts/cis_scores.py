#!/usr/bin/env python3
"""Add the OpenSCAP scores of one CI run to scores.json and rebuild the table in README.md.

Usage: cis_scores.py <dir with cis-scan-summary.json files> <history dir> <run id> <commit> <repo url>
       cis_scores.py --test
"""
import json
import sys
import tempfile
from pathlib import Path


def update(history, summaries, run, commit):
    """Return the history with this run added. Running a job again updates the same entry."""
    entry = next((e for e in history if e["run"] == run), None)
    if entry is None:
        entry = {"run": run, "commit": commit, "systems": {}}
        history = history + [entry]
    for s in summaries:
        entry["systems"][s["host"].removeprefix("rhel-cis-")] = {
            "os": s["os"],
            "score": s["score"],
            "pass_rate": s["pass_rate"],
            "scanned_at": s["scanned_at"],
            "failed_rules": [{k: r[k] for k in ("severity", "title")} for r in s["failed_rules"]],
        }
    return history


def render(history, url):
    names = sorted({n for e in history for n in e["systems"]}, key=lambda n: int(n.removeprefix("almalinux")))
    rows, previous = [], {}
    for e in history:
        cells = []
        for n in names:
            s = e["systems"].get(n)
            if s is None:
                cells.append("not scanned")
                continue
            change = round(s["score"] - previous.get(n, s["score"]), 2)
            cells.append(f"{s['score']:.2f}" + (f" ({change:+.2f})" if change else ""))
            previous[n] = s["score"]
        date = min(s["scanned_at"] for s in e["systems"].values())[:10]
        links = f"[{e['commit'][:7]}]({url}/commit/{e['commit']}) | [report]({url}/actions/runs/{e['run']})"
        rows.append(f"| {date} | {' | '.join(cells)} | {links} |")
    out = [
        "# CIS score history",
        "",
        "OpenSCAP score (0-100) of the CIS Level 2 Server profile after each CI run on `main`.",
        "Generated from [scores.json](scores.json); do not edit. The full HTML reports are",
        "artifacts of each run, until GitHub deletes them.",
        "",
        "| Date | " + " | ".join(names) + " | Commit | Run |",
        "|---" * (len(names) + 3) + "|",
        *reversed(rows),
        "",
        "## Rules that fail in the latest run",
    ]
    for n, s in sorted(history[-1]["systems"].items(), key=lambda i: names.index(i[0])):
        out += ["", f"### {s['os']}", "", *(f"- {r['severity']}: {r['title']}" for r in s["failed_rules"])]
    return "\n".join(out) + "\n"


def main(scan_dir, history_dir, run, commit, url):
    summaries = [json.loads(p.read_text()) for p in sorted(Path(scan_dir).rglob("cis-scan-summary.json"))]
    if not summaries:
        print("No scan results in this run, nothing to record.")
        return
    data = Path(history_dir, "scores.json")
    history = json.loads(data.read_text()) if data.exists() else []
    history = update(history, summaries, run, commit)
    data.write_text(json.dumps(history, indent=2) + "\n")
    Path(history_dir, "README.md").write_text(render(history, url))


def test():
    def scan(host, score):
        return {"host": f"rhel-cis-{host}", "os": host, "score": score, "pass_rate": 90.0,
                "scanned_at": "2026-01-02T03:04:05Z",
                "failed_rules": [{"id": "x", "severity": "low", "title": "Some rule"}]}

    with tempfile.TemporaryDirectory() as tmp:
        scans = Path(tmp, "scans")
        scans.mkdir()
        main(scans, tmp, "1", "a" * 40, "URL")
        assert not Path(tmp, "scores.json").exists()  # no scans, no entry
        for run, host, score in [("1", "almalinux10", 95.0), ("1", "almalinux9", 96.0),
                                 ("2", "almalinux10", 94.5), ("2", "almalinux10", 96.5)]:
            (scans / "cis-scan-summary.json").write_text(json.dumps(scan(host, score)))
            main(scans, tmp, run, "a" * 40, "URL")
        history = json.loads(Path(tmp, "scores.json").read_text())
        table = Path(tmp, "README.md").read_text()
    assert [e["run"] for e in history] == ["1", "2"]  # a repeated run replaces its scores
    assert "| Date | almalinux9 | almalinux10 |" in table
    assert "| 2026-01-02 | not scanned | 96.50 (+1.50) |" in table
    assert "| 2026-01-02 | 96.00 | 95.00 |" in table
    assert table.index("96.50") < table.index("95.00")  # newest first
    print("ok")


if __name__ == "__main__":
    test() if sys.argv[1:] == ["--test"] else main(*sys.argv[1:])
