#!/usr/bin/env python3
"""Minimal skill router / retrieval selector.

Usage:
  python3 tools/select_skills.py --task-type level --stage production --genre horror \
      --defects hard_to_navigate,unfair_encounter --query "blockout a chase sequence"
  python3 tools/select_skills.py --task-json task.json --max-skills 3 --explain

The selector reads router/catalog.yaml and returns a minimal sufficient set of specialist skills
(prerequisites included, capped by max_skills). It does not load full skill bodies; agents then
read only selected SKILL.md files. `game-design-router` is always included as the entry skill.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "router/catalog.yaml"


def load_catalog(path: Path = CATALOG) -> dict:
    return yaml.safe_load(path.read_text())


def _match_any(value: str | None, allowed: list[str]) -> bool:
    if not value or not allowed:
        return False
    allowed_l = {a.lower() for a in allowed}
    return "any" in allowed_l or value.lower() in allowed_l


def select_skills(task: dict, catalog: dict | None = None, max_skills: int | None = None) -> dict:
    """Return selection result dict for a task specification.

    Task keys: task_type, stage, genre, platform, defects (list[str]), query (str).
    Scoring is intentionally transparent and deterministic (no embeddings) for auditability.
    """
    catalog = catalog or load_catalog()
    max_skills = max_skills or catalog.get("max_skills_default", 3)
    min_score = float(catalog.get("min_score", 2.5))
    task_type = (task.get("task_type") or "").strip().lower()
    stage = (task.get("stage") or "").strip().lower()
    genre = (task.get("genre") or "").strip().lower()
    platform = (task.get("platform") or "").strip().lower()
    defects = {d.strip().lower() for d in (task.get("defects") or []) if d}
    query = (task.get("query") or "").strip()
    # Keep short domain terms (UI, XP) and phrase boundaries. A single word
    # from "screen shake" or "test plan" is not evidence for that phrase.
    normalized = " " + " ".join(re.findall(r"[a-z0-9]+", query.lower())) + " "

    def matches(trigger):
        phrase = " ".join(re.findall(r"[a-z0-9]+", trigger.lower()))
        # Ignore immediate exclusions such as "no HUD" while retaining
        # positive mentions elsewhere in the request.
        return bool(phrase) and any(
            not normalized[:match.start()].endswith((" no", " without"))
            for match in re.finditer(f" {phrase}(?= )", normalized)
        )

    # Only infer a bare object from a direct request. "Make a skill tree"
    # and "create a chest loot table" name different deliverables.
    request = re.match(
        r"(?:please )?(?:add|make|create|draw|paint|model|sculpt|build|design) "
        r"(?:(?:a|an|the|some) )?(.+?)(?= (?:for|in|to|with|on|at|beside|near) |$)",
        normalized.strip(),
    )
    requested_object = request.group(1) if request else None

    # Resolve per request. Never mutate the shared catalog between tasks.
    requirements = {}
    scored = []
    for s in catalog.get("skills", []):
        required = list(s.get("requires") or [])
        for dep, cues in s.get("requires_when", {}).items():
            if dep not in required and any(map(matches, cues)):
                required.append(dep)
        requirements[s["id"]] = required
        score = 0.0
        reasons = []
        if task_type and task_type in {t.lower() for t in s.get("task_types", [])}:
            score += 2.5 if task_type == "genre" else 4.0
            reasons.append(f"task_type={task_type}")
        if stage and stage in {a.lower() for a in s.get("stages", [])}:
            score += 0.5
            reasons.append(f"stage={stage}")
        genres = s.get("genres", [])
        if genre and genre in genres and genre != "any":
            # Compatibility alone should not route unrelated work, such as
            # a menu fix in an RPG, to economy design.
            score += 3.0 if task_type == "genre" or not (task_type or query) else 0.5
            reasons.append(f"genre={genre}")
        elif not genre and task_type == "genre":
            # Only infer genre from prose when genre design is the explicit task.
            named = [g for g in genres if g != "any" and matches(g)]
            if named:
                score += 3.0 if set(named).intersection(s.get("task_types", [])) else 0.5
                reasons.append("query_genre=" + ",".join(named))
        if platform and _match_any(platform, s.get("platforms", [])):
            if "any" not in {p.lower() for p in s.get("platforms", [])}:
                score += 1.5
                reasons.append(f"platform={platform}")
        dmatches = defects & {d.lower() for d in s.get("defect_triggers", [])}
        if dmatches:
            score += 3.0 + 0.5 * (len(dmatches) - 1)
            reasons.append("defects=" + ",".join(sorted(dmatches)))
        if requested_object in s.get("object_triggers", []):
            score += 3.0
            reasons.append("object=" + requested_object)
        for groups in s.get("intent_groups", []):
            # Require one cue from each group so timing alone cannot imply input feel.
            hits = [next(filter(matches, group), None) for group in groups]
            if hits and all(hits):
                score += 3.0
                reasons.append("intent=" + "+".join(hits))
                break
        strong = {t for t in s.get("strong_triggers", []) if matches(t)}
        weak = {t for t in s.get("query_triggers", []) if matches(t)} - strong
        # An isolated topic in free prose can be incidental. Require a phrase,
        # corroboration or an explicit short lookup before giving it full weight.
        if not (task_type or genre or defects) and len(normalized.split()) > 1:
            single = {
                t for t in strong if t.isalnum()
                and not normalized.startswith(f" {t} ")
                and not any(matches(f"{verb} {t}") for verb in ("enable", "disable", "add", "tune"))
            }
            strong -= single
            weak |= single
        if strong or weak:
            score += min(4.5, 3.0 * len(strong) + 1.5 * len(weak))
            reasons.append("query=" + ",".join(sorted(strong | weak)))
        if score >= min_score:
            scored.append({"id": s["id"], "score": round(score, 2), "reasons": reasons,
                           "requires": required,
                           "context_tokens_est": s.get("context_tokens_est")})

    scored.sort(key=lambda x: (-x["score"], x["id"]))
    selected = scored[:max_skills]
    # Include declared prerequisites even if they were outside top-k; keep deterministic order.
    by_id = {s["id"]: s for s in catalog.get("skills", [])}
    selected_ids = [x["id"] for x in selected]
    changed = True
    while changed:
        changed = False
        for sid in list(selected_ids):
            for req in requirements[sid]:
                if req not in selected_ids:
                    selected_ids.append(req)
                    changed = True
    overflow = len(selected_ids) > max_skills
    selected = [next(x for x in scored if x["id"] == sid) if any(x["id"] == sid for x in scored)
                else {"id": sid, "score": 0.0, "reasons": ["prerequisite"],
                      "requires": requirements[sid],
                      "context_tokens_est": by_id.get(sid, {}).get("context_tokens_est")}
                for sid in selected_ids]
    total_tokens = sum(int(s.get("context_tokens_est") or 0) for s in selected)
    return {
        "entry_skill": catalog.get("entry_skill", "game-design-router"),
        "task": {"task_type": task_type, "stage": stage, "genre": genre, "platform": platform,
                 "defects": sorted(defects), "query": query},
        "selected": selected,
        "skipped_higher_scoring": [x for x in scored if x["id"] not in selected_ids],
        "max_skills": max_skills,
        "overflow_prerequisites": overflow,
        "estimated_skill_context_tokens": total_tokens,
        "note": "Use this shortlist for the current decision. Revisit the router for later decisions and load relevant guide sections as needed.",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--task-json", type=Path, help="JSON file with task specification")
    ap.add_argument("--task-type", default="")
    ap.add_argument("--stage", default="")
    ap.add_argument("--genre", default="")
    ap.add_argument("--platform", default="")
    ap.add_argument("--defects", default="", help="comma-separated defect tags")
    ap.add_argument("--query", default="")
    ap.add_argument("--max-skills", type=int, default=None)
    output = ap.add_mutually_exclusive_group()
    output.add_argument("--paths", action="store_true", help="Print absolute paths to the router and selected skills, one per line")
    output.add_argument("--explain", action="store_true", help="show skipped candidates and scores")
    args = ap.parse_args(argv)

    if args.task_json:
        task = json.loads(args.task_json.read_text())
    else:
        task = {"task_type": args.task_type, "stage": args.stage, "genre": args.genre,
                "platform": args.platform,
                "defects": [d for d in args.defects.split(",") if d.strip()],
                "query": args.query}
    catalog = load_catalog()
    result = select_skills(task, catalog=catalog, max_skills=args.max_skills)
    if args.paths:
        paths = {s["id"]: ROOT / s["path"] for s in catalog["skills"]}
        files = [ROOT / "skills" / result["entry_skill"] / "SKILL.md"]
        files.extend(paths[s["id"]] for s in result["selected"])
        for path in files:
            if not path.is_file():
                ap.error(f"Missing skill file: {path}")
        print(*files, sep="\n")
        return 0
    if not args.explain:
        result.pop("skipped_higher_scoring", None)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
