"""Build the ACM-format PDF (acmart, sigconf) from the same section files as final_paper.md.

usage:  python build_pdf.py <path-to-pandoc>
- citations [@A030] -> \\citep{A030_...} resolved against 01_Literature/bibliography.bib (ACM-Reference-Format)
- pipe tables -> table / table* floats (caption from the preceding "**Table N.**" paragraph)
- Mermaid diagrams -> TikZ figures (same content); PNG figures -> figure / figure* floats
- output: latex/paper.tex (+ paper.bib) and pdf/paper_acm.pdf (pdflatex + bibtex via MiKTeX)
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
BIB = PAPER.parent / "01_Literature" / "bibliography.bib"
LATEX, PDF = PAPER / "latex", PAPER / "pdf"
PANDOC = sys.argv[1] if len(sys.argv) > 1 else "pandoc"

SYM = {"P\u0302": "\\ensuremath{\\hat{P}}", "\u0108": "\\ensuremath{\\hat{C}}", "\u2212": "\\ensuremath{-}",
       "\u00b7": "\\ensuremath{\\cdot}", "\u2713": "\\ensuremath{\\checkmark}", "\u03bb": "\\ensuremath{\\lambda}",
       "\u00d7": "\\ensuremath{\\times}", "\u03b4": "\\ensuremath{\\delta}", "\u2265": "\\ensuremath{\\geq}",
       "\u2264": "\\ensuremath{\\leq}", "\u2192": "\\ensuremath{\\rightarrow}", "\u03b8": "\\ensuremath{\\theta}",
       "\u03bc": "\\ensuremath{\\mu}", "\u00b1": "\\ensuremath{\\pm}", "\u03b1": "\\ensuremath{\\alpha}"}
PH = {k: f"ZZSYM{i}ZZ" for i, k in enumerate(SYM)}          # ASCII placeholders survive pandoc untouched

WIDE_FIGS = {"fig1_success_by_tier.png", "fig3_resources.png"}

TIKZ = {1: r"""
\begin{figure*}[t]
\centering
\resizebox{0.92\textwidth}{!}{%
\begin{tikzpicture}[font=\footnotesize,
  box/.style={draw, rounded corners=2pt, align=center, fill=white, inner sep=3pt, minimum height=8mm},
  srv/.style={draw, cylinder, shape border rotate=90, aspect=0.25, align=center, fill=white, minimum width=20mm, minimum height=10mm, inner sep=2pt},
  grp/.style={draw, rounded corners=3pt, fill=black!5, inner sep=5pt},
  arr/.style={-{Stealth[length=1.8mm]}, semithick}]
\node[box, text width=46mm] (rp) at (0,0) {\textbf{Routing policy}\\C1: always M1;\; C2: rule table\\C2-H: keyword rule;\; C3: CAEM-Router};
\node[box, text width=18mm] (ex) at (4.3,0) {Execution\\engine};
\node[box, text width=27mm] (sy) at (7.6,0) {Synthesis\\(M3 only; LLM, no tools)};
\node (task) at (-3.6,0) {Task};
\node (ans) at (10.3,0) {JSON answer};
\draw[arr] (task) -- (rp); \draw[arr] (rp) -- (ex); \draw[arr] (ex) -- (sy); \draw[arr] (sy) -- (ans);
\begin{scope}[on background layer]
\node[grp, fit=(rp)(ex)(sy), label={[font=\footnotesize\bfseries]above:Orchestrator (MCP host + A2A client)}] (orch) {};
\end{scope}
\foreach \n/\x/\s in {SalesAgent/2.4/sales, InventoryAgent/4.9/inventory, FinanceAgent/7.4/finance, PolicyAgent/9.9/knowledge} {
  \node[box, text width=20mm] (\n) at (\x,-2.5) {\n};
  \node[srv] (\s) at (\x,-4.6) {\s\\[-1pt]{\scriptsize 4 tools}};
  \draw[arr] (\n) -- node[right, font=\scriptsize]{MCP} (\s);
}
\begin{scope}[on background layer]
\node[grp, fit=(SalesAgent)(PolicyAgent), label={[font=\footnotesize\bfseries]right:\begin{tabular}{l}A2A v1.0 specialists\\[-1pt]{\scriptsize\normalfont opaque; Agent Card + ReAct loop}\end{tabular}}] (spec) {};
\node[grp, fit=(sales)(knowledge), label={[font=\footnotesize\bfseries]right:\begin{tabular}{l}MCP 2026-07-28 tool servers\\[-1pt]{\scriptsize\normalfont Streamable HTTP; shared by all modes}\end{tabular}}] (mcp) {};
\end{scope}
\draw[arr] (ex.south) -- node[right, font=\scriptsize, align=left]{M2: SendMessage (1 agent)\\M3: SendMessage per DAG level} (ex.south |- spec.north);
\draw[arr] (ex.south west) ++(0.15,0) |- (0.2,-1.15) |- node[pos=0.25, left, font=\scriptsize]{M1: tools/call} (mcp.west);
\end{tikzpicture}}
\caption{Implemented architecture. Every configuration uses the same LLM, specialists and MCP servers; only the routing policy differs.}
\label{fig:architecture}
\end{figure*}
""", 2: r"""
\begin{figure*}[t]
\centering
\resizebox{0.95\textwidth}{!}{%
\begin{tikzpicture}[font=\footnotesize,
  box/.style={draw, rounded corners=2pt, align=center, fill=white, inner sep=3pt, minimum height=9mm},
  dec/.style={draw, diamond, aspect=2.2, align=center, fill=black!5, inner sep=1pt},
  arr/.style={-{Stealth[length=1.8mm]}, semithick}]
\node (task) at (0,0) {Task};
\node[box, text width=30mm] (ret) at (2.6,0) {\textbf{1} Retrieve top-$k$ tools \& skills (joint BM25 index)};
\node[dec, text width=24mm] (fp) at (6.9,0) {\textbf{2} One capability and margin $\geq\theta$?};
\node[box, text width=30mm] (m1f) at (11.4,0) {M1 (fast path,\\no routing LLM call)};
\node[box, text width=28mm] (pro) at (2.6,-2.6) {\textbf{3} LLM task profile: sub-goals + dependency DAG};
\node[box, text width=28mm] (fea) at (6.1,-2.6) {\textbf{4} Feasible modes: M1 always; M2 if 1 cap.; M3 if $\geq$2};
\node[box, text width=24mm] (sco) at (9.4,-2.6) {\textbf{5} score $=\hat{P}-\lambda\hat{C}$\\(tie $\rightarrow$ cheaper)};
\node[box, text width=20mm] (exe) at (12.4,-2.6) {\textbf{6} Execute\\M1 / M2 / M3};
\node[dec, text width=18mm] (ok) at (15.4,-2.6) {Required JSON keys present?};
\node[box, text width=22mm] (esc) at (15.4,-4.6) {Escalate once to the other mode};
\node (ans) at (18.2,-2.6) {Answer};
\draw[arr] (task) -- (ret); \draw[arr] (ret) -- (fp);
\draw[arr] (fp) -- node[above, font=\scriptsize]{yes} (m1f);
\draw[arr] (fp.south) -- node[right, font=\scriptsize]{no} ++(0,-0.55) -| (pro.north);
\draw[arr] (pro) -- (fea); \draw[arr] (fea) -- (sco); \draw[arr] (sco) -- (exe);
\draw[arr] (m1f.south) -- ++(0,-0.75) -| (exe.north);
\draw[arr] (exe) -- (ok);
\draw[arr] (ok) -- node[above, font=\scriptsize]{yes} (ans);
\draw[arr] (ok) -- node[right, font=\scriptsize]{no} (esc);
\draw[arr] (esc.east) -| (ans.south);
\end{tikzpicture}}
\caption{CAEM-Router decision workflow (configuration C3).}
\label{fig:workflow}
\end{figure*}
"""}

PREAMBLE = r"""\documentclass[sigconf,nonacm,screen]{acmart}
\usepackage{array}
\usepackage{calc}
\usepackage{adjustbox}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,fit,backgrounds,shapes.geometric}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\providecommand{\pandocbounded}[1]{#1}
\graphicspath{{../figures/}}
\setlength{\emergencystretch}{3em}
\makeatletter\g@addto@macro\UrlBreaks{\do\_\do\-\do\.}\makeatother
\Urlmuskip=0mu plus 1mu
\renewcommand{\arraystretch}{1.1}
\begin{document}
\title{%TITLE%}
\author{Ahmed Amine Boussaoudi}
\affiliation{\institution{Faculty of Sciences Semlalia, Cadi Ayyad University}\city{Marrakech}\country{Morocco}}
\author{Atimad Bel Caid}
\affiliation{\institution{Faculty of Sciences Semlalia, Cadi Ayyad University}\city{Marrakech}\country{Morocco}}
\renewcommand{\shortauthors}{Boussaoudi and Bel Caid}
\begin{abstract}
%ABSTRACT%
\end{abstract}
\begin{CCSXML}
<ccs2012>
<concept><concept_id>10010147.10010178.10010219</concept_id><concept_desc>Computing methodologies~Distributed artificial intelligence</concept_desc><concept_significance>500</concept_significance></concept>
<concept><concept_id>10010147.10010178.10010179</concept_id><concept_desc>Computing methodologies~Natural language processing</concept_desc><concept_significance>300</concept_significance></concept>
</ccs2012>
\end{CCSXML}
\ccsdesc[500]{Computing methodologies~Distributed artificial intelligence}
\ccsdesc[300]{Computing methodologies~Natural language processing}
\keywords{%KEYWORDS%}
\maketitle
"""


def bib_keys() -> dict[str, str]:
    return {k.split("_")[0]: k for k in re.findall(r"@\w+\{([^,]+),", BIB.read_text(encoding="utf-8"))}


def sub_syms(s: str) -> str:
    for k, v in PH.items():
        s = s.replace(k, v)
    return s


def unsub_syms(s: str) -> str:
    for k, v in PH.items():
        s = s.replace(v, SYM[k])
    return s


def pandoc(md: str) -> str:
    r = subprocess.run([PANDOC, "-f", "markdown-auto_identifiers", "-t", "latex", "--natbib", "--wrap=none", "--columns=110"],
                       input=md.encode("utf-8"), capture_output=True)
    if r.returncode:
        raise SystemExit(r.stderr.decode())
    return r.stdout.decode("utf-8").replace(chr(13) + chr(10), chr(10))


def widen_tables(md: str) -> str:
    """Rewrite pipe-table separator rows so pandoc's relative column widths follow the content length."""
    lines, out, i = md.splitlines(), [], 0
    while i < len(lines):
        if i + 1 < len(lines) and lines[i].startswith("|") and re.match(r"^\|(\s*:?-+:?\s*\|)+\s*$", lines[i + 1]):
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in [lines[i]] + lines[i + 2:j]]
            ncol = len(rows[0])
            w = [max(8, min(60, max(len(r[c]) if c < len(r) else 0 for r in rows))) for c in range(ncol)]
            out += [lines[i], "|" + "|".join("-" * x for x in w) + "|"] + lines[i + 2:j]
            i = j
        else:
            out.append(lines[i]); i += 1
    return "\n".join(out)


