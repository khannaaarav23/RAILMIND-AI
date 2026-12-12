# Phase 6: analytics and bounded copilot

> **Updated by Phase 10:** Analytics compares the deterministic simulation against the 24 seeded schedule slices. Results are model outcomes, not actual punctuality. The fixed delay may propagate waiting through shared simulated capacity; closing the modeled bridge `SEG-RKMP-VGLJ` disconnects the RKMP node in the simplified study graph.

## Scope

Phase 6 adds dashboard-ready metrics over the existing seeded corridor, plus a read-only copilot prototype. Both use deterministic simulation and the two fixed disruption scenarios. They do not use live operating information, external systems, or confidential CRIS data.

## Analytics API

Open <http://127.0.0.1:8000/api/v1/analytics/demo> while the API and local database are running. The response includes:

- baseline service and event counts;
- average running time and signed/absolute schedule deviation;
- early, on-time, and late service counts, using a five-minute tolerance;
- event-type counts;
- baseline and disrupted metrics for the delay and blocked-segment scenarios;
- per-service impacts and scenario aggregates.

The analytics are derived on request; this phase does not persist metric snapshots. The seeded baseline currently arrives early under the simplified running-time assumptions, so the response reports early services rather than treating negative deviation as lateness.

## Copilot API

Open <http://127.0.0.1:8000/docs> or try a browser query such as <http://127.0.0.1:8000/api/v1/copilot/demo?question=Which%20service%20is%20most%20delayed>.

The endpoint supports a small set of question types:

- service and event counts;
- baseline early/on-time/late summary;
- the modeled delay injected into 20171 and any resulting propagated waits;
- the `SEG-RKMP-VGLJ` closure and its service impacts;
- public station/train lookup, network totals, and snapshot provenance.

Every answer includes evidence strings and a data-scope statement. Unsupported questions return `answered: false` and list the supported topics. Question length is limited to 200 characters.

This first version uses fixed rule-based question matching. It is not a language model and cannot issue database queries, read logs, or trigger actions. A future model adapter would need to remain grounded in these approved summaries.

## Safety and limits

- Published station names and schedule fields are a static public snapshot; results are modeled.
- The five-minute punctuality tolerance is a demo convention, not an industry standard.
- The movement model omits real signalling, dwell, acceleration, operating constraints, and safety rules.
- Neither API is suitable for railway operations or maintenance decisions.

## Verification

Run from PowerShell in the repository folder:

~~~powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check src tests migrations
.\.venv\Scripts\python.exe -m compileall -q src tests migrations
~~~
