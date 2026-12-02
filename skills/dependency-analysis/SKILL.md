---
name: dependency-analysis
description: Trace explicit links and supported blockers; report cycles only on known edges.
---
# dependency-analysis
Read AGENTS.md and WORKFLOW.md at the installed revision. Trace explicit links and supported blockers; report cycles only on known edges. Return target and source pins, observations, limitations and next action. Do not mutate canonical sources or act outside the authorized Project Manager workspace.

## Practical procedure
Use explicit from/to edges only; preserve multiple sources and never invent a root or cycle.
