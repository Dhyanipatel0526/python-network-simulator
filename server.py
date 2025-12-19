from __future__ import annotations
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from pathlib import Path
import uuid
import threading
import json

from netsim.sim import Simulator

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parent

app = FastAPI(title="Network Simulator Dashboard")
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))

RUNS = {}  # run_id -> dict(sim=..., done=bool, cfg=...)

class RunReq(BaseModel):
    config_path: str = "configs/failure_demo.json"
    routing: str = "dijkstra"
    seed: int = 7
    until_ms: float | None = None

def load_cfg(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/run")
def run_sim(req: RunReq):
    run_id = str(uuid.uuid4())[:8]
    cfg_path = (ROOT_DIR / req.config_path).resolve()
    cfg = load_cfg(cfg_path)

    sim = Simulator.from_config(cfg_path, seed=req.seed, db_path=ROOT_DIR / f"sim_{run_id}.db", enable_db=False, routing=req.routing)
    sim.start()

    until_ms = req.until_ms if req.until_ms is not None else 15000.0
    RUNS[run_id] = {"sim": sim, "done": False, "cfg": cfg, "config_path": req.config_path}

    def worker():
        sim.run(float(until_ms))
        RUNS[run_id]["done"] = True

    threading.Thread(target=worker, daemon=True).start()
    return {"run_id": run_id}

@app.get("/api/status/{run_id}")
def status(run_id: str):
    if run_id not in RUNS:
        return JSONResponse({"error": "not found"}, status_code=404)
    sim = RUNS[run_id]["sim"]
    return {"done": RUNS[run_id]["done"], "t_ms": sim.t_ms, "stats": sim.stats, "routing": sim.routing}

@app.get("/api/events/{run_id}")
def events(run_id: str, since: int = 0, limit: int = 200):
    if run_id not in RUNS:
        return JSONResponse({"error": "not found"}, status_code=404)
    sim = RUNS[run_id]["sim"]
    ev = sim.events_mem
    since = max(0, int(since))
    limit = max(1, min(2000, int(limit)))
    chunk = ev[since:since+limit]
    return {"next": since + len(chunk), "events": chunk}

@app.get("/api/topology/{run_id}")
def topology(run_id: str):
    if run_id not in RUNS:
        return JSONResponse({"error": "not found"}, status_code=404)
    sim = RUNS[run_id]["sim"]
    cfg = RUNS[run_id]["cfg"]

    # Build node list + link list with live UP/DOWN state from sim.links
    nodes = []
    for n in cfg.get("nodes", []):
        nodes.append({"name": n["name"], "kind": n.get("kind", "router")})

    links = []
    for l in cfg.get("links", []):
        a, b = l["a"], l["b"]
        # live state
        try:
            link_obj = sim._link_obj(a, b)  # internal
            up = bool(link_obj.up)
        except Exception:
            up = True
        links.append({
            "a": a, "b": b,
            "bandwidth_mbps": float(l.get("bandwidth_mbps", 0)),
            "latency_ms": float(l.get("latency_ms", 0)),
            "loss": float(l.get("loss", 0)),
            "up": up
        })

    # positions: from cfg optional "pos": {"x":..., "y":...}, else auto circle layout
    pos = {}
    for n in cfg.get("nodes", []):
        if "pos" in n and isinstance(n["pos"], dict):
            pos[n["name"]] = {"x": float(n["pos"].get("x", 0)), "y": float(n["pos"].get("y", 0))}
    return {"nodes": nodes, "links": links, "pos": pos}
