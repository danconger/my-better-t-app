# Plan Linear Quick Reference Guide

## TL;DR

**What it does:** Transforms unstructured planning documents into validated Linear project plans through a 9-agent pipeline.

**Input:** Raw text (PRD, feature brief, task list)
**Output:** Linear project with issues, dependencies, estimates, and acceptance criteria

**Command:**
```bash
/plan-linear "Add MFA to admin console" --linear-project-id AUTH --dry-run
```

---

## Quick Start

### 1. Minimal Usage

```bash
# Dry run (no Linear mutation)
/plan-linear "Your feature description here" --dry-run

# Create in Linear
/plan-linear "Your feature description here" --linear-project-id YOUR-PROJECT
```

### 2. From File

```bash
/plan-linear ./docs/auth-prd.md --linear-project-id AUTH --dry-run
```

### 3. With Configuration

```bash
/plan-linear "Feature" --config ./my-config.json --estimate-style tshirt
```

---

## Agent Pipeline (9 Steps)

| # | Agent | Responsibility | Output |
|---|-------|---------------|--------|
| 1 | **Objective Definition** | Extract structured objective from raw text | `task_objective`, `requirements[]`, `open_questions[]` |
| 2 | **Issue Decomposer** | Break into atomic issues with dependencies | `issues[]` with provisional IDs |
| 3 | **Estimation Engine** | Calculate complexity scores and size buckets | `rcs`, `size` (XS/S/M/L/XL) |
| 4 | **Acceptance Criteria** | Add observable validation conditions | `acceptance_criteria[]` |
| 5 | **Hashing** | Compute structural hashes for integrity | `plan_hash`, `issue_hashes[]` |
| 6 | **Readiness** | Validate completeness and quality | `ready: true/false`, `findings[]` |
| 7 | **Issue Search** | Detect duplicates in existing projects | `duplicate_matches[]` |
| 8 | **Issue Writer** | Create Linear project and issues | `project_id`, `created_issue_ids[]` |
| 9 | **Dependency Linker** | Apply blocking edges between issues | `applied_edges[]` |

---

## Command Flags

### Essential Flags

```bash
--linear-project-id <ID>        # Target Linear project (required for mutation)
--dry-run                        # Preview plan without Linear mutation
--estimate-style <tshirt|none>   # Sizing method (default: tshirt)
--config <path>                  # Explicit config file path
```

### Advanced Flags

```bash
--diff <baseline.json>           # Compare against previous plan
--max-size <XS|S|M|L|XL>        # Maximum allowed issue size
--auto                           # Skip user confirmation prompts
--existing-project               # Enable duplicate detection
--duplicate-threshold <0.0-1.0>  # Semantic match confidence (default: 0.8)
```

---

## Exit Codes

| Code | Meaning | Common Causes | Fix |
|------|---------|--------------|-----|
| 0 | ✅ Success | Plan completed | N/A |
| 1 | ❌ Validation | Empty artifact, bad config | Check input and config files |
| 2 | ⚠️ Readiness | Incomplete plan, missing sections | Add requirements/criteria |
| 3 | 🔴 Mutation | Linear API failure | Check permissions, rate limits |
| 4 | 🚫 Integrity | Duplicate issues, hash conflicts | Review decomposition |

---

## Complexity Calculation (RCS)

**Formula:** `RCS = Σ(metric_value × weight)`

| Metric | Description | Weight | Example |
|--------|-------------|--------|---------|
| **B** | Bespoke code (new modules, endpoints) | 3 | "Add endpoint" = +3 |
| **T** | Technology surface (frameworks, libraries) | 2 | "React, Express" = +4 |
| **S** | System touchpoints (DBs, APIs, queues) | 4 | "PostgreSQL, Twilio" = +8 |
| **A** | Acceptance criteria count | 1 | 5 criteria = +5 |
| **U** | User journey impact (actors) | 2 | "admin, user" = +4 |

**Size Buckets:**
- XS: 0-19
- S: 20-39
- M: 40-59
- L: 60-79
- XL: 80+

---

## Workspace Structure

All intermediate artifacts stored in `.workspace/<cycle-slug>/`:

```
.workspace/mfa-authentication-admin/
├── linear-objective-definition-output.json      # Agent 1
├── linear-issue-decomposer-output.json          # Agent 2
├── linear-estimation-engine-output.json         # Agent 3
├── linear-acceptance-criteria-writer-output.json # Agent 4
├── linear-hashing-output.json                   # Agent 5
├── linear-readiness-output.json                 # Agent 6
├── cycle_plan_report.json                       # Final report
└── cycle_plan_report.md                         # Human-readable
```

---

## User Interaction Points

### 1. Clarification Loop

