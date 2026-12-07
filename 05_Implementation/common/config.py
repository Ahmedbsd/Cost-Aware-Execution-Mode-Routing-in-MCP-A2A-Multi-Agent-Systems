"""Central paths and experiment settings. Every configuration reads from here (identical conditions)."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from hashlib import sha256
from pathlib import Path

IMPL_DIR = Path(__file__).resolve().parents[1]           # 05_Implementation/
PROJECT_DIR = IMPL_DIR.parent                             # MCP-A2A-Research/
EXP_DIR = PROJECT_DIR / "06_Experiments"
DATA_FILE = EXP_DIR / "dataset" / "data" / "northstar.json"
TASKS_DIR = EXP_DIR / "dataset" / "tasks"
RAW_RESULTS_DIR = EXP_DIR / "raw_results"

# MCP servers: name -> port (Streamable HTTP on localhost, protocol 2026-07-28)
MCP_SERVERS: dict[str, int] = {"sales": 8101, "inventory": 8102, "finance": 8103, "knowledge": 8104}
MCP_PROTOCOL_VERSION = "2026-07-28"


def mcp_url(name: str) -> str:
    return f"http://127.0.0.1:{MCP_SERVERS[name]}/mcp"


@dataclass(frozen=True)
class ExperimentSettings:
    """Frozen experimental conditions (experimental_design.md §2.4, §6). Same for all configurations."""
    provider: str = field(default_factory=lambda: os.environ.get("EXPERIMENT_PROVIDER", "ollama"))
    model_id: str = field(default_factory=lambda: os.environ.get("EXPERIMENT_MODEL_ID", "UNSET"))
    temperature: float = 0.0
    seed: int = 42
    max_output_tokens: int = 1024        # normal answers < 200 tokens; caps runaway generations (D039)
    thinking_budget: int = 0          # thinking disabled (experimental_design §2.4)
    num_ctx: int = 8192               # Ollama context window: set explicitly (the default would silently truncate)
    max_agent_steps: int = 12
    task_timeout_s: float = float(os.environ.get("TASK_TIMEOUT_S", "900"))   # NET time; 900 s for CPU-only local model (D039)
    raw_timeout_s: float = 3600.0       # hard guard on wall-clock time including waits
    repetitions: int = 5

    def fingerprint(self) -> str:
        return sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:12]


def load_dotenv(path: Path = IMPL_DIR / ".env") -> None:
    """Minimal .env loader (no external dependency). Does not override existing variables."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
