---
argument-hint: <project-name> [technologies...] | <project-name> --from-todos <todos-file-path>
---

# Create Project (`create-project`)

**Purpose**: Setup new project using better-t-stack CLI with specified technologies or todos.md analysis
**Usage**:

- `claude /create-project [project-name] [technologies]`
- `claude /create-project [project-name] --from-todos [todos-file-path]`

## Workflow

### Phase 1: Input Analysis

1. **Check for todos mode**: If `--from-todos` flag present, analyze todos file
2. **Extract project name**: First argument or prompt if missing
3. **Parse input**: Either direct technologies or todos file analysis

**If using todos file**:

1. **Read todos file**: Parse markdown content
2. **Extract technologies**: Analyze tasks for tech stack requirements
3. **Map technologies**: Convert requirements to better-t-stack options

**Technology detection patterns**:

- React Native → native-nativewind
- NativeWind → native-nativewind
- Expo → native-nativewind
- Zustand → no direct mapping (state management)
- GitHub OAuth → better-auth
- WebSocket → backend requirement
- GitHub API → backend requirement
- tRPC → trpc (API)
- AI features → ai (examples)

### Phase 2: Requirements Validation

**STOP** → "Project setup details:

- **Project Name**: [name]
- **Input Source**: [direct args | todos analysis]
- **Detected Stack**: [parsed technologies]
- **Location**: [current directory]/[project-name]

Proceed with better-t-stack initialization?"

### Phase 3: Technology Mapping

1. **Map to CLI flags** (complete options):

**Frontend**: tanstack-router, react-router, tanstack-start, next, nuxt, native-nativewind, native-unistyles, svelte, solid, none
**Backend**: hono, express, fastify, elysia, convex, self, none
**Runtime**: bun, node, workers, none
**Database**: sqlite, postgres, mysql, mongodb, none
**ORM**: drizzle, prisma, mongoose, none
**Database Setup**: turso, neon, prisma-postgres, planetscale, mongodb-atlas, supabase, d1, docker, none
**API**: trpc, orpc, none
**Auth**: better-auth, clerk, none
**Payments**: polar, none
**Web Deploy**: wrangler, alchemy, none
**Server Deploy**: wrangler, alchemy, none
**Addons**: pwa, tauri, starlight, biome, husky, ruler, turborepo, fumadocs, ultracite, oxlint, none
**Examples**: todo, ai, none

2. **Build command**:

```bash
bun create better-t-stack@latest [project-name] --frontend [frontend] --backend [backend] --runtime [runtime] --api [api] --auth [auth] --payments [payments] --database [database] --orm [orm] --db-setup [db-setup] --web-deploy [web-deploy] --server-deploy [server-deploy] --package-manager bun --git --install --addons [addon1] [addon2] --examples [example1]
```

### Phase 4: Project Creation

**Command**: `bun create better-t-stack@latest [project-name] [flags]`
**Output**: Project scaffolding with configured stack

### Phase 5: Post-Setup

1. **Navigate to project**: `cd [project-name]`
2. **Verify installation**: Dependencies should already be installed due to `--install` flag
3. **Start database** (if using docker): `bun run db:start`
4. **Run migrations**: `bun run db:push` or `bun run db:migrate`
5. **Verify setup**: Run development server

**Quality gate**: Project initialization
**Command**: `bun run dev` or `bun run dev:web` (turborepo)
**Pass criteria**: Development server starts without errors
**Failure action**: Review CLI output and retry with corrected flags

### Phase 6: Report

**Format**: Summary table

```
| Component      | Technology     | Status |
|----------------|----------------|--------|
| Frontend       | [tech]         | ✅     |
| Backend        | [tech]         | ✅     |
| API            | [tech]         | ✅     |
| Auth           | [tech]         | ✅     |
| Database       | [tech]         | ✅     |
| ORM            | [tech]         | ✅     |
| Package Mgr    | bun            | ✅     |
| Monorepo       | [turborepo?]   | ✅     |
```

## Technology Keywords (Updated v3.2.9)

**Frontend**: tanstack-router, react-router, tanstack-start, next, nuxt, native-nativewind, native-unistyles, svelte, solid
**Backend**: hono, express, fastify, elysia, convex, self
**Runtime**: bun, node, workers (cloudflare workers)
**Database**: sqlite, postgres, mysql, mongodb
**ORM**: drizzle, prisma, mongoose
**Database Setup**: turso, neon, prisma-postgres, planetscale, mongodb-atlas, supabase, d1 (cloudflare-d1), docker
**API**: trpc, orpc
**Auth**: better-auth, clerk
**Payments**: polar
**Web Deploy**: wrangler, alchemy
**Server Deploy**: wrangler, alchemy
**Addons**: pwa, tauri, starlight, biome, husky, ruler, turborepo, fumadocs, ultracite, oxlint
**Examples**: todo, ai

## Default Configuration

When no options specified, use this recommended stack:

```bash
bun create better-t-stack@latest [project-name] --frontend next --backend hono --runtime bun --api trpc --auth better-auth --payments none --database postgres --orm prisma --db-setup docker --package-manager bun --git --web-deploy none --server-deploy none --install --addons turborepo ultracite --examples ai
```

## Examples

- `claude /create-project my-app native-nativewind hono postgres trpc better-auth`
- `claude /create-project dashboard --from-todos ./todos/todos.md`
- `claude /create-project api-service elysia bun sqlite drizzle turborepo`
- `claude /create-project fullstack` → uses default configuration

$ARGUMENTS
