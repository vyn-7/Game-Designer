#!/usr/bin/env python3
"""Repository validator: knowledge-quality regression checks.

Usage: python3 tools/validate.py [--strict] [--json]

Exit code 1 on any ERROR (and on WARN with --strict).
Checks (see docs/QUALITY_CHECKS.md for the rationale of each):
  sources   schema, unique ids, enums, honest read_depth, version/license for repos & benchmarks
  claims    schema, enums, source refs resolve, category discipline, staleness
  skills    frontmatter (Agent Skills spec), required sections, claim refs resolve, context budget,
            unsupported-engine hints, routing/prerequisite refs, overlap between descriptions
  bench     case schema, skill + rubric refs resolve, family coverage
  links     relative markdown links resolve
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TODAY = dt.date.today()

EVIDENCE_TYPES = {"peer_reviewed", "systematic_review", "benchmark", "official_docs", "postmortem",
                  "practitioner_talk", "book", "open_source", "community", "opinion"}
READ_DEPTHS = {"full", "partial", "abstract", "snippet"}
CATEGORIES = {"empirically_supported", "benchmark_supported", "technically_verified",
              "professionally_documented", "practitioner_heuristic", "project_hypothesis",
              "subjective_judgment"}
CONFIDENCE = {"high", "medium", "low"}
DOMAINS = {"core_loop", "systems", "level_design", "horror", "ux_hci", "game_feel", "visual_perception",
           "motivation_progression", "multiplayer_social", "economy", "difficulty_encounter",
           "analytics_playtest", "technical_art", "production", "agent_skills", "evaluation"}
REQUIRED_SKILL_SECTIONS = ["When to use", "Workflow", "Anti-patterns", "Verification"]
# Agent Skills spec guidance: keep SKILL.md body < ~5000 tokens / 500 lines; references loaded on demand.
SKILL_MAX_LINES = 500
SKILL_MAX_TOKENS = 5000
STALE_DAYS = 365
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
CLAIM_REF_RE = re.compile(r"\[(C-[A-Z]+-\d{3})\]")
SKILL_REF_RE = re.compile(r"`skill:([a-z0-9-]+)`")


class Report:
    def __init__(self):
        self.items: list[tuple[str, str, str]] = []

    def err(self, where, msg):
        self.items.append(("ERROR", where, msg))

    def warn(self, where, msg):
        self.items.append(("WARN", where, msg))

    def count(self, level):
        return sum(1 for i in self.items if i[0] == level)


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def load_yaml_list(path: Path, rep: Report) -> list:
    try:
        data = yaml.safe_load(path.read_text()) or []
    except yaml.YAMLError as e:
        rep.err(rel(path), f"YAML parse error: {e}")
        return []
    if not isinstance(data, list):
        rep.err(rel(path), "top level must be a list")
        return []
    return data


def as_date(v):
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def est_tokens(text: str) -> int:
    # Conservative heuristic (~4 chars/token for English prose). Recorded as an estimate, not a measurement.
    return len(text) // 4


# ----------------------------------------------------------------------------- sources
def check_sources(rep: Report) -> dict:
    sources = {}
    for f in sorted((ROOT / "research/sources").glob("*.yaml")):
        for i, s in enumerate(load_yaml_list(f, rep)):
            where = f"{rel(f)}#{i}"
            if not isinstance(s, dict):
                rep.err(where, "entry is not a mapping")
                continue
            sid = s.get("id")
            for k in ("id", "title", "year", "url", "evidence_type", "read_depth", "accessed"):
                if not s.get(k):
                    rep.err(where, f"source missing '{k}'")
            if sid in sources:
                rep.err(where, f"duplicate source id {sid}")
            if s.get("evidence_type") not in EVIDENCE_TYPES:
                rep.err(where, f"bad evidence_type {s.get('evidence_type')!r}")
            if s.get("read_depth") not in READ_DEPTHS:
                rep.err(where, f"bad read_depth {s.get('read_depth')!r}")
            if s.get("evidence_type") in {"benchmark", "open_source"} and not s.get("version"):
                rep.warn(where, f"{sid}: benchmark/repo without version or commit")
            url = str(s.get("url", ""))
            if url and not url.startswith(("http://", "https://")):
                rep.err(where, f"{sid}: url is not http(s)")
            if sid:
                s["_file"] = rel(f)
                sources[sid] = s
    return sources


# ----------------------------------------------------------------------------- claims
def check_claims(rep: Report, sources: dict) -> dict:
    claims = {}
    for f in sorted((ROOT / "research/claims").glob("*.yaml")):
        for i, c in enumerate(load_yaml_list(f, rep)):
            where = f"{rel(f)}#{i}"
            if not isinstance(c, dict):
                rep.err(where, "entry is not a mapping")
                continue
            cid = c.get("id", "?")
            for k in ("id", "claim", "domain", "category", "supports", "confidence", "conditions",
                      "limitations", "last_verified"):
                if c.get(k) in (None, "", []) and not (k == "supports" and c.get("category") in
                                                        {"project_hypothesis", "subjective_judgment"}):
                    rep.err(where, f"{cid}: missing '{k}'")
            if cid in claims:
                rep.err(where, f"duplicate claim id {cid}")
            if c.get("category") not in CATEGORIES:
                rep.err(where, f"{cid}: bad category {c.get('category')!r}")
            if c.get("confidence") not in CONFIDENCE:
                rep.err(where, f"{cid}: bad confidence {c.get('confidence')!r}")
            if c.get("domain") not in DOMAINS:
                rep.err(where, f"{cid}: bad domain {c.get('domain')!r}")
            refs = list(c.get("supports") or []) + list(c.get("qualifies") or [])
            for r in refs:
                if r not in sources:
                    rep.err(where, f"{cid}: references unknown source {r}")
            sup = [sources[r] for r in (c.get("supports") or []) if r in sources]
            cat = c.get("category")
            if cat == "empirically_supported":
                ok = any(s.get("evidence_type") in {"peer_reviewed", "systematic_review"}
                         and s.get("read_depth") in {"full", "partial"} for s in sup)
                if not ok:
                    rep.err(where, f"{cid}: empirically_supported needs a peer-reviewed source read at partial/full depth")
            if cat == "benchmark_supported" and not any(s.get("evidence_type") in {"benchmark", "peer_reviewed"} for s in sup):
                rep.err(where, f"{cid}: benchmark_supported needs a benchmark or paper source")
            if cat == "technically_verified" and not any(s.get("evidence_type") in {"official_docs", "open_source", "peer_reviewed", "benchmark"} for s in sup):
                rep.warn(where, f"{cid}: technically_verified without official docs / code source")
            if sup and all(s.get("read_depth") == "snippet" for s in sup) and c.get("confidence") != "low":
                rep.err(where, f"{cid}: all supporting sources are snippet-depth; confidence must be low")
            if c.get("confidence") == "high" and not c.get("qualifies"):
                rep.warn(where, f"{cid}: high confidence with no qualifying/contradicting source recorded")
            d = as_date(c.get("last_verified"))
            if d is None:
                rep.err(where, f"{cid}: last_verified is not a date")
            elif (TODAY - d).days > STALE_DAYS:
                rep.warn(where, f"{cid}: last verified {d} (> {STALE_DAYS} days): recheck")
            if cid:
                c["_file"] = rel(f)
                claims[cid] = c
    return claims


# ----------------------------------------------------------------------------- skills
def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    try:
        fm = yaml.safe_load(text[3:end])
    except yaml.YAMLError:
        return None, text
    return fm, text[end + 4:]


def tokenize(s: str) -> set:
    stop = {"the", "a", "an", "and", "or", "for", "to", "of", "in", "on", "with", "use", "when", "is", "it",
            "that", "this", "as", "by", "be", "are", "from", "at", "game", "games", "design", "player", "players"}
    return {w for w in re.findall(r"[a-z]+", s.lower()) if w not in stop and len(w) > 2}


def check_skills(rep: Report, claims: dict) -> dict:
    skills = {}
    for d in sorted((ROOT / "skills").iterdir()) if (ROOT / "skills").exists() else []:
        if not d.is_dir():
            continue
        f = d / "SKILL.md"
        where = rel(f)
        if not f.exists():
            rep.err(rel(d), "skill directory without SKILL.md")
            continue
        text = f.read_text()
        fm, body = parse_frontmatter(text)
        if not isinstance(fm, dict):
            rep.err(where, "missing or invalid YAML frontmatter")
            continue
        name, desc = fm.get("name"), fm.get("description", "")
        if name != d.name:
            rep.err(where, f"frontmatter name {name!r} != directory {d.name!r}")
        if not name or not NAME_RE.match(str(name)) or len(str(name)) > 64:
            rep.err(where, "name must be lowercase-hyphenated, <= 64 chars")
        if not desc or len(desc) > 1024:
            rep.err(where, "description required, <= 1024 chars")
        meta = fm.get("metadata") or {}
        for k in ("version", "status", "stage", "domains"):
            if k not in meta:
                rep.err(where, f"metadata.{k} missing")
        if meta.get("status") not in {"experimental", "candidate", "released", "deprecated"}:
            rep.err(where, f"metadata.status invalid: {meta.get('status')!r}")
        headings = re.findall(r"^##\s+(.+?)\s*$", body, flags=re.M)
        for sec in REQUIRED_SKILL_SECTIONS:
            if not any(h.lower().startswith(sec.lower()) for h in headings):
                rep.err(where, f"missing required section '## {sec}'")
        # sections must not be empty stubs
        for m in re.finditer(r"^##\s+(.+?)\s*$([\s\S]*?)(?=^##\s|\Z)", body, flags=re.M):
            content = re.sub(r"\s+", " ", m.group(2)).strip()
            if len(content) < 40:
                rep.err(where, f"section '## {m.group(1)}' is a stub (<40 chars)")
        inline_refs = set(CLAIM_REF_RE.findall(text))
        if inline_refs:
            rep.warn(where, f"inline claim tags in runtime SKILL.md ({len(inline_refs)}); move citations to references/evidence-notes.md")
        ref_files = sorted((d / "references").glob("*.md")) if (d / "references").exists() else []
        ev_file = d / "references/evidence-notes.md"
        if not ev_file.exists():
            rep.err(where, "missing references/evidence-notes.md for evidence traceability")
        all_refs = set(inline_refs)
        for rf in ref_files:
            r_refs = set(CLAIM_REF_RE.findall(rf.read_text()))
            for r in sorted(r_refs):
                if r not in claims:
                    rep.err(rel(rf), f"cites unknown claim {r}")
            all_refs |= r_refs
        for r in sorted(inline_refs):
            if r not in claims:
                rep.err(where, f"cites unknown claim {r}")
        if not all_refs:
            rep.err(where, "cites no claims across SKILL.md and references/*.md: evidence traceability missing")
        refs = all_refs
        lines = text.count("\n") + 1
        toks = est_tokens(text)
        if not re.search(r"^#\s+\S", body, flags=re.M):
            rep.err(where, "missing top-level '# Title' heading in SKILL.md body")
        if len(text) > 16000:
            rep.warn(where, f"character count {len(text)} exceeds 16000-char cross-harness cap")
        if lines > SKILL_MAX_LINES or toks > SKILL_MAX_TOKENS:
            rep.warn(where, f"context budget exceeded: {lines} lines, ~{toks} tokens (limit {SKILL_MAX_LINES}/{SKILL_MAX_TOKENS})")
        for ref_md in re.findall(r"\]\((references/[^)#]+)", text):
            if not (d / ref_md).exists():
                rep.err(where, f"missing reference file {ref_md}")
        # Engine capability hints that are commonly hallucinated / deprecated on Roblox.
        for bad, why in [(r"\bwait\(", "use task.wait()"), (r"\bspawn\(", "use task.spawn()"),
                         (r"BodyVelocity|BodyPosition|BodyGyro", "legacy BodyMovers; use constraints"),
                         (r"\bdelay\(", "use task.delay()")]:
            if re.search(bad, body):
                rep.warn(where, f"deprecated Roblox API mention ({why})")
        skills[d.name] = {"fm": fm, "meta": meta, "refs": refs, "tokens": toks, "lines": lines,
                          "text": text, "desc": desc}
    # prerequisites / routing references
    for sid, s in skills.items():
        for dep in s["meta"].get("requires", []) or []:
            if dep not in skills:
                rep.err(f"skills/{sid}/SKILL.md", f"requires unknown skill {dep}")
        for dep in set(SKILL_REF_RE.findall(s["text"])):
            if dep not in skills:
                rep.err(f"skills/{sid}/SKILL.md", f"routes to unknown skill `skill:{dep}`")
    # overlap between descriptions (cheap lexical proxy; semantic overlap via external tool)
    ids = sorted(skills)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ta, tb = tokenize(skills[a]["desc"]), tokenize(skills[b]["desc"])
            if ta and tb:
                j = len(ta & tb) / len(ta | tb)
                if j > 0.45:
                    rep.warn("skills", f"description overlap {a} ~ {b}: jaccard={j:.2f}")
    # claim used_by consistency
    for cid, c in claims.items():
        for u in c.get("used_by") or []:
            if u not in skills:
                rep.warn(c["_file"], f"{cid}: used_by unknown skill {u}")
    return skills


# ----------------------------------------------------------------------------- bench
CASE_KEYS = ("id", "family", "title", "difficulty", "capability", "skills_under_test", "prompt",
             "deliverable", "rubric", "checks")
FAMILIES = {"concept", "core_loop", "systems", "level", "art_direction", "asset_planning", "character_npc",
            "ui_ux", "genre", "economy", "multiplayer", "procgen", "orchestration", "implementation",
            "visual_revision", "playtest", "technical", "scope_regression"}


DIFFICULTIES = {"small", "multi_system", "multi_skill", "ambiguous", "conflicting",
                "defect_fix", "legacy", "edge", "platform", "open_ended", "negative"}
CHECK_KINDS = {"auto", "llm_judge", "human", "visual", "playtest"}


def bench_mapping(path, rep):
    try:
        data = yaml.safe_load(path.read_text())
    except yaml.YAMLError as error:
        rep.err(rel(path), f"YAML parse error: {error}")
        return {}
    if not isinstance(data, dict):
        rep.err(rel(path), "expected a mapping")
        return {}
    return data


def check_items(rep, where, items, fields, seen):
    if not isinstance(items, list) or not items:
        rep.err(where, "expected a nonempty list of checks or criteria")
        return
    for row in items:
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or
                                           not row[k].strip() for k in ("id", "kind", *fields)):
            rep.err(where, f"expected text id, kind and {fields}")
            continue
        if row["id"] in seen:
            rep.err(where, f"duplicate check or criterion id {row['id']}")
        seen.add(row["id"])
        if row["kind"] not in CHECK_KINDS:
            rep.err(where, f"bad kind {row['kind']!r}")
        weight = row.get("weight", 1)
        if type(weight) not in (int, float) or weight <= 0 or not math.isfinite(weight):
            rep.err(where, "weight must be positive and finite")


def check_bench(rep: Report, skills: dict) -> dict:
    cases, seen, covered = {}, set(), set()
    for f in sorted((ROOT / "bench/rubrics").glob("*.yaml")):
        rubric = bench_mapping(f, rep)
        if f.stem not in FAMILIES or rubric.get("family") != f.stem:
            rep.err(rel(f), "rubric family must match a known family and filename")
        check_items(rep, rel(f), rubric.get("criteria"), ("criterion", "check"), seen)

    for f in sorted((ROOT / "bench/cases").rglob("*.yaml")):
        where = rel(f)
        c = bench_mapping(f, rep)
        for k in CASE_KEYS:
            if k not in ("skills_under_test", "checks") and (
                    not isinstance(c.get(k), str) or not c[k].strip()):
                rep.err(where, f"case missing text '{k}'")
        cid = c.get("id")
        if cid != f.stem or not re.fullmatch(r"B-[A-Z]+-[0-9]{3}", f.stem):
            rep.err(where, "case id must match B-FAM-000 filename")
        elif cid in cases:
            rep.err(where, f"duplicate case id {cid}")
        else:
            cases[cid] = c
        family = f.parent.name
        if family not in FAMILIES or c.get("family") != family:
            rep.err(where, "unknown family or wrong case directory")
        if c.get("rubric") != family or not (ROOT / "bench/rubrics" / (family + ".yaml")).is_file():
            rep.err(where, "missing or mismatched family rubric")
        difficulty = c.get("difficulty")
        if not isinstance(difficulty, str) or difficulty not in DIFFICULTIES:
            rep.err(where, f"bad difficulty {difficulty!r}")
        elif difficulty in ("negative", "defect_fix"):
            covered.add(family)
        targets = c.get("skills_under_test")
        if not isinstance(targets, list) or not targets:
            rep.err(where, "skills_under_test must be a nonempty list")
        else:
            for target in targets:
                if not isinstance(target, str) or target not in skills:
                    rep.err(where, f"skill under test {target!r} does not exist")
        check_items(rep, where, c.get("checks"), ("description",), seen)
    for family in sorted(FAMILIES - covered):
        rep.err("bench/cases", f"{family} needs a negative or defect_fix case")
    if len(cases) < 30:
        rep.err("bench/cases", "pilot requires at least 30 cases")
    # Reliability registry: every case must declare how (or whether) its checks can be graded.
    # Enforced only when bench/oracles.yaml exists (unit-test temp roots omit it).
    registry_path = ROOT / "bench/oracles.yaml"
    if registry_path.is_file():
        try:
            registry = yaml.safe_load(registry_path.read_text())
        except yaml.YAMLError as error:
            rep.err(rel(registry_path), f"YAML parse error: {error}")
            registry = []
        entries = {}
        if isinstance(registry, list):
            for row in registry:
                if isinstance(row, dict) and isinstance(row.get("id"), str):
                    entries[row["id"]] = row
        else:
            rep.err(rel(registry_path), "oracle registry must be a list")
        for cid in sorted(set(cases) - set(entries)):
            rep.err(rel(registry_path), f"{cid}: missing reliability tier entry")
        for cid in sorted(set(entries) - set(cases)):
            rep.err(rel(registry_path), f"{cid}: registry entry without a case")
        for cid, row in entries.items():
            case = cases.get(cid)
            if case is None:
                continue
            tier = row.get("tier")
            if tier not in ("deterministic_oracle", "artifact_grader", "fixture_grader",
                            "archived_probe", "human_blocked"):
                rep.err(rel(registry_path), f"{cid}: unknown tier {tier!r}")
                continue
            oracle = row.get("oracle")
            if tier != "human_blocked" and not oracle:
                rep.err(rel(registry_path), f"{cid}: tier {tier} requires an oracle/grader path")
            for op in [p.strip() for p in str(oracle).split(";")] if oracle else []:
                if op and not (ROOT / op).exists():
                    rep.err(rel(registry_path), f"{cid}: oracle path missing: {op}")
            if tier == "deterministic_oracle":
                checks = case.get("checks") or []
                expected = case.get("expected")
                kinds = [ch.get("kind") for ch in checks if isinstance(ch, dict)]
                if kinds != ["auto"] or not isinstance(expected, list) \
                        or not expected or not all(type(v) is int for v in expected):
                    rep.err(rel(registry_path),
                            f"{cid}: deterministic_oracle requires one auto check and integer expected[]")
    return cases


def check_catalog(rep, skills):
    path = ROOT / "router/catalog.yaml"
    where = rel(path)
    if not path.is_file():
        rep.err(where, "missing catalog")
        return
    catalog = bench_mapping(path, rep)
    entry = catalog.get("entry_skill")
    rows = catalog.get("skills")
    if not isinstance(entry, str) or entry not in skills or not isinstance(rows, list):
        rep.err(where, "expected a known entry skill and a list of specialists")
        return

    def cues(values):
        return isinstance(values, list) and values and all(
            isinstance(v, str) and v.strip() for v in values)

    expected = set(skills) - {entry}
    seen = set()
    for row in rows:
        sid = row.get("id") if isinstance(row, dict) else None
        if not isinstance(sid, str) or sid not in expected or sid in seen:
            rep.err(where, f"unknown or duplicate specialist {sid!r}")
            continue
        seen.add(sid)
        if row.get("requires", []) != skills[sid]["meta"].get("requires", []):
            rep.err(where, f"{sid}: prerequisites differ from skill metadata")
        if "status" in skills[sid]["meta"] and row.get("status") != skills[sid]["meta"].get("status"):
            rep.err(where, f"{sid}: status {row.get('status')!r} differs from skill metadata {skills[sid]['meta'].get('status')!r}")
        if "tokens" in skills[sid] and row.get("context_tokens_est") != skills[sid]["tokens"]:
            rep.warn(where, f"{sid}: context_tokens_est {row.get('context_tokens_est')!r} differs from measured {skills[sid]['tokens']}")
        conditional = row.get("requires_when", {})
        if not isinstance(conditional, dict):
            rep.err(where, f"{sid}: requires_when must be a mapping")
        else:
            for dep, terms in conditional.items():
                if dep not in expected or dep == sid or not cues(terms):
                    rep.err(where, f"{sid}: invalid conditional dependency {dep!r}")
        if "object_triggers" in row and not cues(row["object_triggers"]):
            rep.err(where, f"{sid}: invalid object_triggers")
        groups = row.get("intent_groups", [])
        if not isinstance(groups, list) or any(
                not isinstance(g, list) or not g or not all(map(cues, g)) for g in groups):
            rep.err(where, f"{sid}: invalid intent_groups")
    for sid in sorted(expected - seen):
        rep.err(where, f"missing specialist {sid}")


def check_claims_tested(rep: Report, claims: dict, cases: dict):
    for cid, c in claims.items():
        tested = c.get("tested_in_repo", False)
        if tested is False:
            continue
        if not isinstance(tested, list) or not tested or not all(isinstance(x, str) and x in cases for x in tested):
            rep.err(c["_file"], f"{cid}: tested_in_repo must be false or a nonempty list of valid case ids (got {tested!r})")


# ----------------------------------------------------------------------------- links
def _tier_counts(cases: dict) -> dict:
    path = ROOT / "bench/oracles.yaml"
    if not path.is_file():
        return {}
    try:
        entries = yaml.safe_load(path.read_text()) or []
    except yaml.YAMLError:
        return {}
    tiers = {e["id"]: e.get("tier") for e in entries if isinstance(e, dict) and e.get("id")}
    counts: dict[str, int] = {}
    for cid in cases:
        tier = tiers.get(cid, "missing")
        counts[tier] = counts.get(tier, 0) + 1
    return dict(sorted(counts.items()))


def check_links(rep: Report):
    for f in ROOT.rglob("*.md"):
        if any(p in {".git", "node_modules", "runs"} for p in f.parts):
            continue
        for target in re.findall(r"\]\(([^)\s]+)\)", f.read_text(errors="ignore")):
            if target.startswith(("http", "mailto:", "#", "file:", "conversation:")):
                continue
            path = target.split("#")[0]
            if path and not (f.parent / path).exists() and not (ROOT / path.lstrip("/")).exists():
                rep.err(rel(f), f"broken relative link: {target}")


def main():
    strict = "--strict" in sys.argv
    as_json = "--json" in sys.argv
    rep = Report()
    sources = check_sources(rep)
    claims = check_claims(rep, sources)
    skills = check_skills(rep, claims)
    check_catalog(rep, skills)
    cases = check_bench(rep, skills)
    check_claims_tested(rep, claims, cases)
    check_links(rep)
    summary = {
        "sources": len(sources), "claims": len(claims), "skills": len(skills), "cases": len(cases),
        "claims_by_category": {k: sum(1 for c in claims.values() if c.get("category") == k) for k in sorted(CATEGORIES)},
        "claims_tested_in_repo": sum(1 for c in claims.values() if c.get("tested_in_repo")),
        "cases_by_family": {k: sum(1 for c in cases.values() if c.get("family") == k) for k in sorted(FAMILIES)},
        "cases_by_reliability_tier": _tier_counts(cases),
        "skill_tokens_est": {k: v["tokens"] for k, v in skills.items()},
        "errors": rep.count("ERROR"), "warnings": rep.count("WARN"),
    }
    if as_json:
        print(json.dumps({"summary": summary, "items": rep.items}, indent=2, default=str))
    else:
        for lvl, where, msg in rep.items:
            print(f"{lvl:5} {where}: {msg}")
        print(json.dumps(summary, indent=2))
    sys.exit(1 if rep.count("ERROR") or (strict and rep.count("WARN")) else 0)


if __name__ == "__main__":
    main()
