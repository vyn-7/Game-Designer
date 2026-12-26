# Brief for research workers (shared)

You are a research worker on an evidence-based game-design skill repository at
this repository (the working directory containing this file).

Before starting read: `docs/CONVENTIONS.md` (data formats — follow exactly) and `docs/MANDATE.md`
sections 2–4 and 14 (research method and integrity rules).

Hard rules:
1. Never fabricate a source, number, quote, author, year, or finding. Fetch pages (curl / web search) and
   only record what you actually saw. Mark `read_depth` honestly. If you only saw a search snippet, say `snippet`.
2. Prefer primary sources (paper PDF/HTML on arXiv, ACM DL open-access, author pages, official docs, GDC Vault
   pages, postmortems). Follow citations from good papers. Actively search for contradicting / null findings.
3. Write ONLY the files assigned to you (stream tag given in your task). Do not touch other files.
4. Useful fetch commands: `curl -sL <url> | python3 -c "import sys,html,re;t=sys.stdin.read();t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S);print(re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))[:20000])"`;
   arXiv HTML versions live at `https://arxiv.org/html/<id>`; PDFs can be converted with `pdftotext` if installed
   (else `uv run --with pypdf python ...`). Semantic Scholar API: `https://api.semanticscholar.org/graph/v1/paper/search?query=...&fields=title,year,authors,venue,externalIds,abstract,citationCount,openAccessPdf`.
5. Claims must be actionable rules an agent can apply when designing/building games, with conditions and limits.
   Quality over quantity: ~15–30 well-read sources and ~15–30 claims per stream is the target.
6. Validate your YAML parses: `python3 -c "import yaml,sys;[yaml.safe_load(open(f)) for f in sys.argv[1:]]" <files>`.
7. When done, reply with a ≤200-word summary: files written, counts, the 3–5 most decision-relevant findings,
   and the biggest gaps. Do not paste file contents into the reply.
