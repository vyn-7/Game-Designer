"""Score required and forbidden selections separately on labeled prompts."""
import argparse
import json

import yaml

from select_skills import ROOT, load_catalog, select_skills


def evaluate(probes, catalog, intake=None):
    if intake is not None and set(intake) != {p["id"] for p in probes}:
        raise ValueError("Intake must classify each prompt exactly once")
    known = {s["id"] for s in catalog["skills"]}
    rows = {}
    for probe in probes:
        name = probe["id"]
        required, forbidden = set(probe["required"]), set(probe["forbidden"])
        if name in rows or required & forbidden or (required | forbidden) - known:
            raise ValueError(f"Duplicate id, conflicting or unknown labels in {name}")
        task = dict(probe["task"])
        if intake is not None:
            decision = intake[name]
            if decision == "outside":
                # A non-game task bypasses the router. Still score it against
                # every label so incorrectly bypassed requests count as misses.
                task = {}
            elif decision != "unknown":
                task["task_type"] = decision
        route = select_skills(task, catalog)
        selected = [s["id"] for s in route["selected"]]
        rows[name] = {
            "selected": selected,
            "missing": sorted(required.difference(selected)),
            "forbidden": sorted(forbidden.intersection(selected)),
            "tokens_est": route["estimated_skill_context_tokens"],
        }
    return {
        "prompts": len(rows),
        "with_misses": sum(bool(r["missing"]) for r in rows.values()),
        "with_forbidden": sum(bool(r["forbidden"]) for r in rows.values()),
        "clean": sum(not r["missing"] and not r["forbidden"] for r in rows.values()),
        "tokens_est": sum(r["tokens_est"] for r in rows.values()),
        "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", nargs="?", default="probes", choices=["probes", "replication", "final", "transfer"])
    parser.add_argument("--intake", type=argparse.FileType("r"), help="Frozen id-to-task-type JSON")
    args = parser.parse_args()
    filename = f"routing_{args.suite}.yaml"
    probes = yaml.safe_load((ROOT / "eval" / filename).read_text())
    print(json.dumps(evaluate(probes, load_catalog(), json.load(args.intake) if args.intake else None), indent=2))
