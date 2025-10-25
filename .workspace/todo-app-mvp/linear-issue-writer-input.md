# Linear Issue Writer Input

## Pre-flight Validation Status
❌ **FAILED** - Linear MCP tools not available

## Configuration
- **Mode**: issue_batch
- **Project ID**: test-todo-app-project-590e62ba2ec8
- **Existing Project**: false (test/new project)
- **Enable Duplicate Detection**: false (new project)
- **Issues to Create**: 20
- **Hash Footer**: true
- **Plan Version**: 3

## Required Tools Status
The following Linear MCP tools are required but not available:
- `mcp__Linear_list_teams` - ❌ Not available
- `mcp__Linear_get_project` - ❌ Not available
- `mcp__Linear_create_project` - ❌ Not available
- `mcp__Linear_create_issue` - ❌ Not available
- `mcp__Linear_update_issue` - ❌ Not available
- `mcp__Linear_list_issues` - ❌ Not available
- `mcp__Linear_cycle_create` - ❌ Not available

## Error Details
**Error Code**: TOOLS_UNAVAILABLE
**Message**: Linear MCP server not connected in current session

## Next Steps to Enable Linear Integration

### Option 1: Install Linear MCP Server
```bash
# Using the MCP installation command
/opl:integrations:mcp-install linear --auto
```

### Option 2: Manual Linear MCP Setup
1. Install Linear MCP server: `npm install -g @linear/mcp-server`
2. Configure in Claude Code settings
3. Add Linear API key to environment
4. Restart Claude Code

### Option 3: Use Linear CLI Directly
For manual issue creation, the cycle plan report can be exported and used with Linear's CLI or API directly.

## Issues Prepared for Creation (20 total)
All issues have been fully planned with:
- Provisional titles
- Task objectives
- Requirements lists
- Acceptance criteria (102 total)
- Size estimates (XS/S)
- RCS scores
- Dependencies
- Labels
- Hashes

The complete issue specifications are available in:
- `linear-issue-decomposer-output.json`
- `linear-acceptance-criteria-writer-output.json`
- `linear-estimation-engine-output.json`
- `cycle_plan_report.json`
