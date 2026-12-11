# RAILMIND AI architecture

## Product boundary

RAILMIND AI is a portfolio demonstration of railway operations concepts. It is a sandbox for scenarios, visualization, and explanation. It is not connected to railway operations and must not provide control instructions or safety certification.

## System shape

~~~text
React + TypeScript dashboard (planned)
                 |
              HTTPS/JSON
                 v
        FastAPI API boundary
                 |
     application services / use cases
       /      |       |       \
      v       v       v        v
 simulation disruptions analytics copilot
      |       |       |        |
      +-------+-------+--------+
                  |
          MySQL repositories
                  |
      synthetic/public project data

Inspection pipeline: image input -> OpenCV preprocessing -> optional YOLO detector
                     -> inspection result -> persistence/analytics
~~~

The frontend calls the API; it does not connect directly to MySQL. Domain modules should remain usable from Python without an HTTP request. The API translates validated requests into service calls and returns typed response schemas.

## Module responsibilities

| Module | Responsibility | Main technology |
| --- | --- | --- |
| **api** | HTTP routes, dependency wiring, status and API documentation | FastAPI, Pydantic |
| **core** | Settings, logging, shared application configuration | Pydantic Settings |
| **schemas** | Validated request/response and domain data contracts | Pydantic |
| **persistence** | Database session, SQLAlchemy models, repeatable seed, migrations | MySQL, SQLAlchemy, MySQL Connector/Python, Alembic |
| **simulation** | Railway graph, train timetable, movement and event generation | NetworkX, SimPy |
| **disruptions** | Closures, speed restrictions, injected delays, propagation and scenario comparison | SimPy, NetworkX, Pandas |
| **inspection** | Image validation, preprocessing, detector interface and result normalization | OpenCV, optional Ultralytics YOLO |
| **copilot** | Read-only answers grounded in selected simulated runs and approved summaries | Deterministic tools first; optional model adapter later |
| **analytics** | Aggregations and dashboard-ready time series, route and station metrics | Pandas, NumPy |
| **frontend** | Scenario controls, network view, results, inspection samples and metrics | React, TypeScript, Vite |

## Data flow

1. A user selects a generated network and simulation scenario.
2. The API validates the request and invokes a simulation or disruption service.
3. The simulation emits timestamped events and scenario results.
4. Repositories store scenario metadata and results in MySQL; analytics turns them into dashboard series.
5. The copilot receives only a bounded scenario identifier and approved summary tools. It cannot issue arbitrary SQL, trigger actions, or access external systems.
6. For image inspection, the service validates an explicitly supplied public or synthetic image, runs the selected detector, and stores normalized findings with provenance.

## Key domain records

Phase 2 defines the first three records: **Station**, **TrackSegment**, and **TrainService**. The values in the seed set are fictional. Simulation scenarios, events, and inspection records remain planned.

- **Station** and **TrackSegment**: nodes and directed links in the modeled network.
- **TrainService**: a synthetic timetable and service identity.
- **Scenario**: baseline or disruption parameters and random seed.
- **SimulationEvent**: timestamped arrival, departure, delay, closure, or route outcome.
- **InspectionRun** and **Finding**: source provenance, model identifier, confidence, and image coordinates.
- **MetricSnapshot**: derived KPI values linked to a scenario and calculation version.

Store units explicitly (for example, seconds for durations and meters for segment length) and keep timestamps timezone-aware. Use stable synthetic identifiers in examples.

## Design constraints

- Keep simulation and disruption logic deterministic when a random seed is supplied.
- Represent the network with explicit direction and capacity assumptions; document simplifications.
- Persist source, license, retrieval date, and transformation notes for every public dataset.
- Keep raw data and model weights out of Git unless their license and size make inclusion appropriate.
- Treat vision findings as research/demo output, not a maintenance verdict.
- Make the copilot read-only and constrain it to selected synthetic runs and approved summaries.
- Keep secrets out of source control; **.env** is local-only.
- Do not connect to CRIS internal systems or use CRIS code, documents, credentials, or datasets.

## Technology choices

Python is the primary language because the simulation, data handling, API, and vision pipeline can share one domain layer. FastAPI provides a typed HTTP boundary. MySQL is the planned durable store. NetworkX and SimPy cover graph topology and discrete-event behavior. Pandas and NumPy support analysis. OpenCV and YOLO are optional and deferred until the vision phase because model weights and accelerator dependencies can be large. React is a separate presentation layer and will be scaffolded after the backend contracts stabilize.