**When:** After Agent 1 (Objective Definition)

**What:** Answer open questions extracted from your artifact

**Example:**
```
❓ Open Questions:
  1. Do support analysts require MFA on first login?
  2. Is there an established SMS provider?

Provide clarifications or type 'proceed' to continue.
```

**Your Response:**
```
1. Yes, MFA mandatory after first login
2. Yes, Twilio in production

proceed
```

### 2. Readiness Approval

**When:** After Agent 6 (Readiness)

**What:** Approve plan for Linear mutation

**Example:**
```
✅ Plan Ready for Linear Mutation

📊 Summary:
  - Total Issues: 12
  - Avg Complexity: 42.5 RCS
  - Dependencies: 15 edges

Proceed with transfer to Linear? (y/n)
```

**Your Response:** `y` or `n`

---

## Common Workflows

### Workflow 1: Basic Feature Planning

```bash
# Step 1: Initial plan (dry run)
/plan-linear "Add user authentication with MFA" --dry-run

# Step 2: Review cycle_plan_report.json

# Step 3: Create in Linear
/plan-linear "Add user authentication with MFA" \
  --linear-project-id AUTH-PLATFORM
```

### Workflow 2: Iterative Planning with Diff

```bash
# Step 1: Baseline plan
/plan-linear "Basic auth feature" --dry-run > auth-v1.json

# Step 2: Updated plan with diff
/plan-linear "Auth feature with SSO support" \
  --diff auth-v1.json \
  --dry-run > auth-v2.json

# Step 3: Review changes
jq '.diff' auth-v2.json

# Step 4: Approve and create
/plan-linear "Auth feature with SSO support" \
  --linear-project-id AUTH-PLATFORM
```

### Workflow 3: Existing Project Enhancement

```bash
# Enable duplicate detection for existing project
/plan-linear "Add social login to auth system" \
  --linear-project-id AUTH-PLATFORM \
  --existing-project \
  --duplicate-threshold 0.85
```

---

## Quick Troubleshooting

### Problem: "Config not found"

```bash
# Check search paths
/plan-linear --help | grep config

# Create from template
cp template-config.json .claude/linear-plan.config.json

# Or specify explicitly
/plan-linear "..." --config ./my-config.json
```

### Problem: "Plan not ready" (Exit 2)

```bash
# Check what's missing
jq '.readiness.pending_steps' .workspace/*/cycle_plan_report.json

# Review blocking findings
jq '.readiness.blocking_findings' .workspace/*/cycle_plan_report.json

# Common fixes:
# - Add more specific requirements
# - Clarify acceptance criteria
# - Remove circular dependencies
```

### Problem: "Duplicate issues detected" (Exit 4)

```bash
# View duplicates
jq '.hashes.duplicates.structural_duplicates' .workspace/*/cycle_plan_report.json

# Typical cause: Similar issue titles
# Fix: Use more specific language in requirements
```

### Problem: "Linear API rate limit" (Exit 3)

```bash
# Check retry time
jq '.error.details.retry_after_seconds' cycle_plan_report.json

# Wait and retry
sleep 60
/plan-linear --resume .workspace/<cycle-slug>/
```

---

## Configuration Template

**Minimal `linear-plan.config.json`:**

```json
{
  "label_rules": {
    "type": ["feature", "bug", "chore"],
    "risk": ["high", "medium", "low"]
  },
  "thresholds": {
    "max_acceptance": 10,
    "max_size": "L",
    "XS": 0,
    "S": 20,
    "M": 40,
    "L": 60,
    "XL": 80
  },
  "complexity_weights": {
    "B": 3,
    "T": 2,
    "S": 4,
    "A": 1,
    "U": 2
  },
  "estimate_style": "tshirt",
  "glossary_terms": true
}
```

---

## Best Practices

### ✅ DO

1. **Write clear requirements** with imperative statements
2. **Document constraints** explicitly in your artifact
3. **Answer all open questions** during clarification
4. **Use dry run first** to preview plans
5. **Review readiness findings** before mutation
6. **Commit baselines** to version control for team collaboration

### ❌ DON'T

1. **Don't skip clarification** - ambiguity leads to poor decomposition
2. **Don't ignore oversize warnings** - split large issues
3. **Don't bypass readiness failures** - fix underlying problems
4. **Don't delete workspace** immediately - keep audit trail
5. **Don't rerun without changes** - hash conflicts may occur

---

## Useful JQ Queries