def prepare(md: str, keys: dict[str, str]) -> str:
    md = re.sub(r"@(A\d{3})\b", lambda m: "@" + keys[m.group(1)], md)            # citations
    md = re.sub(r"^## \d+\.\s+(.*)$", r"# \1", md, flags=re.M)                     # numbered section
    md = re.sub(r"^### \d+\.\d+\s+(.*)$", r"## \1", md, flags=re.M)                # numbered subsection
    md = re.sub(r"^## (Data and Code Availability)$", r"# \1 {-}", md, flags=re.M)
    # Acknowledgments -> acmart's acks environment (unnumbered, ACM style)
    md = re.sub(r"^## Acknowledgments\n\n(.*?)\s*\Z",
                lambda m: "```{=latex}\n\\begin{acks}\n" + m.group(1).strip() + "\n\\end{acks}\n```\n", md, flags=re.S | re.M)
    # Mermaid diagrams -> TikZ (the caption line that follows is dropped; TikZ carries it)
    def mer(m):
        n = int(m.group(2))
        return "```{=latex}\n" + TIKZ[n] + "\n```\n"
    md = re.sub(r"```mermaid\n.*?```\n\*Figure (?P<x>(\d+))\.[^\n]*\*\n", lambda m: mer(m), md, flags=re.S)
    # images + caption -> figure floats
    def img(m):
        f, cap = Path(m.group(1)).name, m.group(3).strip().replace("%", r"\%")
        env = "figure*" if f in WIDE_FIGS else "figure"
        width = "0.8\\textwidth" if f in WIDE_FIGS else "\\columnwidth"
        return ("```{=latex}\n\\begin{%s}[t]\n\\centering\n\\includegraphics[width=%s]{%s}\n\\caption{ZZCAPSTARTZZ%sZZCAPENDZZ}\n\\end{%s}\n```\n"
                % (env, width, f, cap, env))
    md = re.sub(r"!\[[^\]]*\]\(([^)]+)\)\n\n\*Figure (\d+)\.\s*(.*?)\*\n", img, md)
    # table captions -> marker paragraph directly before the table
    md = re.sub(r"^\*\*Table (\d+)\.\*\*\s*(.*)$", r"ZZTABCAPZZ \2", md, flags=re.M)
    return sub_syms(widen_tables(md))


