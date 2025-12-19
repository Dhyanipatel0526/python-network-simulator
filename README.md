# Python Network Simulator v3 (Dijkstra + Distance Vector + Live Dashboard)

This is a **live, runnable** Python project that simulates packet flow through a network topology.

## Features
- **Discrete-event** packet simulation (fast and deterministic)
- Nodes: **hosts** + **routers**
- Links: **bandwidth + latency + loss**
- Routing modes:
  - **Dijkstra (Link-State shortest path)**
  - **Distance Vector (DV)** (periodic updates + convergence events)
- **Link failures** mid-simulation (bring links up/down at specific times)
- **Live dashboard** (FastAPI) showing stats + streaming events

---

## 1) Setup
```bash
python3 -m venv .venv
source .venv/bin/activate      # macOS/Linux
# .venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

---

## 2) Run from CLI
### Dijkstra
```bash
python main.py -c configs/failure_demo.json --routing dijkstra
```

### Distance Vector
```bash
python main.py -c configs/failure_demo.json --routing dv
```

---

## 3) Run the Dashboard (Live UI)
```bash
uvicorn app.server:app --reload
```

Open:
- http://127.0.0.1:8000

Pick:
- config (baseline or failure demo)
- routing (Dijkstra or DV)
- duration
Then click **Run Simulation** to see live events and stats.

---

## 4) Edit topology + failures
Open `configs/failure_demo.json`

### Failure events format
```json
"failures": [
  {"t_ms": 6000, "a": "R1", "b": "R2", "up": false},
  {"t_ms": 11000, "a": "R1", "b": "R2", "up": true}
]
```

---

## Repo structure
```
python-network-simulator-v3/
├── main.py
├── netsim/
│   ├── __init__.py
│   ├── sim.py
│   ├── models.py
│   ├── utils.py
│   └── db.py
├── app/
│   ├── server.py
│   ├── templates/
│   │   └── index.html
│   └── static/
│       └── style.css
├── configs/
│   ├── sample_topology.json
│   └── failure_demo.json
├── scripts/
│   └── analyze_db.py
├── requirements.txt
└── README.md
```
