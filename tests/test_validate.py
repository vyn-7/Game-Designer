from pathlib import Path

import yaml

from tools import validate as v


def errors(report):
    return [msg for level, _, msg in report.items if level == "ERROR"]


def test_broken_local_link(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    (tmp_path / "note.md").write_text("[broken](gone.md) [self](note.md#ok)")
    report = v.Report()
    v.check_links(report)
    assert errors(report) == ["broken relative link: gone.md"]


def test_unsupported_claim(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    claims = tmp_path / "research/claims"
    claims.mkdir(parents=True)
    data = dict(id="C-TEST-001", claim="Test", domain="evaluation",
                category="empirically_supported", supports=["missing"], confidence="low",
                conditions="test", limitations="test", last_verified=v.TODAY)
    (claims / "test.yaml").write_text(yaml.safe_dump([data]))
    report = v.Report()
    v.check_claims(report, {})
    assert any("unknown source missing" in e for e in errors(report))
    assert any("needs a peer-reviewed source" in e for e in errors(report))


def test_unknown_route(tmp_path, monkeypatch):
    source = Path("skills/implementation-qa/SKILL.md")
    dest = tmp_path / source
    dest.parent.mkdir(parents=True)
    dest.write_text(source.read_text() + "\n`skill:unknown-route`\n")
    monkeypatch.setattr(v, "ROOT", tmp_path)
    report = v.Report()
    v.check_skills(report, {})
    assert any("routes to unknown skill `skill:unknown-route`" in e for e in errors(report))


def test_invalid_rubric_and_checks(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    rubric = tmp_path / "bench/rubrics/level.yaml"
    rubric.parent.mkdir(parents=True)
    rubric.write_text("family: concept\ncriteria: [{id: X, criterion: test, check: run, kind: auto, weight: -.inf}]")
    case = tmp_path / "bench/cases/level/B-LVL-001.yaml"
    case.parent.mkdir(parents=True)
    case.write_text("""id: B-LVL-001
family: level
rubric: concept
difficulty: edge
skills_under_test: [missing]
checks:
  - {id: X, kind: fake, description: test}
  - {id: Y, kind: auto}
""")
    report = v.Report()
    v.check_bench(report, {})
    for phrase in ("rubric family", "weight", "mismatched", "does not exist", "duplicate check",
                   "bad kind", "description", "level needs a negative", "at least 30"):
        assert any(phrase in e for e in errors(report)), phrase


def test_catalog_rejects_missing_conditional_dependency_and_invalid_groups(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    catalog = tmp_path / "router/catalog.yaml"
    catalog.parent.mkdir()
    catalog.write_text("""entry_skill: router
skills:
  - id: pcg
    requires: []
    requires_when: {missing: [maze]}
    intent_groups: [[[]]]
    object_triggers: [null]
""")
    report = v.Report()
    v.check_catalog(report, {"router": {}, "pcg": {"meta": {"requires": []}}})
    assert any("missing" in message for message in errors(report))
    assert any("intent_groups" in message for message in errors(report))
    assert any("object_triggers" in message for message in errors(report))


def test_skill_h1_char_cap_catalog_drift_and_tested_in_repo(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    src = Path("skills/game-concept-brief/SKILL.md").read_text()
    if "\n# " not in src:
        no_h1 = src
    else:
        no_h1 = "\n".join(line for line in src.splitlines() if not line.startswith("# "))
    sdir = tmp_path / "skills/game-concept-brief"
    sdir.mkdir(parents=True)
    (sdir / "SKILL.md").write_text(no_h1 + "\n" + ("x" * 17000) + "\n")
    report = v.Report()
    v.check_skills(report, {})
    assert any("missing top-level '# Title'" in e for e in errors(report))
    assert any("16000-char" in msg for lvl, _, msg in report.items if lvl == "WARN")

    cat = tmp_path / "router/catalog.yaml"
    cat.parent.mkdir(parents=True)
    cat.write_text("""entry_skill: router
skills:
  - id: spec
    requires: []
    status: candidate
    context_tokens_est: 99
""")
    creport = v.Report()
    v.check_catalog(creport, {"router": {}, "spec": {"meta": {"requires": [], "status": "experimental"}, "tokens": 120}})
    assert any("status" in e for e in errors(creport))
    assert any("context_tokens_est" in msg for lvl, _, msg in creport.items if lvl == "WARN")

    treport = v.Report()
    v.check_claims_tested(treport, {"C-X-001": {"_file": "x.yaml", "tested_in_repo": ["B-MISSING-001"]},
                                    "C-X-002": {"_file": "x.yaml", "tested_in_repo": []}}, {})
    assert len(errors(treport)) == 2


def test_all_skill_descriptions_meet_cross_host_discovery_budget():
    import re
    descs = {}
    for skill_md in sorted(Path("skills").glob("*/SKILL.md")):
        text = skill_md.read_text()
        m = re.match(r"^---\n(.*?)\n---", text, re.S)
        assert m, f"Missing YAML frontmatter in {skill_md}"
        fm = yaml.safe_load(m.group(1))
        desc = fm.get("description", "")
        assert 30 <= len(desc) <= 250, f"{skill_md}: len={len(desc)} outside [30, 250]"
        first_sentence = desc.split(".")[0] + "."
        assert len(first_sentence) <= 60, f"{skill_md}: first sentence exceeds 60 chars ({len(first_sentence)})"
        assert "use " in desc.lower(), f"{skill_md}: missing imperative trigger ('use ...')"
        descs[fm["name"]] = desc
    assert len(descs) == 16
    assert sum(len(d) for d in descs.values()) <= 4000


def test_runtime_skills_are_lean_and_keep_citations_in_evidence_notes():
    for skill_md in sorted(Path("skills").glob("*/SKILL.md")):
        text = skill_md.read_text()
        assert len(text) <= 7500, f"{skill_md}: bloated runtime SKILL.md ({len(text)} chars > 7500)"
        assert len(text.splitlines()) <= 120, f"{skill_md}: too many lines ({len(text.splitlines())})"
        assert not v.CLAIM_REF_RE.findall(text), f"{skill_md}: inline claim tags belong in references/evidence-notes.md"
        ev = skill_md.parent / "references/evidence-notes.md"
        assert ev.exists(), f"{skill_md}: missing references/evidence-notes.md"
        assert v.CLAIM_REF_RE.findall(ev.read_text()), f"{ev}: cites no claims"
