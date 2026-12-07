"""Joint Capability Index over MCP tool descriptions and A2A Agent Card skills [DD5, reused from A032].

Implementation note (D038): lexical BM25 only (no dense embeddings). Rationale: no extra model on a
CPU-only machine, fully deterministic, and the index is built from the same neutral descriptions every
configuration sees. A032 combines BM25 with dense retrieval; this is a simplification, recorded as such.

Capability = one MCP server (sales, inventory, finance, knowledge). Ownership links:
tool -> MCP server; skill -> agent -> MCP server it uses.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

STOP = set("a an the of in on for to and or is are be by with what which how many much does do did its it this "
           "that from as at per under if so give their them they there than then".split())
# Light domain synonyms so that question words reach tool/skill vocabulary (fixed, a priori).
SYNONYMS = {"restock": ["reorder", "stock"], "afford": ["budget", "cost"], "profitable": ["margin"],
            "eur": ["currency", "convert"], "highest": ["top"], "bonus": ["policy", "region"],
            "approved": ["budget", "policy"], "review": ["policy", "margin"]}


def tokenize(text: str) -> list[str]:
    words = [w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP and len(w) > 2]
    out = []
    for w in words:
        out.append(w[:-1] if w.endswith("s") and len(w) > 4 else w)      # crude plural folding
        out += SYNONYMS.get(w, [])
    return out


@dataclass
class Entry:
    kind: str          # "tool" | "skill"
    name: str
    text: str
    capability: str    # MCP server name
    owner: str         # MCP server (tool) or agent name (skill)


@dataclass
class Hit:
    entry: Entry
    score: float


class CapabilityIndex:
    def __init__(self, entries: list[Entry], k1: float = 1.5, b: float = 0.75):
        self.entries, self.k1, self.b = entries, k1, b
        self.docs = [tokenize(e.name.replace("_", " ") + " " + e.text) for e in entries]
        self.avgdl = sum(map(len, self.docs)) / len(self.docs)
        df: dict[str, int] = {}
        for d in self.docs:
            for w in set(d):
                df[w] = df.get(w, 0) + 1
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def search(self, query: str, k: int = 8) -> list[Hit]:
        q = tokenize(query)
        scored = []
        for e, d in zip(self.entries, self.docs):
            tf: dict[str, int] = {}
            for w in d:
                tf[w] = tf.get(w, 0) + 1
            s = 0.0
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(d) / self.avgdl))
            if s > 0:
                scored.append(Hit(e, round(s, 4)))
        scored.sort(key=lambda h: (-h.score, h.entry.name))
        return scored[:k]


def build_index(tool_specs_by_server: dict[str, list[tuple[str, str]]], skills: dict[str, tuple[str, str]]) -> CapabilityIndex:
    """tool_specs_by_server: server -> [(tool name, description)]; skills: agent -> (server, skill description)."""
    entries = [Entry("tool", n, d, srv, srv) for srv, tools in tool_specs_by_server.items() for n, d in tools]
    entries += [Entry("skill", agent, desc, srv, agent) for agent, (srv, desc) in skills.items()]
    return CapabilityIndex(entries)
