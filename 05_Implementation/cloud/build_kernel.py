"""Build a self-contained Kaggle script kernel from the current project snapshot.

usage: python cloud/build_kernel.py <stage: select|full> <out_dir> --models m1 [m2] [--reps 1 2 3] [--timeout 300] [--slug name]
The snapshot contains 05_Implementation (no .venv/.env/caches) and 06_Experiments/dataset only.
"""
import argparse, base64, io, json, zipfile
from pathlib import Path

IMPL = Path(__file__).resolve().parents[1]
PROJ = IMPL.parent
SKIP = {".venv", "__pycache__", ".pytest_cache", "cloud"}

ap = argparse.ArgumentParser()
ap.add_argument("stage", choices=["select", "full"])
ap.add_argument("out_dir")
ap.add_argument("--models", nargs="+", required=True)
ap.add_argument("--reps", nargs="+", type=int, default=[1, 2, 3])
ap.add_argument("--timeout", default="300")
ap.add_argument("--configs", nargs="+", default=["C1", "C2", "C2-H", "C3"])
ap.add_argument("--slug", required=True)
ap.add_argument("--user", required=True)
a = ap.parse_args()

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for root in (IMPL, PROJ / "06_Experiments" / "dataset"):
        for f in root.rglob("*"):
            rel = f.relative_to(PROJ)
            if f.is_file() and not SKIP & set(rel.parts) and f.name != ".env" and f.suffix != ".pyc":
                z.write(f, Path("MCP-A2A-Research") / rel)
    cal = PROJ / "06_Experiments" / "evaluation" / "c3_calibration.json"     # shared C3 calibration (D046)
    if cal.exists():
        z.write(cal, Path("MCP-A2A-Research") / cal.relative_to(PROJ))
src = (IMPL / "cloud" / "kernel_template.py").read_text(encoding="utf-8")
src = (src.replace("__STAGE__", a.stage).replace("__MODELS__", json.dumps(a.models))
          .replace("__REPS__", json.dumps(a.reps)).replace("__CONFIGS__", json.dumps(a.configs)).replace("__TIMEOUT__", a.timeout)
          .replace("__PAYLOAD__", base64.b64encode(buf.getvalue()).decode()))
out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
(out / "kernel.py").write_text(src, encoding="utf-8")
(out / "kernel-metadata.json").write_text(json.dumps({
    "id": f"{a.user}/{a.slug}", "title": a.slug, "code_file": "kernel.py", "language": "python",
    "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": []}, indent=1))
print(f"built {out} ({len(src) // 1024} KB)")
