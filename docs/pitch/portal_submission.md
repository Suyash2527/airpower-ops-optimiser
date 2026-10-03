# SIH portal submission text (AirPower, SIH26250)

Field limits from the portal: title 100 characters, description 50000, abstract 10000.
All figures below are from `benchmarks/RESULTS.md` (20 seeded synthetic scenarios).

## Idea Title
AirPower: Explainable AI Decision Support for Planning and Retasking Air Operations

## Idea Template
Upload `docs/pitch/AirPower-SIH2026-Idea-Presentation.pdf` (about 0.7 MB, limit 10 MB).

## Technology Bucket
Software (theme: Transportation & Logistics). If the dropdown has no "Software" entry, pick the
closest of Artificial Intelligence / Smart Automation.

## YouTube Link (optional)
https://youtu.be/j8bn9qkBPLQ

## Abstract / Summary
Air-operations planners must give scarce aircraft, crews and weapon loads to prioritised missions under many constraints: airspace, weather, threats, crew duty limits and maintenance. The data sits in separate systems with no single live picture, so planning is slow, allocation is sub-optimal, and re-planning after a disruption (an aircraft goes unserviceable, weather closes a base, a new threat appears, a priority changes) is painful.

AirPower is an advisory, human-in-the-loop decision-support system. It (1) fuses multi-source data into one operating picture, with the source, age and conflicts of every record visible; (2) checks every constraint for every possible sortie; (3) computes an optimised plan with Google OR-Tools CP-SAT, with greedy and first-in-first-out baselines for comparison; (4) attaches a machine-readable reason code and a plain sentence to every assignment and rejection; and (5) when an event happens, finds the affected sorties and proposes ranked retasking options with a plan diff. Airborne sorties are frozen. A person approves every change, and every action is written to an append-only audit log. Nothing executes automatically, and the system contains no weapon-employment or targeting logic.

A working prototype is deployed and runs end to end: load a scenario, see the fused map and timeline, generate a plan, inject a disruption, compare ranked proposals, approve one, and read the audit log. On 20 seeded synthetic scenarios, the CP-SAT plan scored on average 8.0% higher priority-weighted coverage than the greedy baseline (better in 17 of 20, worse in none) and 29.9% higher than first-in-first-out planning. All 60 benchmark plans passed an independent validator with zero violations. The optimiser is time-bounded (20 s): 11 of 20 solves were proven optimal inside the limit, and a fallback plan is always labelled as such.

All data in the prototype is synthetic or open and is labelled so (the map outline, civil airfields and elevations are open data; bases, units, aircraft, missions, threats and weather are generated from a seed). Performance and risk figures are placeholders until service-approved data is available. The stack is open source and runs on a standard CPU, offline if required.

## Idea Description
### The problem
Planning and retasking air operations in a contested, rapidly changing environment means assigning aircraft, crews and weapon loads to prioritised missions under constraints. Information is spread over separate systems, so no one sees a single real-time picture. Planning is slow, allocation is sub-optimal, and every disruption forces a manual scramble to re-plan.

### The idea
AirPower is an AI-enabled, human-in-the-loop decision-support system. It proposes, and a human decides. Five steps run as one loop:

1. **Fuse.** One adapter per data source. Every record carries its provenance (source, time, trust, confidence). Stale records are flagged, conflicting reports are kept and shown, and a human can pin the value to trust.
2. **Check.** For each aircraft, loadout and mission, the system tests range, weapon stock, crew qualification and duty limits, airspace, weather minima and threat exposure. A blocked option records exactly why.
3. **Optimise.** A CP-SAT model maximises priority-weighted mission coverage while respecting every constraint. A greedy plan warms the start and also serves as a baseline, with a first-in-first-out planner for comparison. Solves are seeded, so the same seed gives the same result.
4. **Approve.** A generated plan is a draft. It becomes active only when a named person approves it, and the approval is audited.
5. **Retask.** When an event arrives (aircraft unserviceable, crew unavailable, weather closure, new threat, priority change), the system finds the sorties that no longer work, freezes the ones already airborne, and offers several repair variants (stability-first, coverage-first, risk-averse). Each shows a score breakdown and a sortie-level diff against the active plan. The planner approves or rejects.

### How it addresses the problem
- Data in silos becomes one fused picture, with the source and age of each fact shown.
- Slow, sub-optimal allocation becomes an optimised draft plan, with each choice explained.
- Painful re-planning becomes ranked options with a plan diff, in seconds of solver time rather than a manual rebuild.

### Innovation
- **Explainable by construction.** Every assignment, rejection and proposal has a reason code, a plain sentence and the next-best alternative.
- **Stability-aware retasking.** Airborne sorties are frozen, and variants pay a cost for every sortie they change, so plans do not churn.
- **Independent validator.** A separate checker re-verifies every plan against the rules; a plan it rejects is never stored or shown.
- **Honest measurement.** Every number in the product and the deck comes from a benchmark script that actually ran.

### Technology
Frontend: Next.js, React, TypeScript, Tailwind; the India map is drawn in SVG from open data (no tile server). Backend: Python, FastAPI, Pydantic, SQLModel (SQLite in development, PostgreSQL when deployed). Optimisation: Google OR-Tools CP-SAT, with shapely and pyproj for routes and zones. Quality: pytest suite and the independent plan validator. No special hardware.

### Results measured on the prototype
- 20 seeded synthetic scenarios, three planners each.
- Priority-weighted coverage: CP-SAT is on average 8.0% above greedy (better in 17 of 20 scenarios, worse in none) and 29.9% above first-in-first-out.
- 11 of 20 CP-SAT solves were proven optimal within the 20 s limit. The optimiser is bounded rather than fast, and we do not claim a risk advantage: its mean sortie risk (0.350) is slightly above greedy's (0.339).
- Zero validator violations in 60 plans.

### Feasibility, risks and rollout
The prototype runs end to end on a laptop CPU. The main risks are access to operational data (which is classified and fragmented), data quality, planner trust and model fidelity. Mitigations: on-premise, read-only adapters with role-based access; freshness and conflict flags with human pinning; reason codes, plan diffs and an audit trail; replacing placeholder figures with service-approved ones. Rollout: pilot in shadow mode beside today's process (months 0-3), live read-only feeds in two planning cells (4-9), command-wide use (10-18), then joint and HADR operations (year 2+). Pilot KPIs: time to first approved plan, re-plan latency, priority-weighted coverage, and the share of proposals accepted.

### Impact
Air-ops planners get one fused picture and an explained draft instead of manual collation. Duty controllers see a disruption as affected sorties and ranked options. Commanders see coverage by priority, risk and a full audit trail. Disaster-relief airlift (HADR, NDMA) can be allocated by priority and weather with the same engine. Crew duty and maintenance limits are enforced at plan time. Fewer wasted sorties also means less fuel burned.

### Safety and honesty
Advisory only: no code path executes a plan change, and there is no weapon-employment or targeting logic. All prototype data is synthetic or open and labelled as such.

### Links
- Live app: https://airpower-ops-optimiser.vercel.app/
- Demo video: https://youtu.be/j8bn9qkBPLQ
- Source code: https://github.com/Suyash2527/airpower-ops-optimiser
