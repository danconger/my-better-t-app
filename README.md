# my-better-t-app

This project was created with [Better-T-Stack](https://github.com/AmanVarshney01/create-better-t-stack), a modern TypeScript stack that combines Next.js, Hono, TRPC, and more.

## Features

- **TypeScript** - For type safety and improved developer experience
- **Next.js** - Full-stack React framework
- **TailwindCSS** - Utility-first CSS for rapid UI development
- **shadcn/ui** - Reusable UI components
- **Hono** - Lightweight, performant server framework
- **tRPC** - End-to-end type-safe APIs
- **Bun** - Runtime environment
- **Prisma** - TypeScript-first ORM
- **PostgreSQL** - Database engine
- **Authentication** - Better-Auth
- **Turborepo** - Optimized monorepo build system

## Getting Started

First, install the dependencies:

```bash
bun install
```
## Database Setup

This project uses PostgreSQL with Prisma.

1. Make sure you have a PostgreSQL database set up.
2. Update your `apps/server/.env` file with your PostgreSQL connection details.

3. Generate the Prisma client and push the schema:
```bash
bun db:push
```


Then, run the development server:

```bash
bun dev
```

Open [http://localhost:3001](http://localhost:3001) in your browser to see the web application.
The API is running at [http://localhost:3000](http://localhost:3000).







## Project Structure

```
my-better-t-app/
├── apps/
│   ├── web/         # Frontend application (Next.js)
│   └── server/      # Backend API (Hono, TRPC)
├── packages/
│   ├── api/         # API layer / business logic
│   ├── auth/        # Authentication configuration & logic
│   └── db/          # Database schema & queries
```

## Available Scripts

- `bun dev`: Start all applications in development mode
- `bun build`: Build all applications
- `bun dev:web`: Start only the web application
- `bun dev:server`: Start only the server
- `bun check-types`: Check TypeScript types across all apps
- `bun db:push`: Push schema changes to database
- `bun db:studio`: Open database studio UI

From the `ai-assisted-workflows` repo run to put these in your global claude config
```sh
./systems/claude-code/install.sh ~
```

and to put it in the root of this repo
```sh
./systems/claude-code/install.sh /path/to/this/repo
```

I scaffolded out this project with the /create-project command

then I ran this command
```sh
/linear-workflow:in-progress-items:plan-linear-new-format ./docs/prd.md --linear-project-id test-todo-app-project-590e62ba2ec8 --estimate-style tshirt
```
and that will create this "cycle" in the `.workspace` directory and it will run all the way through to creating tickets

to get a sense of what all happens in this flow you can read the `.claude/commands/linear-workflow/docs/workflow.md` that explains it.

you can also follow all the `-output.json` within that `.workspace` directory but ultimately it created a bunch of spec'd out tickets within [here](https://linear.app/enzo-health/project/todo-app-mvp-7ae04e5cc735/issues).

## Improvements needed
I need to pass context of the app and technologies used so it can actually come up with the right work to be done.