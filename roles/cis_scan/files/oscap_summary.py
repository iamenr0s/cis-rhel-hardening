#!/usr/bin/python3
# Summarise an OpenSCAP XCCDF results file as JSON.
# Usage: oscap_summary.py <results.xml> [max_failed_items]
# Works with Python 3.6+ (EL8 platform-python) and needs no extra modules.
import json
import sys
import xml.etree.ElementTree as ET

SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2, "unknown": 3, "info": 4}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def main():
    path = sys.argv[1]
    max_items = int(sys.argv[2]) if len(sys.argv) > 2 else 50

    titles = {}
    results = []
    scores = []

    for _event, elem in ET.iterparse(path, events=("end",)):
        name = local(elem.tag)
        if name == "Rule":
            for child in elem:
                if local(child.tag) == "title":
                    titles[elem.get("id")] = (child.text or "").strip()
                    break
            elem.clear()
        elif name == "rule-result":
            res = None
            for child in elem:
                if local(child.tag) == "result":
                    res = (child.text or "").strip()
                    break
            results.append((elem.get("idref"), elem.get("severity", "unknown"), res))
            elem.clear()
        elif name == "score":
            try:
                scores.append({
                    "system": elem.get("system", ""),
                    "maximum": float(elem.get("maximum", "100")),
                    "value": float((elem.text or "0").strip()),
                })
            except ValueError:
                pass

    counts = {}
    for _rid, _sev, res in results:
        counts[res] = counts.get(res, 0) + 1

    passed = counts.get("pass", 0) + counts.get("fixed", 0)
    failed = counts.get("fail", 0)
    errored = counts.get("error", 0)
    evaluated = passed + failed + errored
    pass_rate = round(100.0 * passed / evaluated, 2) if evaluated else 0.0

    default = [s for s in scores if s["system"].endswith(":default")]
    main_score = (default or scores or [{"value": 0.0, "maximum": 100.0, "system": ""}])[0]

    failed_rules = [
        {"id": rid, "severity": sev, "title": titles.get(rid, rid)}
        for rid, sev, res in results if res in ("fail", "error")
    ]
    failed_rules.sort(key=lambda r: (SEVERITY_ORDER.get(r["severity"], 9), r["id"]))
    by_sev = {}
    for rule in failed_rules:
        by_sev[rule["severity"]] = by_sev.get(rule["severity"], 0) + 1

    print(json.dumps({
        "score": round(main_score["value"], 2),
        "score_max": main_score["maximum"],
        "score_system": main_score["system"],
        "pass_rate": pass_rate,
        "counts": counts,
        "evaluated": evaluated,
        "failed_total": len(failed_rules),
        "failed_by_severity": by_sev,
        "failed_rules": failed_rules[:max_items],
    }))


if __name__ == "__main__":
    main()