def brace_end(s: str, i: int) -> int:
    depth = 0
    for j in range(i, len(s)):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0:
            return j
    raise ValueError("unbalanced braces")


def floats(tex: str) -> str:
    out, pos = [], 0
    while True:
        i = tex.find("\\begin{longtable}", pos)
        if i < 0:
            out.append(tex[pos:]); break
        cap = None
        pre = tex[pos:i]
        m = re.search(r"ZZTABCAPZZ\s*(.*?)\s*$", pre, re.S)
        if m:
            cap, pre = m.group(1).strip(), pre[:m.start()]
        out.append(pre)
        spec_start = tex.index("{", i + len("\\begin{longtable}[]"))
        spec_end = brace_end(tex, spec_start)
        spec = tex[spec_start + 1:spec_end]
        end = tex.index("\\end{longtable}", spec_end)
        body = tex[spec_end + 1:end]
        body = re.sub(r"\\noalign\{\}", "", body)
        body = re.sub(r"\\endhead|\\endlastfoot|\\endfirsthead", "", body)
        body = body.replace("\\bottomrule", "") + "\n\\bottomrule\n"
        body = re.sub(r"\n\s*\n", "\n", body)                    # a blank line (\par) is illegal inside tabular
        spec = re.sub(r"\n\s*", " ", spec)
        ncol = spec.count("p{") + len(re.findall(r"(?<![\w{])[lcr](?![\w}])", re.sub(r"\{[^{}]*\}", "", spec)))
        wide = ncol >= 5 or "p{" in spec and ncol >= 4
        env = "table*" if wide else "table"
        width = "\\textwidth" if wide else "\\columnwidth"
        spec = spec.replace("\\linewidth", width)
        tab = f"\\begin{{tabular}}{{{spec}}}{body}\\end{{tabular}}"
        if "p{" not in spec:
            tab = f"\\begin{{adjustbox}}{{max width={width}}}\n{tab}\n\\end{{adjustbox}}"
        captex = f"\\caption{{{cap}}}\n" if cap else ""
        out.append(f"\\begin{{{env}}}[t]\n\\centering\\footnotesize\n{captex}{tab}\n\\end{{{env}}}\n")
        pos = end + len("\\end{longtable}")
    return "".join(out)


