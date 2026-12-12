# RAILMIND AI architecture

## Product boundary

RAILMIND AI is a portfolio demonstration of railway operations concepts. It is a sandbox for scenarios, visualization, and explanation. It is not connected to railway operations and must not provide control instructions or safety certification.

## System shape

~~~text
React + TypeScript national catalogue/dashboard and sign-in
                 |
            Bearer token / JSON
                 v
   FastAPI search/detail/export API boundary
                 |
     application services / use cases
       /      |       |       \
      v       v       v        v
 simulation disruptions analytics copilot
      |       |       |        |
      +-------+-------+--------+
                  |
       MySQL repository + accounts
                  |
      compressed public catalogue + 21-train simulation subset

Inspection pipeline: image input -> OpenCV preprocessing -> optional YOLO detector
                     -> inspection result -> persistence/analytics
~~~

The frontend calls the API; it does not connect directly to MySQL. Protected data routes resolve a short-lived bearer token to an active account in the database. Viewers can read; admins can submit bounded what-if inputs that run only in memory and manage roles. Domain modules remain usable from Python without an HTTP request. The API translates validated requests into service calls and returns typed response schemas.

## Module responsibilities

| Module | Responsibility | Main technology |
| --- | --- | --- |
| **api** | HTTP routes, protected national catalogue search/detail, full CSV export, account routes, status, and API documentation | FastAPI, Pydantic |
| **auth** | Argon2 password hashing, signed access tokens, role checks, bootstrap admin | pwdlib, PyJWT |
| **core** | Settings, logging, shared application configuration | Pydantic Settings |
| **schemas** | Validated request/response and domain data contracts | Pydantic |
| **persistence** | Accounts, timetable snapshot, train stops, database session, seed, migrations | MySQL, SQLAlchemy, MySQL Connector/Python, Alembic |
| **simulation** | Railway graph, train timetable, movement and event generation | NetworkX, SimPy |
| **disruptions** | Closures, speed restrictions, injected delays, propagation and scenario comparison | SimPy, NetworkX, Pandas |
| **inspection** | Image validation, preprocessing, detector interface and result normalization | OpenCV, optional Ultralytics YOLO |
| **copilot** | Read-only answers grounded in selected simulated runs and approved summaries | Deterministic tools first; optional model adapter later |
| **analytics** | Aggregations and dashboard-ready time series, route and station metrics | Pandas, NumPy |
| **frontend** | Sign-in/sign-up, national map and station/train search, role-aware tools, scenarios, charts, theme toggle | React, TypeScript, Vite |

## Data flow

1. A user selects a generated network and simulation scenario.
2. The API validates the request and invokes a simulation or disruption service.
3. The simulation emits timestamped events and scenario results for the selected active subset only.
4. The national catalogue is stored in MySQL. Paginated search and detail endpoints keep the dashboard responsive; the admin CSV export streams timetable stops. Custom what-if scenarios run in memory and do not modify public timetable records.
5. The copilot receives only a bounded scenario identifier and approved summary tools. It cannot issue arbitrary SQL, trigger actions, or access external systems.
6. For image inspection, the service validates an explicitly supplied public or synthetic image, runs the selected detector, and stores normalized findings with provenance.

## Key domain records

The full seed contains **Station**, **TrackSegment**, **TrainService**, and **TrainStop** records from the CC0 public snapshot. The `TrainService.is_active` flag keeps the selected simulation subset separate from the searchable national directory. Snapshot import date does not imply schedule validity. Speed, capacity, bidirectionality, and graph geometry remain illustrative. **User** records support local roles; public signups default to viewer.

- **Station** and **TrackSegment**: nodes and directed links in the modeled network.
- **TrainService** and **TrainStop**: public service identity and static scheduled stops with source links/date.
- **User**: email, display name, Argon2 password hash, role, and active state.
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
- Describe the national directory as the usable records in the downloaded source, not an exhaustive or current inventory of every Indian station/train.
- Do not label timetable-derived straight graph links as official track geometry or use them for travel or operational decisions.
- Treat vision findings as research/demo output, not a maintenance verdict.
- Make the copilot read-only and constrain it to selected synthetic runs and approved summaries.
- Keep secrets out of source control; **.env** is local-only.
- Never let public signup choose an elevated role; only admins manage account roles.
- Resolve current roles from the database on each API request so a role change takes effect immediately.
- Do not connect to CRIS internal systems or use CRIS code, documents, credentials, or datasets.

## Technology choices

Python is the primary language because the simulation, data handling, API, and vision pipeline can share one domain layer. FastAPI provides a typed HTTP boundary. MySQL is the planned durable store. NetworkX and SimPy cover graph topology and discrete-event behavior. Pandas and NumPy support analysis. OpenCV and YOLO are optional and deferred until the vision phase because model weights and accelerator dependencies can be large. React is a separate presentation layer and will be scaffolded after the backend contracts stabilize.
