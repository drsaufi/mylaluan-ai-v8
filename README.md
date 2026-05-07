# MyLaluan AI V8 — Product UX Polish

V8 focuses on a champion-level presentation experience, not new backend complexity.

## What improved in V8

- Answer-first incident summary at the top.
- Cleaner product-style layout with reduced text density.
- Focused rail corridor visual using expanded Klang Valley station reference.
- Visual 5-agent orchestration pipeline.
- Team task board with action status cards.
- Execution log to show end-to-end coordination.
- Advisory, staff instruction and Comms Agent outputs separated clearly.
- Explainability, data coverage and integration status moved into collapsible sections.
- Hybrid architecture retained: rules decide, LLM drafts, human approves.

## How to run

```cmd
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

## Demo flow

1. Click **Load Final Demo Scenario**.
2. Click **Run MyLaluan Agent**.
3. Show rail corridor, agent flow, task board and outputs.
4. Click **Simulate Situation Worsens**.
5. Show High/Critical escalation and updated coordination actions.

## Safe pitch wording

MyLaluan AI is a hybrid agentic disruption-response coordinator. Rules-based agents handle operational decisions such as impact analysis, severity, escalation and shuttle recommendation. The LLM-powered Comms Agent drafts grounded passenger advisories, staff instructions and operations briefs. If no API key is configured, approved template fallback keeps the demo stable.

## LLM setup

Copy `.env.example` to `.env` and add your key:

```text
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

Without an API key, the system remains functional in Template fallback mode.

## V8.1 Network Visual Upgrade

This version upgrades the rail visual from a straight corridor into a schematic operational network view:

- Main affected line remains readable as the central corridor.
- Interchange branches show alternative/connected services such as MRT Kajang, MRT Putrajaya, Monorail, KTM/ERL, and Ampang/Sri Petaling.
- Affected stations, transfer nodes, and operating segment are highlighted with a clear legend.
- The map is intentionally schematic, not geographically exact. It is designed for disruption response clarity, similar to how transit maps simplify geography for operational understanding.

Recommended pitch wording:

> The map is a focused operational schematic, not a full geographic map. It highlights the affected rail corridor and relevant interchange branches so operators can quickly see where the disruption is, which transfer points are impacted, and which alternative routes may remain available.


## V8.2 Layout Architecture Redesign

This version restructures the interface into paired operational workspaces:

1. Network map + incident insight panel
2. Agent orchestration + team task board
3. Comms output + execution / hybrid AI panels
4. Collapsible explainability and data-source details

The goal is to reduce dead space, lower cognitive load, and make the MVP feel more like a client-ready rail operations product instead of a word-heavy dashboard.