def main() -> None:
    keys = bib_keys()
    secs = sorted((PAPER / "sections").glob("*.md"))
    front = secs[0].read_text(encoding="utf-8")
    title = re.search(r"^# (.+)$", front, re.M).group(1).strip()
    abstract_md = front.split("## Abstract", 1)[1].split("**Keywords:**")[0].strip()
    keywords = front.split("**Keywords:**", 1)[1].strip().replace(";", ",")
    body_md = "\n\n".join(s.read_text(encoding="utf-8").strip() for s in secs[1:])

    abstract = unsub_syms(pandoc(sub_syms(abstract_md)))
    tex = pandoc(prepare(body_md, keys))
    tex = floats(tex)
    tex = tex.replace("ZZCAPSTARTZZ", "").replace("ZZCAPENDZZ", "")
    tex = unsub_syms(tex)
    def path_tt(m):                                       # long paths: breakable at / _ - . (url package)
        c = m.group(1)
        if ("/" in c or "\\_" in c) and "\\ " not in c and "\\textasciitilde" not in c and len(c) > 12:
            return "\\nolinkurl{" + c.replace("\\_", "_").replace("\\{", "{").replace("\\}", "}") + "}"
        return "\\texttt{" + c.replace("\\ ", " ") + "}"          # commands: allow breaks at spaces
    tex = re.sub(r"\\texttt\{((?:\\[{}]|[^{}])*)\}", path_tt, tex)
    for bad in ("ZZ", "@A0"):
        if bad in tex:
            raise SystemExit(f"unresolved marker {bad!r} in LaTeX output")
    doc = (PREAMBLE.replace("%TITLE%", title).replace("%ABSTRACT%", abstract).replace("%KEYWORDS%", keywords)
           + tex + "\n\\bibliographystyle{ACM-Reference-Format}\n\\bibliography{paper}\n\\end{document}\n")
    LATEX.mkdir(exist_ok=True); PDF.mkdir(exist_ok=True)
    (LATEX / "paper.tex").write_text(doc, encoding="utf-8", newline="\n")
    bib = BIB.read_text(encoding="utf-8")
    bib = "\n".join(l for l in bib.splitlines() if not l.lstrip().startswith("%"))
    (LATEX / "paper.bib").write_text(bib, encoding="utf-8")
    nonascii = sorted({c for c in doc if ord(c) > 127} - set("–—’‘“”éíüìàèöäß"))
    if nonascii:
        print("WARNING: non-ASCII characters left:", nonascii)
    for cmd in (["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "paper.tex"], ["bibtex", "paper"],
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "paper.tex"],
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "paper.tex"]):
        r = subprocess.run(cmd, cwd=LATEX, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode and cmd[0] == "pdflatex":
            print(r.stdout[-3000:]); raise SystemExit(f"{cmd[0]} failed")
    shutil.copy(LATEX / "paper.pdf", PDF / "paper_acm.pdf")
    log = (LATEX / "paper.log").read_text(encoding="utf-8", errors="replace")
    print("pages:", re.search(r"Output written on paper.pdf \((\d+) pages", log).group(1),
          "| overfull boxes:", log.count("Overfull \\hbox"), "| undefined refs/cites:",
          len(re.findall(r"undefined", log)))


if __name__ == "__main__":
    main()