```bash
# Total issues by category
jq '.issues.totals' cycle_plan_report.json

# Issues over size L
jq '[.issues.items[] | select(.size == "XL" or .size == "L")]' cycle_plan_report.json

# Dependency graph
jq '[.issues.items[] | {id, deps}]' cycle_plan_report.json

# Readiness findings
jq '.readiness.findings' cycle_plan_report.json

# Created Linear URLs
jq '.mutation.created_issue_ids[] | .url' cycle_plan_report.json

# Skipped duplicates
jq '.mutation.skipped_issue_ids' cycle_plan_report.json
```

---

## Acceptance Criteria Guidelines

**Good Examples (Observable & Testable):**

✅ "User can enable MFA via SMS on account settings page"
✅ "Backup codes table contains exactly 10 unused codes after setup"
✅ "Login endpoint returns 401 when MFA token invalid"
✅ "SMS delivery confirmed within 30 seconds via webhook"

**Bad Examples (Vague or Subjective):**

❌ "Security is improved"
❌ "Users like the new flow"
❌ "Performance is good"
❌ "Code is maintainable"

---

## Integration Examples

### GitHub Actions

```yaml
name: Validate Plan
on: [pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run planning
        run: |
          /plan-linear "${{ github.event.pull_request.title }}" \
            --dry-run > plan.json

          READY=$(jq -r '.readiness.ready' plan.json)
          if [ "$READY" = "false" ]; then
            echo "Plan not ready"
            exit 1
          fi
```

### Pre-commit Hook

```bash
#!/bin/bash
# .git/hooks/pre-commit

if [ -f "docs/roadmap.md" ]; then
  /plan-linear docs/roadmap.md --dry-run > /tmp/plan-check.json
  READY=$(jq -r '.readiness.ready' /tmp/plan-check.json)

  if [ "$READY" = "false" ]; then
    echo "❌ Roadmap plan validation failed"
    jq '.readiness.findings' /tmp/plan-check.json
    exit 1
  fi
fi
```

---

## Diff Interpretation

### Scenario: New Issue Added

```json
{
  "diff": {
    "added": ["ISS-010"],
    "removed": [],
    "changed": []
  }
}
```

**Interpretation:** New work identified, safe to add

---

### Scenario: Issue Split

```json
{
  "diff": {
    "added": ["ISS-011", "ISS-012"],
    "removed": ["ISS-005"],
    "changed": [{"id": "ISS-004", "fields": ["deps"]}]
  }
}
```

**Interpretation:** Large issue ISS-005 split into ISS-011/012; ISS-004 dependencies updated

---

### Scenario: No Structural Changes

```json
{
  "diff": {
    "added": [],
    "removed": [],
    "changed": [],
    "plan_hash_before": "sha256:abc...",
    "plan_hash_after": "sha256:abc..."
  }
}
```

**Interpretation:** Only cosmetic changes (typos, formatting); safe to skip mutation

---

## Performance Tips

### Large Plans (>50 Issues)

```bash
# Split into phases
/plan-linear "Phase 1: Foundation" --dry-run
/plan-linear "Phase 2: Core Features" --dry-run
/plan-linear "Phase 3: Integration" --dry-run
```

### Iterative Updates

```bash
# Use diff mode to avoid full re-planning
/plan-linear "Updated requirements" \
  --diff baseline.json \
  --dry-run
```

### Batch Operations

```bash
# Reduce API calls for large projects
/plan-linear "Feature" \
  --max-batch-size 50 \
  --linear-project-id PROJ
```

---

## Support & Resources

### Documentation

- **Full Guide:** [plan-linear-workflow-explained.md](./plan-linear-workflow-explained.md)
- **Diagrams:** [plan-linear-workflow-diagram.md](./plan-linear-workflow-diagram.md)
- **Agent Specs:** `todos/linear-workflow/in-progress-items/`

### Debug Commands

```bash
# Check config resolution
/plan-linear --debug "test" --dry-run 2>&1 | grep config

# List available subagents
/plan-linear --list-subagents

# Inspect workspace artifacts
ls -la .workspace/<cycle-slug>/
```

---

## Cheat Sheet

| Task | Command |
|------|---------|
| Preview plan | `/plan-linear "Feature" --dry-run` |
| Create in Linear | `/plan-linear "Feature" --linear-project-id PROJ` |
| Compare plans | `/plan-linear "Feature" --diff baseline.json` |
| Use custom config | `/plan-linear "Feature" --config ./config.json` |
| Skip confirmation | `/plan-linear "Feature" --auto` |
| Detect duplicates | `/plan-linear "Feature" --existing-project` |
| From file | `/plan-linear ./docs/prd.md` |
| Check readiness | `jq '.readiness' cycle_plan_report.json` |
| View created issues | `jq '.mutation.created_issue_ids' cycle_plan_report.json` |
| Debug config | `/plan-linear --debug "test" --dry-run` |

---

**Last Updated:** 2025-10-24
**Version:** 1.0.0
