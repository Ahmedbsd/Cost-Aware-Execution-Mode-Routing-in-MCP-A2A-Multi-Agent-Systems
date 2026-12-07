"""Assemble 07_Paper/final_paper.md from sections/*.md and verify consistency.

- Citations in sections are written [@A030] or [@A030; @A007] (inventory IDs). They are resolved against
  01_Literature/bibliography.bib; an unknown ID stops the build.
- Citations are rendered author-year, e.g. (Dobrovolskyi, 2026); same author-year pairs get a/b suffixes.
- The reference list contains exactly the cited entries; bib notes marked [?] are carried into the reference.
- Checks: figure files exist, figure/table numbers are sequential, no unresolved [@...] remains.
Writes final_paper.md, references/references.md and verification_report.md.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
BIB = PAPER.parent / "01_Literature" / "bibliography.bib"


def parse_bib(text: str) -> dict[str, dict]:
    entries = {}
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, re.S):
        typ, key, body = m.group(1), m.group(2).strip(), m.group(3)
        fields = {}
        for fm in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", body):
            fields[fm.group(1).lower()] = fm.group(2).strip()
        fields["_type"] = typ.lower()
        entries[key] = fields
    return entries


def clean(s: str) -> str:
    s = s.replace("{\\'i}", "í").replace('{\\"u}', "ü").replace("{\\`i}", "ì").replace("\\url", "")
    return re.sub(r"[{}]", "", s).replace("--", "–").strip()


def authors(e: dict) -> list[str]:
    a = e.get("author", "")
    if a.startswith("{") and a.endswith("}"):
        return [clean(a)]                                   # corporate author
    return [clean(x) for x in re.split(r"\s+and\s+", a)]


def surname(a: str) -> str:
    return a.split(",")[0].strip() if "," in a else a


def cite_label(e: dict) -> str:
    au = authors(e)
    if len(au) == 1:
        return surname(au[0])
    if len(au) == 2 and au[1] != "others":
        return f"{surname(au[0])} & {surname(au[1])}"
    return f"{surname(au[0])} et al."


def ref_authors(e: dict) -> str:
    out = []
    for a in authors(e):
        if a == "others":
            out.append("et al."); continue
        if "," in a:
            last, first = [p.strip() for p in a.split(",", 1)]
            initials = " ".join(f"{p[0]}." for p in re.split(r"[\s\-]+", first) if p)
            out.append(f"{last}, {initials}")
        else:
            out.append(a)
    if len(out) > 1 and out[-1] != "et al.":
        return ", ".join(out[:-1]) + ", & " + out[-1]
    return ", ".join(out[:-1]) + (" " if out[-1] == "et al." else "") + out[-1] if len(out) > 1 else out[0]


def reference(e: dict, year_label: str) -> str:
    t = e["_type"]
    parts = [f"{ref_authors(e)} ({year_label}). {clean(e['title'])}."]
    if t == "article":
        parts.append(f"*{clean(e['journal'])}*" + (f", {clean(e['pages'])}" if "pages" in e else "") + ".")
    elif t in ("inproceedings",):
        parts.append(f"In *{clean(e['booktitle'])}*" + (f", pp. {clean(e['pages'])}" if "pages" in e else "") + ".")
    elif t == "incollection":
        parts.append(f"In {clean(e.get('editor', '')).replace(' and ', ', ')} (Eds.), *{clean(e['booktitle'])}*"
                     + (f", pp. {clean(e['pages'])}" if "pages" in e else "") + f". {clean(e.get('publisher', ''))}.")
    elif t == "techreport":
        parts.append(f"{clean(e.get('institution', ''))}, {clean(e.get('type', 'Report'))} {clean(e.get('number', ''))}.")
    if "eprint" in e:
        parts.append(f"arXiv:{e['eprint']}.")
    if "howpublished" in e:
        parts.append(f"{clean(e['howpublished'])}.")
    if "doi" in e:
        parts.append(f"https://doi.org/{e['doi']}")
    elif "url" in e:
        parts.append(clean(e["url"]))
    note = clean(e.get("note", "")).replace("[?]", "to be verified:").replace("; to be verified:", "; to be verified:")
    if note:
        parts.append(f"[{note}]")
    return " ".join(p for p in parts if p.strip(" ."))


def main() -> int:
    bib = parse_bib(BIB.read_text(encoding="utf-8"))
    by_id = {k.split("_")[0]: k for k in bib}
    sections = sorted((PAPER / "sections").glob("*.md"))
    text = "\n\n".join(s.read_text(encoding="utf-8").strip() for s in sections)
    problems: list[str] = []

    # ---- resolve citations (order of first appearance)
    order: list[str] = []
    for grp in re.findall(r"\[(@[^\]]+)\]", text):
        for c in re.findall(r"@(A\d{3})", grp):
            if c not in by_id:
                problems.append(f"UNKNOWN citation @{c}")
            elif c not in order:
                order.append(c)
    if any(p.startswith("UNKNOWN") for p in problems):
        print("\n".join(problems)); return 1
    labels: dict[str, str] = {}
    seen: dict[tuple, list[str]] = {}
    for c in order:
        e = bib[by_id[c]]
        seen.setdefault((cite_label(e), e.get("year", "n.d.")), []).append(c)
    for (lab, yr), ids in seen.items():
        for i, c in enumerate(ids):
            labels[c] = f"{yr}{'abcdefghij'[i]}" if len(ids) > 1 else yr

    def render(m):
        ids = re.findall(r"@(A\d{3})", m.group(1))
        return "(" + "; ".join(f"{cite_label(bib[by_id[c]])}, {labels[c]}" for c in ids) + ")"
    body = re.sub(r"\[(@[^\]]+)\]", render, text)
    if "[@" in body:
        problems.append("unresolved citation marker left in text")

    # ---- reference list (alphabetical)
    refs = sorted(order, key=lambda c: (cite_label(bib[by_id[c]]).lower(), labels[c]))
    ref_lines = [f"- {reference(bib[by_id[c]], labels[c])}" for c in refs]
    ref_md = "## References\n\n" + "\n".join(ref_lines) + "\n"
    (PAPER / "references").mkdir(exist_ok=True)
    (PAPER / "references" / "references.md").write_text(ref_md, encoding="utf-8")

    # ---- figures and tables
    figs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", body)
    for f in figs:
        if not (PAPER / f).exists():
            problems.append(f"missing figure file {f}")
    fig_nums = [int(n) for n in re.findall(r"\*Figure (\d+)\.", body)]
    tab_nums = [int(n) for n in re.findall(r"\*\*Table (\d+)\.\*\*", body)]
    if fig_nums != list(range(1, len(fig_nums) + 1)):
        problems.append(f"figure captions not sequential: {fig_nums}")
    if tab_nums != list(range(1, len(tab_nums) + 1)):
        problems.append(f"table captions not sequential: {tab_nums}")
    for kind, nums in (("Figure", fig_nums), ("Table", tab_nums)):
        for n in {int(x) for x in re.findall(rf"\b{kind} (\d+)\b", body)}:
            if n not in nums:
                problems.append(f"{kind} {n} referenced but has no caption")

    unused = sorted(set(by_id) - set(order))
    unverified = [f"{c}: {clean(bib[by_id[c]].get('note', ''))}" for c in refs if "[?]" in bib[by_id[c]].get("note", "")]
    (PAPER / "final_paper.md").write_text(body.strip() + "\n\n" + ref_md, encoding="utf-8")

    words = len(re.findall(r"\w+", body))
    report = ["# Paper verification report (generated by build_paper.py)", "",
              f"- Sections assembled: {len(sections)} ({', '.join(s.name for s in sections)})",
              f"- Words (body, excluding references): {words:,}",
              f"- Cited works: {len(order)} of {len(bib)} bibliography entries; every citation resolves to a bib entry",
              f"- Figures: {len(fig_nums)} captions, {len(figs)} image files (all present: {not any('figure file' in p for p in problems)})",
              f"- Tables: {len(tab_nums)} numbered captions",
              f"- Bibliography entries not cited: {', '.join(unused) if unused else 'none'}",
              "- Cited entries with unverified bibliographic fields (carried into the reference list):",
              *[f"  - {u}" for u in unverified],
              "", "## Problems", *(f"- {p}" for p in problems or ["none"])]
    (PAPER / "verification_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
