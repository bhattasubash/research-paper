import json
import time
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path

RAW_DIR = Path("research/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

CORE_IDS = [
    ("2603.13036", "Interrogating Design Homogenization in Web Vibe Coding"),
    ("2605.23657", "OpenSkillEval"),
    ("2610.21185", "Mine, Sample, Render"),
    ("2608.23067", "Signal or Noise / WebDev-Skills-Bench"),
    ("2602.12670", "SkillsBench"),
    ("2607.22928", "Design Theater"),
    ("2610.11539", "Design Creativity Bench"),
]

HEADERS = {"User-Agent": "ResearchLitReviewBot/1.0 (mailto:research-local@example.com)"}

def fetch_url(url, retries=3, backoff=2.0):
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                time.sleep(backoff * (attempt + 1))
                continue
            return e.code, e.read()
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(backoff)
                continue
            raise

id_list = ",".join(x[0] for x in CORE_IDS)
arxiv_url = f"https://export.arxiv.org/api/query?id_list={id_list}&max_results=20"
status, xml_bytes = fetch_url(arxiv_url)
(RAW_DIR / "core_arxiv.xml").write_bytes(xml_bytes)
print(f"arXiv API status: {status}, bytes: {len(xml_bytes)}")

ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
root = ET.fromstring(xml_bytes)
entries = root.findall("atom:entry", ns)
print(f"Entries returned: {len(entries)}")
for entry in entries:
    eid = entry.findtext("atom:id", "", ns)
    title = " ".join(entry.findtext("atom:title", "", ns).split())
    pub = entry.findtext("atom:published", "", ns)
    authors = [a.findtext("atom:name", "", ns) for a in entry.findall("atom:author", ns)]
    cats = [c.attrib.get("term", "") for c in entry.findall("atom:category", ns)]
    print(f"- ID: {eid}")
    print(f"  Title: {title}")
    print(f"  Published: {pub} | Cats: {cats} | Authors({len(authors)}): {', '.join(authors[:4])}{'...' if len(authors)>4 else ''}")

print("\n--- Semantic Scholar Core Lookup ---")
for aid, label in CORE_IDS:
    s2_url = (
        f"https://api.semanticscholar.org/graph/v1/paper/ARXIV:{aid}"
        "?fields=paperId,title,year,venue,publicationDate,citationCount,openAccessPdf,externalIds,"
        "citations.paperId,citations.title,citations.year,citations.venue,citations.publicationDate,"
        "citations.externalIds,citations.openAccessPdf,citations.authors,citations.abstract"
    )
    code, body = fetch_url(s2_url, retries=4, backoff=3.0)
    out_path = RAW_DIR / f"s2_core_{aid}.json"
    out_path.write_bytes(body)
    if code == 200:
        data = json.loads(body.decode("utf-8"))
        cits = data.get("citations") or []
        print(f"[200] {aid} ({label}): title='{data.get('title')}', citations={data.get('citationCount')} (returned {len(cits)})")
    else:
        print(f"[{code}] {aid} ({label}): {body[:200]}")
    time.sleep(1.5)
