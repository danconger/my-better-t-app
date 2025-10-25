# Agent Configuration

## Serena MCP Tools

**MANDATORY**: When searching for code symbols, references, or patterns, you MUST use Serena MCP tools instead of basic grep/glob operations.

### Available Tools

- `find_symbol`: Locate symbol definitions by name (functions, classes, variables, types)
- `find_referencing_symbols`: Find all references to a symbol
- `get_symbols_overview`: Get a comprehensive overview of symbols in the project
- `search_for_pattern`: Search for code patterns with semantic understanding

### Usage Priority

1. **Symbol searches**: Use `find_symbol` instead of Grep
2. **Finding references**: Use `find_referencing_symbols` instead of manual searches
3. **Project overview**: Use `get_symbols_overview` before making broad changes
4. **Pattern matching**: Use `search_for_pattern` for semantic code searches

### Examples

```bash
# Find a function definition
find_symbol name="handleSubmit"

# Find all references to a symbol
find_referencing_symbols name="UserService"

# Get project symbols overview
get_symbols_overview

# Search for a pattern
search_for_pattern pattern="async function.*fetch"
```

## Integration Notes

- Serena MCP server configured with `ide-assistant` context
- Project path: `/Users/danielconger/desktop/misc-code/ai-pm/my-better-t-app`
- Dashboard available at: `http://localhost:24282/dashboard/index.html`
