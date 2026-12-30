"""Regression tests for the skill selector. Run: python3 -m pytest tests/ -q"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import select_skills as ss  # noqa: E402


def ids(result):
    return [s["id"] for s in result["selected"]]


def test_level_navigation_selects_level_skill_only_for_narrow_task():
    r = ss.select_skills({"task_type": "level", "stage": "production", "genre": "horror",
                          "defects": ["hard_to_navigate"], "query": "blockout a chase sequence"})
    assert "level-blockout-encounters" in ids(r)
    assert "game-design-router" == r["entry_skill"]
    assert len(ids(r)) <= r["max_skills"]


def test_horror_multiplayer_selects_both_genre_skills():
    r = ss.select_skills({"task_type": "genre", "stage": "concept", "genre": "horror",
                          "query": "multiplayer co-op horror lobby and monster tension"})
    assert "horror-suspense-design" in ids(r)
    assert "multiplayer-social-design" in ids(r)
    assert len(ids(r)) <= 3


def test_unknown_task_with_clear_defect_still_routes():
    r = ss.select_skills({"task_type": "review", "defects": ["unreadable_text", "low_contrast"]})
    assert "ui-ux-readability" in ids(r)


def test_prerequisite_is_added():
    r = ss.select_skills({"task_type": "economy", "genres": "tycoon", "query": "currency sink"})
    assert "progression-economy" in ids(r)
    assert "core-loop-design" in ids(r)


def test_never_loads_everything_by_default():
    r = ss.select_skills({"task_type": "implementation", "query": "implement and verify feature"})
    assert len(ids(r)) <= 3


def test_empty_input_returns_no_skills():
    r = ss.select_skills({})
    assert ids(r) == []
    assert r["estimated_skill_context_tokens"] == 0


def test_level_alone_does_not_imply_horror():
    assert ids(ss.select_skills({"task_type": "level"})) == ["level-blockout-encounters"]


def test_genre_compatibility_is_not_a_request_for_a_specialist():
    assert ids(ss.select_skills({"genre": "rpg", "task_type": "ui_ux"})) == ["ui-ux-readability"]


def test_visual_creation_and_revision():
    for query, specialist in [
        ("Build a game about repairing airships", "art-direction-readability"),
        ("Compare shading for the hull", "art-direction-readability"),
        ("Our materials all look plastic", "art-direction-readability"),
        ("Try cel shading on the pilot", "art-direction-readability"),
        ("Design a GUI for a handheld game", "ui-ux-readability"),
        ("The menus look generic", "ui-ux-readability"),
        ("All the rooms look the same", "level-blockout-encounters"),
        ("Create a map for a downhill race", "level-blockout-encounters"),
        ("Design playable views and skyline vistas for a coastal map", "level-blockout-encounters"),
        ("Fix cover placement and chokepoints on a three-lane map", "level-blockout-encounters"),
        ("Improve third-person camera occlusion and cutaway framing", "level-blockout-encounters"),
        ("Sculpt terrain landforms and fix modular kit seams", "level-blockout-encounters"),
        ("Set up functional lighting and a 3d skybox for the harbor district", "level-blockout-encounters"),
    ]:
        assert specialist in ids(ss.select_skills({"query": query})), query


def test_visual_techniques_route_to_art_without_extra_skills():
    for query in [
        "Add parallax to my 2D platformer",
        "Our scrolling backgrounds look flat",
        "Make bullet hell trails easier to read",
        "Design strategy map icons at two zoom levels",
        "Improve match-3 tile art",
        "Improve the sense of speed in my racer",
        "Fix volumetric fog trails in a haunted harbor",
    ]:
        assert ids(ss.select_skills({"query": query})) == ["art-direction-readability"], query


def test_short_asset_requests_and_visible_quality_defects_select_art():
    for query in [
        "Add a tree", "Make a chest for the flooded foundry", "Create some game assets",
        "Make assets", "Polish these 3D assets",
        "Keep the crate silhouette readable at a distance", "Design combat VFX for a mage",
        "Draw a sprite sheet for the shopkeeper", "Model a low-poly street lamp",
        "The props look like primitives", "Our sprites look pasted on",
    ]:
        assert ids(ss.select_skills({"query": query})) == ["art-direction-readability"], query
    assert ids(ss.select_skills({"defects": ["unfinished_assets"]})) == ["art-direction-readability"]


def test_object_names_do_not_route_unrelated_tasks_to_art():
    for query in [
        "Make a skill tree", "Create a chest loot table", "Build a tree traversal algorithm",
        "Add a stamina bar to the HUD", "Make a blockout of a chest", "Balance sword damage",
    ]:
        assert "art-direction-readability" not in ids(ss.select_skills({"query": query})), query
    for query in ["Set a triangle budget for 3D props", "Profile the GPU budget for spell VFX"]:
        assert ids(ss.select_skills({"query": query})) == ["asset-pipeline-budgets"], query


def test_area_art_routing_separates_mood_and_shading_from_mechanics():
    for query in [
        "Make this cave darker",
        "Make this area feel dark and scary",
        "Improve overall map visual quality",
        "Make the environment look AAA",
        "Make the ruined station feel eerie and more vibrant",
        "Design a wet brick shader",
        "Fix color grading across doorways",
    ]:
        assert ids(ss.select_skills({"query": query})) == ["art-direction-readability"], query
    assert set(ids(ss.select_skills({"query": "Improve map visuals and atmosphere"}))) == {
        "art-direction-readability", "level-blockout-encounters"
    }
    for query in ["Fix a dark mode menu", "Implement a snow damage timer",
                  "Balance the level for a scary difficulty spike", "Measure atmospheric pressure"]:
        assert "art-direction-readability" not in ids(ss.select_skills({"query": query})), query


def test_visual_routing_respects_narrow_tasks():
    assert "level-blockout-encounters" not in ids(ss.select_skills(
        {"query": "Design a warning and map each requirement to a test"}))
    for query in ["Check SQL database views for user login",
                  "Measure camera battery drain on mobile devices"]:
        assert "level-blockout-encounters" not in ids(ss.select_skills({"query": query})), query
    assert ids(ss.select_skills({"task_type": "ui_ux", "query": "Fix subtitle clipping"})) == [
        "ui-ux-readability"
    ]
    for query in ["Build a save system for my game", "Profile GPU time for smoke particles",
                  "No cel shading", "No parallax", "Balance projectile damage", "Fix strategy save files", "Calculate a crafting recipe for my platformer"]:
        assert "art-direction-readability" not in ids(ss.select_skills({"query": query})), query


def test_short_terms_phrases_and_exclusions():
    assert ids(ss.select_skills({"query": "UI"})) == ["ui-ux-readability"]
    assert ids(ss.select_skills({"query": "screen-shake"})) == ["game-feel-juice"]
    assert ids(ss.select_skills({"query": "shake the toolbox on the screen"})) == []
    assert ids(ss.select_skills({"query": "without HUD"})) == []
    assert ids(ss.select_skills({"query": "no HUD here, enable HUD elsewhere"})) == ["ui-ux-readability"]


def test_probe_counts_both_errors_and_includes_prerequisites():
    from eval_routing import evaluate
    probe = dict(id="mixed", task={"task_type": "economy"},
                 required=["game-feel-juice"], forbidden=["core-loop-design"])
    result = evaluate([probe], ss.load_catalog())
    assert result["with_misses"] == result["with_forbidden"] == 1
    assert result["clean"] == 0
    assert result["tokens_est"] > 0


def test_genre_design_can_infer_topic_while_incidental_mentions_abstain():
    assert "horror-suspense-design" in ids(ss.select_skills(
        {"task_type": "genre", "query": "Design a horror slice"}))
    assert not ids(ss.select_skills({"query": "Sort the horror book titles"}))


def test_spatial_prerequisite_does_not_leak_between_requests():
    catalog = ss.load_catalog()
    for query, spatial in [("Generate dungeon rooms", True), ("Roll item perks", False),
                           ("Generate a walkable maze", True), ("Rotate crops", False)]:
        result = ss.select_skills({"task_type": "procgen", "query": query}, catalog, max_skills=1)
        assert "procedural-generation" in ids(result)
        assert ("level-blockout-encounters" in ids(result)) == spatial
        assert result["overflow_prerequisites"] == spatial


def test_timing_requires_a_control_and_movement_context():
    task = {"query": "I tap before landing but nothing happens"}
    assert "game-feel-juice" in ids(ss.select_skills(task))
    assert "game-feel-juice" not in ids(ss.select_skills({"query": "Landing before dawn"}))


def test_action_and_progression_phrases():
    assert "level-blockout-encounters" in ids(ss.select_skills({"query": "Greybox a refinery"}))
    route = ss.select_skills({"query": "Track telemetry events for the new XP curve"})
    assert set(ids(route)) == {"progression-economy", "core-loop-design", "playtest-analytics"}


def test_intake_bypass_still_counts_a_missed_game_task():
    from eval_routing import evaluate
    probe = dict(id="level", task={"task_type": "level"},
                 required=["level-blockout-encounters"], forbidden=[])
    result = evaluate([probe], ss.load_catalog(), {"level": "outside"})
    assert result["with_misses"] == 1
    assert result["clean"] == result["tokens_est"] == 0


def test_visual_realism_includes_short_requests_and_concrete_defects():
    for query in ("Make a game", "Make it more realistic", "Make the map more realistic",
                  "Make my game more realistic",
                  "Fix shadows", "Fix shadow acne on the pier",
                  "Give the water realistic reflections", "Fix sliding feet on stairs",
                  "Build a browser game about collecting shells"):
        assert "art-direction-readability" in ids(ss.select_skills({"query": query})), query


def test_realism_alone_does_not_make_rules_an_art_task():
    for query in ("Make inflation more realistic", "Balance realistic weapon damage",
                  "Make the physics more realistic"):
        assert "art-direction-readability" not in ids(ss.select_skills({"query": query})), query


def test_lettering_routes_by_surface_and_action():
    for query in ("Make a sign for the tavern", "Draw the game logo",
                  "Fix the neon sign", "The text on the map looks generic"):
        assert "art-direction-readability" in ids(ss.select_skills({"query": query})), query
    for query in ("Make my GUI text more interesting", "The buttons are plain text",
                  "Improve button layout", "Create a button", "Make the font less boring"):
        assert "ui-ux-readability" in ids(ss.select_skills({"query": query})), query
    for query in ("Map the jump button to space", "Fix missed button presses",
                  "Sign in with a controller", "Sign the release build"):
        assert not {"art-direction-readability", "ui-ux-readability"}.intersection(
            ids(ss.select_skills({"query": query}))), query

def test_router_directory_covers_catalog_and_resolves_guide_names():
    catalog = ss.load_catalog()
    root = Path(__file__).resolve().parents[1] / "skills"
    router = (root / catalog["entry_skill"] / "SKILL.md").read_text()
    rows = re.findall(r"^\| [^|]+\| `([a-z0-9-]+)` \| ([^|]+)\|", router, re.MULTILINE)
    assert sorted(name for name, _ in rows) == sorted(s["id"] for s in catalog["skills"])
    for name, guidance in rows:
        assert (root / name / "SKILL.md").is_file()
        for guide in re.findall(r"`([^`]+\.md)`", guidance):
            assert (root / name / "references" / guide).is_file(), (name, guide)


def test_roblox_studio_forge_routes_visual_and_vfx_tasks_without_hijacking_netcode():
    for query in (
        "Build cool fire slash VFX and PBR textures for my Roblox Studio game",
        "Create a SurfaceAppearance and MeshPart lantern for Roblox",
        "Fix Roblox lighting and Atmosphere for a twilight shrine map",
    ):
        assert "roblox-studio-forge" in ids(ss.select_skills({"query": query})), query
    for query in (
        "Fix server reconciliation lag compensation in a multiplayer shooter",
        "Balance gold sinks and XP curves in an RPG",
    ):
        assert "roblox-studio-forge" not in ids(ss.select_skills({"query": query})), query


def test_blender_3d_vfx_forge_routes_custom_blender_cc0_and_bloom_vfx_precisely():
    for query in (
        "Write a forge_bpy Blender script to sculpt a katana and export .glb",
        "Kitbash Poly Haven CC0 models with custom Blender stone pillars",
        "Render a Blender VFX fire burst flipbook and glowing anime slash",
        "Download ambientCG CC0 PBR textures and stylize them for anime",
    ):
        assert "blender-3d-vfx-forge" in ids(ss.select_skills({"query": query})), query
    for query in (
        "Balance gold sinks and XP curves in an RPG",
        "Fix subtitle clipping in the HUD",
        "Set a triangle budget for 3D props",
    ):
        assert "blender-3d-vfx-forge" not in ids(ss.select_skills({"query": query})), query


def test_vehicle_art_is_distinct_from_game_rules_and_infrastructure():
    for query in ("Add a tram", "Create a 3D bus", "The bus looks like a box", "Polish a 3D model of a truck",
                  "The vehicle looks unfinished", "Improve hard surface modeling",
                  "My 3D model looks cartoonish and needs realistic procedural PBR textures",
                  "Add normal map and roughness map depth so my 3D prop does not look plastic",
                  "Create a cool fire VFX mesh and scrolling flame texture for a sword slash",
                  "Make stylized cartoon 3D meshes with cel shading and toon outlines",
                  "Draw a painted 2D sprite and pixel art slash animation"):
        assert "art-direction-readability" in ids(ss.select_skills({"query": query})), query
    for query in ("Build a bus timetable", "Make car physics more realistic", "Balance car acceleration",
                  "Create a message bus", "Train a model", "Fix vehicle input delay",
                  "Configure a firewall rule for server traffic"):
        assert "art-direction-readability" not in ids(ss.select_skills({"query": query})), query


def test_paths_from_another_project(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert ss.main(["--paths", "--query", "Design a core loop with a meaningful choice every turn"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        str(ss.ROOT / "skills/game-design-router/SKILL.md"),
        str(ss.ROOT / "skills/core-loop-design/SKILL.md"),
    ]
    assert ss.main(["--paths", "--query", ""]) == 0
    assert capsys.readouterr().out.splitlines() == [str(ss.ROOT / "skills/game-design-router/SKILL.md")]


def test_roblox_studio_first_routing_and_pages_builder(tmp_path):
    from tools.build_pages import build_pages_site

    for query in (
        "Make a Roblox shooter game with weapons and a HUD",
        "Build a horror map in Roblox Studio",
        "Create a medieval RPG in Roblox with sound effects",
        "Export an rbxlx place for my Roblox game",
        "Help me script a Roblox Studio simulator",
    ):
        selected = ids(ss.select_skills({"query": query}))
        assert selected and selected[0] == "roblox-studio-forge", (query, selected)

    res = build_pages_site(tmp_path / "site", limit=24, include_blender_heroes=False)
    assert res["ok"] is True and res["live_glbs"] == res["total_entries"] and res["live_glbs"] == 28
    assert (tmp_path / "site" / "index.html").is_file()
    assert (tmp_path / "site" / ".nojekyll").is_file()
