# Estimation Engine Input

## Configuration

### Complexity Weights
- B (bespoke_code_surface): 3
- T (technology_surface): 2
- S (system_touch_points): 4
- A (acceptance_criteria_density): 1
- U (user_journey_impact): 2

### Size Thresholds
- XS: 0-19
- S: 20-39
- M: 40-59
- L: 60-79
- XL: 80+

### Max Size
- M (from config)

## Issues to Estimate
20 issues from decomposer output (ISS-001 through ISS-020)

## Estimation Model
RCS = (B × 3) + (T × 2) + (S × 4) + (A × 1) + (U × 2)

Where:
- B: Count of patterns (new module, create table, add endpoint, initialize service, migration)
- T: Count of distinct frameworks/libraries mentioned
- S: Count of distinct external systems (DB, APIs, services)
- A: Acceptance criteria density (0 for initial estimation)
- U: Count of unique user journey actors (user, admin, operator, etc.)

## Technology Surface Allowlist
- better-auth
- IndexedDB
- React
- TypeScript
- Drizzle
- SQLite
- TanStack Query
- Zustand
- shadcn/ui
- Tailwind CSS
