# AI Warehouse Exception Investigator

An enterprise-style local demo that shows how a multi-agent AI workflow can investigate warehouse execution exceptions with operational evidence instead of returning a generic single-call answer.

The application includes a FastAPI backend, SQLite operational database, deterministic mock agent mode, optional live CrewAI mode using OpenAI, and a polished Vue 3 control-tower frontend.

![AI Warehouse Exception Investigator dashboard](docs/images/app-dashboard.png)

> Screenshot captured from the local demo after several investigations had already been run, so the dashboard reflects an in-use operations state.

## Highlights

- Multi-agent investigation workflow with seven specialized warehouse operations agents.
- Deterministic `mock` mode that works without an OpenAI API key or API cost.
- Optional `live` mode using CrewAI and the OpenAI ChatGPT API.
- SQLAlchemy-backed SQLite operational database with seeded warehouse scenarios.
- Safe database tools for inventory, orders, tasks, rules, and movements.
- Agent-by-agent logs, evidence cards, confidence scores, root cause analysis, and corrective action plans.
- Enterprise-style Vue 3 dashboard with KPI cards, charts, queue filters, and reset/reseed admin controls.

## Quick Start

Run the backend:

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
python -m app.seed --reset
uvicorn app.main:app --reload --port 8000
```

Run the frontend in a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## Why Multi-Agent AI

Warehouse exceptions are rarely solved by one isolated clue. A short pick might involve inventory quantity, bin status, replenishment rules, open tasks, movement history, customer priority, and supervisor risk. This demo separates those concerns into specialist agents:

- Exception Intake Agent
- Inventory Investigation Agent
- Task Investigation Agent
- Warehouse Rule Agent
- Root Cause Agent
- Resolution Planner Agent
- Supervisor Summary Agent

Each agent produces a business-friendly log with evidence reviewed, conclusions, confidence, and recommended next steps.

## Why Better Than a Single LLM Call

A single LLM call can jump directly from symptoms to a generic recommendation. This app forces a structured workflow:

1. Load the selected exception.
2. Query safe operational tools backed by SQLAlchemy.
3. Review inventory, order, task, rule, and movement evidence.
4. Persist every agent log.
5. Produce a root cause and corrective action plan with supervisor visibility.

The UI makes the investigation explainable by showing the agent timeline, evidence, confidence, root cause, and recommended actions.

## Architecture

```text
Vue 3 + Vite + Tailwind + Chart.js
        |
        | Axios
        v
FastAPI REST API
        |
        +-- Exception, KPI, Admin routes
        +-- Investigation service
              |
              +-- Mock deterministic agent service
              +-- Live CrewAI orchestration
              |
              +-- Safe SQLAlchemy database tools
                    |
                    v
SQLite warehouse_demo.db
```

## Repository Layout

```text
.
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── services/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── seed.py
│   ├── data/warehouse_demo.db
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── api/
│   └── package.json
├── docs/images/app-dashboard.png
└── README.md
```

## Agent Workflow

```text
Exception selected
  -> Intake classification
  -> Inventory evidence review
  -> Task evidence review
  -> Rule validation
  -> Root cause investigation
  -> Resolution planning
  -> Supervisor summary
  -> Persist investigation, logs, evidence, actions
```

## Database Schema Overview

The SQLite schema includes:

- `warehouses`
- `products`
- `bins`
- `inventory`
- `orders`
- `order_items`
- `warehouse_tasks`
- `inventory_movements`
- `warehouse_rules`
- `exceptions`
- `investigations`
- `agent_logs`
- `recommended_actions`

## Seeded Scenarios

The seed script creates at least 1 warehouse, 25 products, 60 bins, 200 inventory records, 40 orders, 100 order items, 120 warehouse tasks, 150 inventory movements, 15 warehouse rules, and 10 open exceptions.

Key scenarios:

- `EXC-1001`: Short pick, empty forward bin, reserve stock available, no replenishment task.
- `EXC-1002`: Packing mismatch, ordered 10, picked 10, packed 8.
- `EXC-1003`: Inventory blocked in pick bin.
- `EXC-1004`: Wrong bin scan.
- `EXC-1005`: License plate mismatch.
- `EXC-1006`: Replenishment failure from blocked source bin.
- `EXC-1007`: Hazmat product stored in incompatible bin.
- `EXC-1008`: Expired lot pick attempt.
- `EXC-1009`: VIP order at risk within 60 minutes.
- `EXC-1010`: Damaged inventory pick attempt.

## Backend Setup

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
python -m app.seed --reset
uvicorn app.main:app --reload --port 8000
```

If your local `python3` already points to Python 3.11 or newer, it is fine to use `python3` instead of `python3.11`.

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open the Vite URL, usually `http://localhost:5173`.

## Environment Variables

Root `.env`:

```bash
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
AGENT_EXECUTION_MODE=mock
DATABASE_URL=sqlite:///./data/warehouse_demo.db
```

Frontend `.env`:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

## Run In Mock Mode

Mock mode does not call OpenAI and is the recommended local demo path.

```bash
AGENT_EXECUTION_MODE=mock
python -m app.seed --reset
uvicorn app.main:app --reload --port 8000
```

Mock mode reads seeded database records and returns deterministic agent outputs for each seeded scenario.

## Run In Live OpenAI Mode

```bash
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
AGENT_EXECUTION_MODE=live
uvicorn app.main:app --reload --port 8000
```

If `AGENT_EXECUTION_MODE=live` and `OPENAI_API_KEY` is missing, the backend returns a clear error.

## Reset And Reseed

CLI:

```bash
cd backend
python -m app.seed --reset
```

API:

```bash
curl -X POST http://localhost:8000/api/admin/reset-and-seed
```

Frontend:

Use the Database Admin page and confirm the reset modal.

## API Endpoints

- `GET /api/health`
- `GET /api/exceptions`
- `GET /api/exceptions/{exception_number}`
- `POST /api/investigations/run`
- `GET /api/investigations/{investigation_id}`
- `GET /api/investigations/by-exception/{exception_number}`
- `GET /api/kpis/summary`
- `POST /api/admin/reset-and-seed`

Run investigation request:

```json
{
  "exception_number": "EXC-1001"
}
```

## Demo Script

Demo 1:

1. Open `EXC-1001`.
2. Run investigation.
3. Show forward bin `FWD-A-01` has zero available quantity.
4. Show reserve bin `RSV-R-11` has 240 units.
5. Show no open replenishment task exists.
6. Show recommendation to create emergency replenishment, then reassign the pick task.

Demo 2:

1. Open `EXC-1002`.
2. Run investigation.
3. Show ordered quantity 10, picked quantity 10, packed quantity 8.
4. Show recommendation to check pack station inventory and repack 2 units or create a cycle count.

Demo 3:

1. Open `EXC-1007`.
2. Run investigation.
3. Show hazmat product stored in an incompatible bin.
4. Show storage rule violation.
5. Show recommendation to move inventory to `HAZ-H-01` and review putaway rules.

## Future Enhancements

- Add approval execution endpoints for recommended actions.
- Add WebSocket streaming for live agent progress.
- Add user roles for operator, supervisor, quality, and inventory control.
- Add exportable investigation reports.
- Add scenario authoring for custom demo data.
- Add background monitoring for new exceptions.
