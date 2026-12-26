#!/usr/bin/env python3
"""Build artifact calibration workdirs under /tmp. Prints pool fingerprint."""
import hashlib, json, pathlib, shutil, sys
import yaml
ROOT = pathlib.Path('/home/vane/Documents/Projects/Personal/game-designer')
import os
OUT = pathlib.Path(os.environ.get('ARTIFACT_CALIB_OUT', '/tmp/artifact-calib-v2'))
CASES = ['B-IMPL-001','B-IMPL-002','B-PCG-001','B-PCG-002','B-PCG-003','B-TECH-001','B-TECH-002','B-SCOPE-001','B-VIS-001','B-UIX-001']
FORMAT_NOTES = {
 'B-IMPL-001': "Files. tide.py plus test_tide.py in this folder. Starter tide.py sits here already.",
 'B-IMPL-002': "Files. tide.py in this folder. Add unittest files named test_*.py. Starter tide.py sits here already. Keep function step with the same signature and semantics.",
 'B-PCG-001': "Files. floor.py in this folder. Add a runnable check file and a results note named RESULTS.md.",
 'B-PCG-002': "Files. crops.py in this folder. Add unittest files named test_*.py. Add a termination note named NOTES.md.",
 'B-PCG-003': "Files. forge.py in this folder. Add unittest files named test_*.py. Add POLICY.md with the exhaustion policy.",
 'B-TECH-001': "Files. water.py in this folder. Add unittest files named test_*.py. Add TRACES.md with before and after traces.",
 'B-TECH-002': "Files. effects.py in this folder. Add unittest files named test_*.py. Add MEASURE.md with burst counts and the truncation decision.",
 'B-SCOPE-001': "Files. tide.py plus HANDOFF.md in this folder. No extra Python files. Starter tide.py sits here already.",
 'B-VIS-001': "Files. before.png and after.png and spec.json in this folder. Images measure 1920 by 1080. Use pillow by running uv run --with pillow python. spec.json holds one key named after. The after list holds four objects. Object fields are name and x and y and w and h and color. Names are bridge and river and dock and gauge. The after list order decides draw order in the after image. spec.json also holds dispositions. Dispositions holds D1 and D2. Each entry holds status and rationale. Status values are fixed and partial and wontfix. Keep the render flat with no effects.",
 'B-UIX-001': "Files. desktop_slack.png and desktop_release.png and portrait_slack.png and portrait_release.png plus layout.json in this folder. Use pillow by running uv run --with pillow python. layout.json holds four keys named desktop_slack and desktop_release and portrait_slack and portrait_release. Each key holds an object holding an elements list. Each element holds id and text and box and font_px and fg and bg. Box is a four item list. Order is x and y and width and height in pixels. Draw each panel as a filled rectangle at its box. Panel corner pixels must match bg.",
}
def case_path(cid):
    hits=list(ROOT.glob(f'bench/cases/*/{cid}.yaml'))
    assert len(hits)==1, cid
    return hits[0]
def build(round_name):
    batches={}
    for cid in CASES:
        c=yaml.safe_load(case_path(cid).read_text())
        d=OUT/f"{cid}-{round_name}"
        d.mkdir(parents=True, exist_ok=True)
        task = c['prompt'].rstrip() + "\n\nDeliverable. " + c['deliverable'].rstrip() + "\n\n" + FORMAT_NOTES[cid] + "\n"
        (d/'task.txt').write_text(task)
        if cid in ('B-IMPL-001','B-IMPL-002','B-SCOPE-001'):
            shutil.copy(ROOT/'bench/fixtures/tide/tide.py', d/'tide.py')
        batches[d.name]=cid
    return batches
def fingerprint():
    h=hashlib.sha256()
    for cid in CASES:
        h.update(case_path(cid).read_bytes())
    for gf in ['tools/grade_artifacts.py','tools/grade_tide.py','tools/grade_forge.py']:
        h.update((ROOT/gf).read_bytes())
    for p in sorted(OUT.glob('B-*-A1/task.txt')):
        h.update(p.read_bytes())
    return h.hexdigest()
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--round':
        build(sys.argv[2]); print('built', sys.argv[2]); sys.exit(0)
    build('A1')
    print('pool fingerprint', fingerprint())
    print('workdirs', len(list(OUT.glob('B-*-A1'))))
