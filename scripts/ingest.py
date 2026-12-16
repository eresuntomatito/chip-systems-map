#!/usr/bin/env python3
"""Registers new PDFs as sources.

Drop PDFs into maps/<map>/sources/inbox/ (or its sources/pdf/ with any name) and run:
    python3 scripts/ingest.py maps/<map>
Each unknown PDF gets an id (publisher-year-slug), is renamed to sources/pdf/<id>.pdf,
its text is extracted to sources/text/<id>.txt, and a stub entry is appended to the
map's data/sources.json with "status": "unreviewed" and "share": "private".
Then fill in the stub (title, publisher, date, url, kind) and add claims that cite it.
"""
import json, re, subprocess, shutil, sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as P



def meta(pdf):
    info = {}
    if shutil.which("pdfinfo"):
        out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        info = dict(l.split(":", 1) for l in out.splitlines() if ":" in l)
        info = {k.strip(): v.strip() for k, v in info.items()}
    return info


def slug(s, n=5):
    words = [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in {"the", "a", "an", "of", "to", "and", "in", "on", "for", "how", "is", "are"}]
    return "-".join(words[:n]) or "untitled"


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/ingest.py maps/<map>")
    map_dir = Path(sys.argv[1]).resolve()
    P.configure(map_dir, json.loads((map_dir / "config.json").read_text(encoding="utf-8")))
    SRC, INBOX = map_dir / "data" / "sources.json", map_dir / "sources" / "inbox"
    P.TEXT_DIR.mkdir(parents=True, exist_ok=True)
    sources = json.loads(SRC.read_text(encoding="utf-8"))
    known = {s["id"] for s in sources}
    INBOX.mkdir(parents=True, exist_ok=True)
    candidates = list(INBOX.glob("*.pdf")) + [p for p in P.PDF_DIR.glob("*.pdf") if p.stem not in known]
    if not candidates:
        print("Nothing new: put PDFs in sources/inbox/.")
        return
    for pdf in candidates:
        name = pdf.stem
        # Browser "Save as PDF" names look like "Title _ Publisher" or "Title - Publisher".
        parts = re.split(r" [_|\-–] ", name)
        title, publisher = (parts[0], parts[-1]) if len(parts) > 1 else (name, "")
        info = meta(pdf)
        title = info.get("Title") if info.get("Title") and len(info.get("Title")) > 10 and not info["Title"].startswith("Microsoft") else title
        year = str(date.today().year)
        sid = f"{slug(publisher, 2) or 'source'}-{year}-{slug(title, 4)}"
        while sid in known:
            sid += "-b"
        known.add(sid)
        target = P.PDF_DIR / f"{sid}.pdf"
        pdf.rename(target)
        P.extract_text(target, P.TEXT_DIR / f"{sid}.txt")
        sources.append({"id": sid, "title": title, "publisher": publisher or "UNKNOWN", "authors": "", "date": year,
                        "kind": "news", "url": "", "pdf_url": "", "get": "user-provided", "share": "private",
                        "status": "unreviewed", "note": f"Ingested from '{pdf.name}'. Check title, publisher, date, url and kind."})
        print(f"+ {sid}  ←  {pdf.name}")
    SRC.write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Registered. Review the new entries in {SRC.relative_to(Path.cwd()) if SRC.is_relative_to(Path.cwd()) else SRC}, then run scripts/build.py {sys.argv[1]}.")


if __name__ == "__main__":
    main()
