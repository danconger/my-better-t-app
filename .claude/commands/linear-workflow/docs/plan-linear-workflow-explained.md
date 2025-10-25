# Plan Linear Workflow - Comprehensive Guide

## Executive Summary

The `plan-linear-new-format` command is a sophisticated multi-agent workflow system that transforms unstructured planning documents (PRDs, feature requests, technical specifications) into actionable Linear project plans. It uses a deterministic, quality-gated approach with specialized AI agents handling distinct responsibilities throughout the planning pipeline.

**Key Value Proposition:**
- **Input:** Raw planning text (e.g., "Add MFA to admin console")
- **Output:** Fully-structured Linear project with validated issues, dependencies, estimates, and acceptance criteria
- **Guarantee:** Deterministic, reproducible, and auditable planning process

---

## Architecture Overview

### Design Philosophy

The system follows these core principles:

1. **Single Responsibility Agents**: Each agent performs exactly one specialized task
2. **Deterministic Processing**: Same input always produces same output (via stable hashing)
3. **Quality Gates**: Multiple validation layers prevent poor plans from reaching Linear
4. **Traceability**: Every agent produces artifacts in `.workspace/<cycle_slug>/`
5. **User Control**: Multiple pause points for clarification and approval

### Agent Orchestration Model

```
Raw Input → Validation → Sequential Agent Pipeline → Quality Gates → Optional Mutation
```

Each agent:
- Receives structured JSON input
- Produces deterministic JSON output
- Writes artifacts to workspace for audit trail
- Has zero side effects (except final mutation agents)

---

## Complete Workflow Breakdown

### Phase 1: Initialization & Validation

#### Step 1: Workspace Preparation
**Action:** Create and validate workspace directory
```bash
mkdir -p .workspace && test -w .workspace
```

**Purpose:** Establish file system location for all intermediate artifacts

**Exit Conditions:**
- ✅ Success: Workspace created and writable
- ❌ Failure: Immediate exit if directory cannot be created

#### Step 2: Configuration Resolution
**Action:** Load and validate configuration in priority order:
1. Explicit `--config` flag path
2. Project config: `.claude/linear-plan.config.json`
3. User config: `$HOME/.claude/linear-plan.config.json`

**Computed Values:**
- `config_fingerprint`: SHA256 hash of resolved config (for change detection)
- `cycle_slug`: kebab-case version of task objective

**Configuration Schema:**
```json
{
  "label_rules": {
    "risk": ["high", "medium", "low"],
    "type": ["feature", "bug", "chore"]
  },
  "thresholds": {
    "max_acceptance": 10,
    "max_size": "L",
    "XS": 0, "S": 20, "M": 40, "L": 60, "XL": 80
  },
  "complexity_weights": {
    "B": 3,  // bespoke code surface
    "T": 2,  // technology surface
    "S": 4,  // system touchpoints
    "A": 1,  // acceptance criteria density
    "U": 2   // user journey impact
  },
  "glossary_terms": true,
  "estimate_style": "tshirt"
}
```

**Exit Conditions:**
- ✅ Success: Config loaded and validated
- ❌ Failure: Exit code 1 with `CONFIG_NOT_FOUND` error

#### Step 3: Artifact Acquisition
**Action:** Acquire planning input from one of three sources:
- Positional argument: `/plan-linear "Add user authentication"`
- Stdin pipe: `echo "..." | /plan-linear`
- File reference: `/plan-linear ./docs/auth-prd.md`

**Exit Conditions:**
- ✅ Success: Non-empty artifact acquired
- ❌ Failure: Exit with `EMPTY_ARTIFACT` error envelope

#### Step 4: Workspace Directory Creation
**Action:** Create cycle-specific workspace
```bash
CYCLE_DIR=.workspace/<cycle_slug>
mkdir -p $CYCLE_DIR
```

**Purpose:** Isolate all artifacts for this planning cycle

---

### Phase 2: Objective Definition & Clarification

#### Agent 1: `@agent-linear-objective-definition`

**Responsibility:** Extract structured objective information from unstructured text

**Input:**
```json
{
  "raw_artifact": "Raw planning text...",
  "config": { "glossary_terms": true }
}
```

**Processing Steps:**
1. Normalize whitespace (collapse multiple spaces)
2. Extract task objective (≤2 sentences, imperative focus)
3. Identify affected users (lowercase kebab-case: `admin-operators`)
4. Extract requirements (imperative statements: "must", "should", "users can")
5. Extract constraints (explicit "constraint", "limit", "assume" phrases)
6. Detect open questions (lines ending with '?')
7. Optional: Detect glossary terms (capitalized multi-word domain terms)

**Output Schema:**
```json
{
  "task_objective": "Deliver MFA authentication for privileged accounts",
  "purpose": "Reduce takeover risk without degrading login latency",
  "affected_users": ["admin-operators", "support-analysts"],
  "requirements": [
    "Require MFA for admin login",
    "Provide backup codes for recovery",
    "Support SMS and authenticator app factors"
  ],
  "constraints": ["No new database tables"],
  "assumptions": ["Cognito tenant available"],
  "glossary_terms": [{"term": "MFA", "definition": ""}],
  "open_questions": [
    "Do support analysts require MFA on first login?",
    "Is there an established SMS provider?"
  ],
  "raw_length": 1234,
  "normalization": {
    "hash_raw": "sha256:abc123...",
    "hash_normalized": "sha256:def456..."
  }
}
```

**Workspace Artifacts:**
- `linear-objective-definition-output.json`: Full structured output

**Determinism Guarantees:**
- Lexicographically sorted arrays (requirements, constraints, assumptions, affected_users)
- Open questions preserve source order
- SHA256 hashing of raw and normalized text

**Error Handling:**
```json
{
  "error": {
    "code": "EMPTY_ARTIFACT",
    "message": "Raw artifact empty or invalid"
  }
}
```
Maps to exit code 1 (validation failure)

#### Step 5: Clarification Loop (User Interaction Gate)

**Action:** Present extracted objective and collect user clarifications

**Display to User:**
1. Task Objective summary
2. Purpose and affected users
3. Extracted requirements and constraints
4. **Open Questions** requiring answers

**Example Interaction:**
```
📋 Task Objective: Deliver MFA authentication for privileged accounts

👥 Affected Users:
  - admin-operators
  - support-analysts

📝 Requirements:
  - Require MFA for admin login
  - Provide backup codes for recovery
  - Support SMS and authenticator app factors

⚠️  Constraints:
  - No new database tables

❓ Open Questions:
  1. Do support analysts require MFA on first login?
  2. Is there an established SMS provider?

Please provide clarifications or type 'proceed' to continue.
```

**User Input Captured:**
```json
{
  "clarifications": [
    {
      "question": "Do support analysts require MFA on first login?",
      "answer": "Yes, MFA mandatory after first login"
    },
    {
      "question": "Is there an established SMS provider?",
      "answer": "Yes, Twilio in production"
    }
  ]
}
```

**Purpose:**
- Resolve ambiguities before decomposition
- Ensure downstream agents operate on complete information
- Document stakeholder decisions

**Exit Conditions:**
- ✅ User types "proceed": Continue to planning loop
- ❌ `--auto` flag set: Skip interaction, proceed automatically

---

### Phase 3: Planning Loop (Sequential Agent Pipeline)

#### Agent 2: `@agent-linear-issue-decomposer`

**Responsibility:** Break down requirements into atomic, dependency-ordered issues

**Input:**
```json
{
  "requirements": ["Require MFA for admin login", "..."],
  "constraints": ["No new database tables"],
  "clarifications": [
    {"question": "...", "answer": "..."}
  ],
  "sequencing_principles": ["Foundation first", "Enable parallelization"],
  "max_depth": 3
}
```

**Decomposition Rules:**
1. **Atomicity**: One behavioral change or cohesive refactor per issue
2. **Size Control**: If issue needs >max_depth nested steps, split it
3. **Dependency Direction**: Dependencies only point backward (no forward edges)
4. **Constraint Respect**: Flag requirement conflicts in summaries

**Output Schema:**
```json
{
  "issues": [
    {
      "id": "ISS-001",
      "provisional_title": "Add feature flag service bootstrap",
      "category": "foundation|feature|risk|meta",
      "rationale": "Enables gradual rollout of X",
      "parent": null,
      "deps": [],
      "risk": null,
      "initial_sections": {
        "Task Objective": "Bootstrap feature flag service for MFA rollout",
        "Requirements": ["Initialize feature flag client", "..."]
      }
    },
    {
      "id": "ISS-002",
      "provisional_title": "Implement MFA login flow",
      "category": "feature",
      "rationale": "Core authentication security enhancement",
      "parent": null,
      "deps": ["ISS-001"],
      "risk": null,
      "initial_sections": {
        "Task Objective": "Add MFA verification to existing login flow",
        "Requirements": ["Prompt for second factor after password", "..."]
      }
    }
  ]
}
```

**Ordering Rules:**
1. Foundation issues first (alphabetical by provisional_title)
2. Feature issues grouped by originating requirement (alphabetical)
3. Risk/meta issues last

**ID Generation:**
- Sequential: `ISS-001`, `ISS-002`, ...
- Based on final sorted order
- Re-splitting retains unaffected IDs; new splits appended

**Workspace Artifacts:**
- `linear-issue-decomposer-input.md`: Input parameters for traceability
- `linear-issue-decomposer-summary.md`: Totals by category, root/leaf counts
- `linear-issue-decomposer-output.json`: Full issue graph

**Error Handling:**
```json
{
  "error": {
    "code": "NO_REQUIREMENTS",
    "message": "No requirements available for decomposition"
  }
}
```
Maps to exit code 2 (readiness failure)

**Prohibitions:**
- ❌ No acceptance criteria here (added by later agent)
- ❌ No estimation fields (added by later agent)
- ❌ No circular dependencies

---

#### Agent 3: `@agent-linear-estimation-engine` (Conditional)

**Trigger:** Only invoked if `ESTIMATE_STYLE=tshirt`

**Responsibility:** Compute relative complexity scores (RCS) and size buckets

**Input:**
```json
{
  "issues": [
    {"id": "ISS-001", "initial_sections": {...}}
  ],
  "complexity_weights": {"B": 3, "T": 2, "S": 4, "A": 1, "U": 2},
  "thresholds": {"XS": 0, "S": 20, "M": 40, "L": 60, "XL": 80}
}
```

**Complexity Calculation Model:**

**Score Formula:**
```
RCS = Σ(metric_value × weight)
```

**Metrics Explained:**

1. **B (Bespoke Code Surface)** [Weight: 3]
   - Pattern: `(new module|create table|add endpoint|initialize service|migration)`
   - Case-insensitive, dedupe identical line matches
   - Each distinct occurrence +1
   - Example: "Create new auth module" + "Add login endpoint" = 2

2. **T (Technology Surface)** [Weight: 2]
   - Count distinct framework/library/subsystem tokens from config allowlist
   - Example: ["React", "Express", "Redis"] = 3
   - Repeats counted once

3. **S (System Touchpoints)** [Weight: 4]
   - Count distinct external systems (DB names, queues, third-party APIs)
   - Example: "PostgreSQL auth_db" + "Twilio SMS API" = 2
   - Highest weight (architectural impact)

4. **A (Acceptance Criteria Density)** [Weight: 1]
   - If AC already present (re-run scenario): count criteria
   - Else: 0 (never infer future criteria)

5. **U (User Journey Impact)** [Weight: 2]
   - Pattern: `(user|admin|operator|customer|developer)`
   - Count unique actor types in rationale/context
   - Example: "admin can configure" + "user can login" = 2

**Metric Normalization:**
- Clamp each raw metric to 0..50 (prevent pathological inflation)
- Apply weights exactly; missing weight → treat as 0

**Size Mapping Algorithm:**
```python
def map_size(score, thresholds):
    if score >= thresholds["XL"]:
        return "XL"
    elif score >= thresholds["L"]:
        return "L"
    elif score >= thresholds["M"]:
        return "M"
    elif score >= thresholds["S"]:
        return "S"
    else:
        return "XS"
```

**Oversize Flagging:**
```
IF score >= XL threshold
AND max_depth not reached upstream
AND issue not already split target
THEN oversize_flag = true
```

**Output Schema:**
```json
{
  "issues": [
    {
      "id": "ISS-001",
      "rcs": 37,
      "size": "M",
      "oversize_flag": false
    },
    {
      "id": "ISS-002",
      "rcs": 82,
      "size": "XL",
      "oversize_flag": true
    }
  ]
}
```

**Example Calculation:**
```
Issue: "Implement MFA login flow with Twilio integration"

B (Bespoke): "Add endpoint" + "Initialize service" = 2 × 3 = 6
T (Tech): "Twilio SDK" + "JWT library" = 2 × 2 = 4
S (Systems): "Twilio API" + "auth_db" = 2 × 4 = 8
A (AC): Not yet present = 0 × 1 = 0
U (Users): "admin" + "user" = 2 × 2 = 4

RCS = 6 + 4 + 8 + 0 + 4 = 22
Size = "S" (score 22 >= threshold 20, < threshold 40)
```

**Determinism Guarantees:**
- Issues sorted by ID ascending before processing
- All counting strictly regex-based (no randomness)
- Tokenization uses lowercase + split on `[^a-z0-9_]+`

**Workspace Artifacts:**
- `linear-estimation-engine-output.json`: RCS scores and size buckets

**Error Handling:**
```json
{
  "error": {
    "code": "NO_ISSUES",
    "message": "No issues provided for estimation"
  }
}
```
Maps to exit code 2 (readiness failure)

---

#### Agent 4: `@agent-linear-acceptance-criteria-writer`

**Responsibility:** Enrich issues with observable, testable validation criteria

**Input:**
```json
{
  "issues": [
    {
      "id": "ISS-001",
      "provisional_title": "Implement MFA login flow",
      "initial_sections": {...},
      "category": "feature"
    }
  ],
  "glossary_terms": [{"term": "MFA", "definition": "..."}],
  "project_objectives": ["Strengthen account security"],
  "style": "concise|detailed"
}
```

**Acceptance Criteria Rules:**
1. **Quantity**: 3-7 criteria per issue (foundation: 2-5 if limited scope)
2. **Quality**: Each criterion must be:
   - **Observable**: Can be verified by inspection
   - **Testable**: Clear pass/fail condition
   - **Binary**: No subjective interpretation
3. **Integration**: Reflect clarifications and constraints verbatim
4. **Blockers**: Note outstanding questions if they prevent verifiable criteria

**Output Schema:**
```json
{
  "issues": [
    {
      "id": "ISS-001",
      "acceptance_criteria": [
        "User can enable MFA via SMS on account settings page",
        "Backup codes generated and displayed once during MFA setup",
        "MFA verification required for all admin role logins",
        "SMS delivery confirmed within 30 seconds",
        "User can disable MFA with current password verification"
      ]
    }
  ]
}
```

**Formatting Rules:**
- ❌ Do NOT sort lexicographically (preserve logical test flow)
- ✅ Maximum 120 chars per criterion (split if longer)
- ✅ Use "When X, Y is persisted" or "User can Z" patterns

**Example - Good vs Bad Criteria:**

**❌ Bad (Not Observable):**
- "Security is improved"
- "User experience is better"
- "Code is maintainable"

**✅ Good (Observable & Testable):**
- "Login endpoint returns 401 when MFA token invalid"
- "SMS message contains 6-digit numeric code"
- "Backup codes table has 10 rows per user after setup"

**Workspace Artifacts:**
- `linear-acceptance-criteria-writer-output.json`: Enriched issues

**Error Handling:**
```json
{
  "error": {
    "code": "NO_ISSUES",
    "message": "No issues available for acceptance criteria enrichment"
  }
}
```
Maps to exit code 2 (readiness failure)

**Prohibitions:**
- ❌ No speculative database schema creation
- ❌ No references to tools not present in context
- ❌ Never call Bash or read directories as files

---

#### Agent 5: `@agent-linear-hashing`

**Responsibility:** Compute structural hashes for integrity and change detection

**Input:**
```json
{
  "mode": "compute|verify|diff",
  "config_fingerprint": "sha256:abc123...",
  "state": {
    "objective": {...},
    "issues": [...]
  },
  "options": {
    "include_issue_hashes": true,
    "issue_hash_fields": [
      "id", "provisional_title", "category", "deps",
      "size", "rcs", "acceptance_criteria"
    ]
  }
}
```

**Hash Computation Algorithm:**

**Step 1: Normalize Whitespace**
```python
normalized = re.sub(r'\s+', ' ', artifact_raw).strip()
```

**Step 2: Sort Set-Like Arrays**
```python
# Lexicographically sort:
- deps
- glossary_terms
- labels
- assumptions
- open_questions
```

**Step 3: Sort Issues**
```python
issues.sort(key=lambda x: (x['provisional_title'], x['id']))
```

**Step 4: Compute Issue Hashes**
```python
def hash_issue(issue, fields):
    # Pick only specified fields in order
    canonical = {k: issue[k] for k in fields if k in issue}
    json_str = json.dumps(canonical, sort_keys=True)
    return hashlib.sha256(json_str.encode()).hexdigest()
```

**Step 5: Compute Plan Hash**
```python
def hash_plan(issue_hashes, config_fingerprint):
    sorted_hashes = sorted(issue_hashes)
    combined = ''.join(sorted_hashes) + config_fingerprint
    return hashlib.sha256(combined.encode()).hexdigest()
```

**Output (Compute Mode):**
```json
{
  "hashes": {
    "artifact_raw": "sha256:abc123...",
    "artifact_normalized": "sha256:def456...",
    "config_fingerprint": "sha256:ghi789...",
    "plan": "sha256:jkl012...",
    "issues": [
      {"id": "ISS-001", "hash": "sha256:mno345..."},
      {"id": "ISS-002", "hash": "sha256:pqr678..."}
    ]
  },
  "duplicates": {
    "issue_id_conflicts": [],
    "structural_duplicates": [
      {
        "hash": "sha256:stu901...",
        "ids": ["ISS-004", "ISS-011"]
      }
    ]
  },
  "errors": [],
  "warnings": []
}
```

**Duplicate Detection:**

**Issue ID Conflicts:**
- Same ID used for different issues (rare, indicates decomposer bug)

**Structural Duplicates:**
- Different IDs, identical hash (indicates redundant issues)
- Example: "Add login validation" vs "Implement login validation"

**Output (Diff Mode):**
```json
{
  "added": ["ISS-010"],
  "removed": ["ISS-002"],
  "changed": [
    {
      "id": "ISS-005",
      "fields": ["size", "deps"],
      "changes": {
        "size": {"from": "M", "to": "L"},
        "deps": {"from": [], "to": ["ISS-010"]}
      }
    }
  ],
  "plan_hash_before": "sha256:abc123...",
  "plan_hash_after": "sha256:def456...",
  "reordered_only": ["ISS-003"]
}
```

**Diff Interpretation Examples:**

**Scenario 1: Issue Splitting**
```json
{
  "removed": ["ISS-002"],
  "added": ["ISS-005", "ISS-006"],
  "changed": [
    {"id": "ISS-001", "fields": ["deps"]}
  ]
}
```
→ Large issue ISS-002 split into smaller ISS-005/006

**Scenario 2: No Structural Changes**
```json
{
  "added": [], "removed": [], "changed": [],
  "plan_hash_before": "sha256:abc...",
  "plan_hash_after": "sha256:abc..."
}
```
→ Only cosmetic changes (typos, formatting)

**Critical Behavior:**
- Any `errors` array non-empty → **immediate abort** with exit code 4

**Workspace Artifacts:**
- `linear-hashing-output.json`: Hash registry and duplicate report

**Error Codes:**
- `SCHEMA_VIOLATION`: Malformed input structure
- `DUPLICATE_ISSUE_ID`: Conflicting issue identifiers
- `DUPLICATE_ISSUE_HASH`: Structural duplicates detected
- `HASH_MISMATCH`: Hash verification failed (verify mode)

All errors map to exit code 4 (structural integrity violations)

---

### Phase 4: Quality Gates

#### Agent 6: `@agent-linear-readiness`

**Responsibility:** Final validation before Linear mutation approval

**Input:**
```json
{
  "issues": [
    {
      "id": "ISS-001",
      "size": "M",
      "rcs": 5,
      "category": "feature",
      "deps": [],
      "oversize_flag": false,
      "requirements": ["..."],
      "acceptance_criteria": ["..."]
    }
  ],
  "objective": {...},
  "label_rules": {"risk": ["high", "medium", "low"]},
  "thresholds": {
    "max_acceptance": 10,
    "max_size": "L"
  },
  "enforce_sections": true,
  "glossary_terms": [{"term": "RCS"}],
  "hashes": {...}
}
```

**Validation Checks:**

**1. Structural Completeness**
```python
for issue in issues:
    assert issue.has('size')
    assert issue.has('rcs')
    assert issue.has('requirements')
    assert issue.has('acceptance_criteria')
```
→ Missing → Error: `MISSING_SECTION`

**2. Section Enforcement** (if `enforce_sections=true`)
```python
required_sections = ["Task Objective", "Requirements", "Acceptance Criteria"]
for issue in issues:
    for section in required_sections:
        if section not in issue:
            findings.append({
                "severity": "error",
                "code": "MISSING_SECTION",
                "message": f"Issue {issue.id} missing {section}",
                "issue_id": issue.id
            })
```

**3. Oversize Detection**
```python
if issue.size > thresholds.max_size:
    if policy == "advisory":
        findings.append({"severity": "warning", "code": "SPLIT_SUGGESTED"})
        readiness.requires_split = True
    elif policy == "strict":
        findings.append({"severity": "error", "code": "UNJUSTIFIED_XL"})
```

**4. Dependency Integrity**
```python
for issue in issues:
    # No self-reference
    if issue.id in issue.deps:
        findings.append({"severity": "error", "code": "SELF_DEP"})

    # All deps resolve
    for dep_id in issue.deps:
        if dep_id not in all_issue_ids:
            findings.append({"severity": "error", "code": "UNKNOWN_DEP"})

    # Cycle detection
    if has_cycle(issue, issues):
        findings.append({"severity": "error", "code": "CYCLE_DETECTED"})
```

**5. Acceptance Criteria Cardinality**
```python
if len(issue.acceptance_criteria) > thresholds.max_acceptance:
    findings.append({
        "severity": "warning",
        "code": "EXCESS_CRITERIA",
        "message": f"Issue {issue.id} has {len(issue.ac)} criteria (max {threshold})"
    })
```

**6. Glossary Term Usage**
```python
for term in glossary_terms:
    if not appears_in_any_issue(term, issues):
        findings.append({
            "severity": "warning",
            "code": "UNUSED_GLOSSARY",
            "message": f"Term '{term}' not used in any issue"
        })
```

**Readiness Derivation:**
```python
ready = (
    len(issues) >= 1
    and no_error_severity_findings()
    and all_mandatory_fields_populated()
    and hashes.plan is not None
)

if not ready:
    pending_steps = get_missing_enrichment_categories()
```

**Output Schema:**
```json
{
  "findings": [
    {
      "severity": "error|warning",
      "code": "MISSING_SECTION",
      "message": "Issue ISS-002 missing Acceptance Criteria",
      "issue_id": "ISS-002"
    }
  ],
  "label_assignments": [
    {
      "issue_id": "ISS-001",
      "labels": ["type:feature", "planning:linear", "risk:medium"]
    }
  ],
  "dependency_suggestions": [
    {
      "from": "ISS-010",
      "to": "ISS-004",
      "reason": "Shared subsystem initialization"
    }
  ],
  "readiness": {
    "ready": false,
    "pending_steps": ["acceptance_criteria"],
    "advisories": ["Consider splitting oversized issues"],
    "requires_split": false,
    "plan_hash": "sha256:abc123...",
    "timestamp": "2025-10-24T15:30:00Z"
  }
}
```

**Severity Codes:**

**Errors (Block Readiness):**
- `MISSING_SECTION`: Required section absent
- `UNKNOWN_DEP`: Dependency target doesn't exist
- `SELF_DEP`: Issue depends on itself
- `UNJUSTIFIED_XL`: Oversized issue without justification
- `CYCLE_DETECTED`: Circular dependency found

**Warnings (Advisory Only):**
- `EXCESS_CRITERIA`: Too many acceptance criteria
- `UNUSED_GLOSSARY`: Glossary term not referenced
- `NAMING_INCONSISTENCY`: Title naming pattern mismatch
- `SPLIT_SUGGESTED`: Issue size suggests splitting

**Readiness Decision Tree:**
```
IF ready = false:
    EXIT with code 2 (readiness failure)
    EMIT pending_steps
ELSE:
    PRESENT to user:
        "Plan formed and readiness check successful"
        "Proceed with transfer to Linear? (y/n)"
    WAIT for approval (unless AUTO_MODE)
```

**Workspace Artifacts:**
- `linear-readiness-output.json`: Findings and readiness assessment

**Prohibitions:**
- ❌ Never mutate issues
- ❌ Never recompute hashes (trust upstream)
- ❌ Never downgrade errors to warnings

---

### Phase 5: Optional Mutation (If Approved & Not Dry Run)

#### Agent 7: `@agent-linear-issue-search` (Per Issue)

**Responsibility:** Detect duplicate issues in existing Linear projects

**Trigger:** Only for existing projects (`existing_project=true`)

**Input:**
```json
{
  "query": "Product Search SQL Injection Prevention",
  "project_id": "PROJ-123",
  "team_id": "TEAM-456",
  "search_mode": "both",
  "confidence_threshold": 0.8,
  "context": {
    "technical_terms": ["SQLi", "injection", "sanitization"],
    "components": ["product search", "query parameters"],
    "features": ["security", "validation"]
  }
}
```

**Search Algorithm:**

**Phase 1: Exact Symbol Matching**
```python
def exact_match_score(issue, query):
    score = 0.0

    # Title matching (case-insensitive)
    if normalize(issue.title) == normalize(query):
        score += 0.5

    # Technical term overlap
    term_overlap = len(set(issue.terms) & set(query_terms))
    score += (term_overlap / len(query_terms)) * 0.3

    # Component matching
    component_overlap = len(set(issue.components) & set(query_components))
    score += (component_overlap / len(query_components)) * 0.2

    return score
```

**Phase 2: Semantic Matching**
```python
def semantic_match_score(issue, query):
    # Analyze intent and purpose equivalence
    intent_similarity = compare_intent(issue.description, query)

    # Technical domain similarity
    domain_similarity = compare_domain(issue.labels, query_context)

    # Feature overlap assessment
    feature_overlap = jaccard_similarity(issue.features, query_features)

    return (intent_similarity * 0.4 +
            domain_similarity * 0.3 +
            feature_overlap * 0.3)
```

**Phase 3: Confidence Scoring**
```python
final_confidence = (exact_match_score * 0.6) + (semantic_match_score * 0.4)
```

**Confidence Thresholds:**
- **0.9-1.0 (Exact Match)**: Identical titles, same technical terms
- **0.8-0.9 (High Match)**: Strong semantic similarity, same domain
- **0.6-0.8 (Medium Match)**: Partial feature overlap
- **<0.6 (Low Match)**: Minimal similarity

**Output:**
```json
{
  "matches": [
    {
      "issue_id": "SOL-30",
      "title": "Product Search SQL Injection Prevention",
      "confidence": 0.95,
      "match_type": "exact_title",
      "reasoning": "Exact match on core functionality and technical terms",
      "shared_terms": ["SQL injection", "product search", "sanitization"],
      "overlap_assessment": {
        "technical_domain": 1.0,
        "components": 1.0,
        "features": 0.9
      }
    }
  ],
  "total_matches": 1,
  "high_confidence_duplicates": ["SOL-30"],
  "medium_confidence_duplicates": [],
  "search_metadata": {
    "total_issues_searched": 45,
    "search_mode": "both",
    "confidence_threshold": 0.8,
    "processing_time_ms": 234
  }
}
```

**Duplicate Prevention Logic:**
```python
if confidence > 0.9:
    action = "SKIP_CREATION"  # Use existing issue
elif confidence >= 0.8:
    action = "FLAG_REVIEW"  # Manual review required
else:
    action = "PROCEED"  # Safe to create
```

**Error Codes:**
- `RATE_LIMIT`: Linear API rate limit exceeded
- `PERMISSION_DENIED`: Insufficient permissions
- `NOT_FOUND_PROJECT`: Project doesn't exist
- `SEARCH_FAILED`: Generic search failure

---

#### Agent 8: `@agent-linear-issue-writer`

**Responsibility:** Create Linear project and batch create issues

**Modes:**
1. `project_init_if_absent`: Initialize project/cycle
2. `issue_batch`: Create issues with metadata

**Input (Project Init):**
```json
{
  "mode": "project_init_if_absent",
  "project_name": "Auth Q4 2025",
  "project_description": "Authentication security enhancements",
  "existing_project": false,
  "cycle_name": "Sprint 1",
  "artifact_hash": "sha256:abc123..."
}
```

**Project vs Cycle Detection:**
```python
def detect_time_boxed(name):
    patterns = [
        r'sprint', r'iteration',
        r'Q[1-4]', r'20\d{2}',
        r'week \d+', r'phase \d+'
    ]
    return any(re.search(p, name, re.I) for p in patterns)

if detect_time_boxed(project_name):
    # Extract permanent project name
    permanent_name = extract_base_name(project_name)
    # Create/find permanent project
    # Create cycle within project
else:
    # Create standalone project
```

**Example:**
```
Input: "Juice Shop Security Hardening Sprint 1"
Permanent Project: "Juice Shop"
Cycle: "Security Hardening Sprint 1"
```

**Input (Issue Batch):**
```json
{
  "mode": "issue_batch",
  "project_id": "PROJ-123",
  "cycle_id": "CYCLE-456",
  "existing_project": true,
  "enable_duplicate_detection": true,
  "duplicate_detection_threshold": 0.8,
  "artifact_hash": "sha256:abc123...",
  "issues": [
    {
      "provisional_id": "ISS-001",
      "title": "Implement MFA login flow",
      "body_sections": {
        "Task Objective": "Add MFA verification to login",
        "Requirements": ["Prompt for second factor", "..."],
        "Acceptance Criteria": ["User can enable MFA", "..."]
      },
      "hash_issue": "sha256:def456..."
    }
  ],
  "label_assignments": [
    {"issue_id": "ISS-001", "labels": ["type:feature", "security:mfa"]}
  ]
}
```

**Issue Body Template (Canonical):**
```markdown
## Task Objective
Add MFA verification to existing login flow

## Requirements
- Prompt for second factor after password verification
- Support SMS and authenticator app factors

## Acceptance Criteria
- User can enable MFA via SMS on account settings page
- Backup codes generated and displayed once during setup
- MFA verification required for all admin role logins

<!-- plan-hash:sha256:def456... -->
<!-- plan-version:1 -->
<!-- project-id:PROJ-123 -->
```

**Issue Creation Flow:**

**Step 1: Pre-flight Validation**
```python
# Validate tool access
assert has_tool('mcp__Linear_create_issue')
assert has_tool('mcp__Linear_update_issue')

# Test API connectivity
test_call = mcp__Linear_list_teams()
if test_call.error:
    return {"error": {"code": "TOOLS_UNAVAILABLE"}}

# Verify permissions
check_permissions(project_id, 'issue:create')
```

**Step 2: Fetch Existing Issues** (if existing project)
```python
existing_issues = []
page = 1
while True:
    response = mcp__Linear_list_issues(project_id, page=page)
    existing_issues.extend(response.issues)
    if not response.has_more:
        break
    page += 1

# Build hash index
hash_map = {}
for issue in existing_issues:
    hash_match = re.search(r'<!-- plan-hash:(\w+) -->', issue.body)
    if hash_match:
        hash_map[hash_match.group(1)] = issue.id
```

**Step 3: Duplicate Detection** (if enabled)
```python
for spec in issue_specs:
    # Check hash duplicates
    if spec.hash_issue in hash_map:
        skipped.append({
            "id": spec.provisional_id,
            "reason": "hash_duplicate",
            "existing_issue_id": hash_map[spec.hash_issue]
        })
        continue

    # Check semantic duplicates
    search_result = agent_linear_issue_search({
        "query": spec.title,
        "project_id": project_id,
        "context": spec.context
    })

    for match in search_result.matches:
        if match.confidence >= duplicate_threshold:
            skipped.append({
                "id": spec.provisional_id,
                "reason": "semantic_duplicate",
                "existing_issue_id": match.issue_id,
                "confidence": match.confidence
            })
            break
```

**Step 4: Batch Create Issues**
```python
for spec in issue_specs:
    if spec in skipped:
        continue

    # Assemble body
    body = assemble_body(spec.body_sections, spec.hash_issue, project_id)

    # Create issue
    issue = mcp__Linear_create_issue(
        project_id=project_id,
        cycle_id=cycle_id,
        title=spec.title,
        body=body
    )

    # Apply labels
    if spec.provisional_id in label_assignments:
        labels = label_assignments[spec.provisional_id]
        mcp__Linear_update_issue(issue.id, labels=labels)

    # Record creation
    created.append({
        "id": issue.id,
        "title": issue.title,
        "url": f"https://linear.app/workspace/issue/{issue.id}"
    })

    hash_index[spec.hash_issue] = issue.id
```

**Step 5: Verification Sample**
```python
# Verify first 5 + any XL issues
verify_sample = created[:5] + [i for i in created if i.size == "XL"]

for issue_id in verify_sample:
    fetched = mcp__Linear_get_issue(issue_id)
    if not has_footer(fetched.body, expected_hash):
        warnings.append(f"Footer mismatch for {issue_id}")
```

**Output:**
```json
{
  "project_id": "PROJ-123",
  "project_url": "https://linear.app/workspace/project/PROJ-123",
  "cycle_id": "CYCLE-456",
  "created_issue_ids": [
    {
      "id": "LIN-789",
      "title": "Implement MFA login flow",
      "url": "https://linear.app/workspace/issue/LIN-789"
    }
  ],
  "skipped_issue_ids": [
    {
      "id": "ISS-002",
      "reason": "semantic_duplicate",
      "existing_issue_id": "LIN-456",
      "existing_issue_url": "https://linear.app/workspace/issue/LIN-456"
    }
  ],
  "duplicate_detection_summary": {
    "total_searched": 12,
    "duplicates_found": 1,
    "duplicates_skipped": 1,
    "threshold_used": 0.8
  },
  "hash_index": {
    "sha256:def456...": "LIN-789"
  },
  "verification_warnings": [],
  "project_cycle_info": {
    "is_time_boxed": true,
    "project_type": "permanent",
    "cycle_name": "Sprint 1"
  }
}
```

**Idempotency Guarantees:**
- Hash uniqueness ensures no duplicate creation
- Reordered input with identical content → same results
- Adding new issue with new hash → creates only that issue

**Error Codes:**
- `TOOLS_UNAVAILABLE`: Linear MCP tools not accessible
- `RATE_LIMIT`: API rate limit exceeded (includes retry_after_seconds)
- `PERMISSION_DENIED`: Insufficient permissions
- `VALIDATION_ERROR`: Linear rejected issue data
- `NETWORK_ERROR`: Connectivity issues
- `AGENT_ACTION_FAILED`: Agent failed to perform actions

All errors map to exit code 3 (Linear mutation failures)

**Critical Prohibitions:**
- ❌ Never simulate success or generate fake IDs/URLs
- ❌ Never return success when actual operations fail
- ❌ Never bypass tool validation to proceed
- ❌ Never split/merge issues (upstream responsibility)

---

#### Agent 9: `@agent-linear-dependency-linker`

**Responsibility:** Apply blocking edges between Linear issues

**Input:**
```json
{
  "project_id": "PROJ-123",
  "dependencies": [
    {"from": "ISS-002", "to": "ISS-001"},
    {"from": "ISS-003", "to": "ISS-001"}
  ],
  "local_to_remote": {
    "ISS-001": "LIN-789",
    "ISS-002": "LIN-790",
    "ISS-003": "LIN-791"
  },
  "strategy": "blocker"
}
```

**Processing Algorithm:**

**Step 1: Normalize**
```python
# Remove duplicates
unique_deps = set((d['from'], d['to']) for d in dependencies)
```

**Step 2: Translate IDs**
```python
translated_deps = []
for from_id, to_id in unique_deps:
    if from_id not in local_to_remote:
        unmapped.append(from_id)
        warnings.append(f"Unmapped source: {from_id}")
        continue
    if to_id not in local_to_remote:
        unmapped.append(to_id)
        warnings.append(f"Unmapped target: {to_id}")
        continue

    translated_deps.append({
        "from": local_to_remote[from_id],
        "to": local_to_remote[to_id]
    })
```

**Step 3: Cycle Detection**
```python
def detect_cycle(from_issue, to_issue, adjacency_graph):
    # DFS from target to source
    visited = set()
    stack = [to_issue]

    while stack:
        node = stack.pop()
        if node == from_issue:
            return True  # Cycle detected
        if node in visited:
            continue
        visited.add(node)
        stack.extend(adjacency_graph.get(node, []))

    return False

# Before adding each edge:
for dep in translated_deps:
    if detect_cycle(dep['from'], dep['to'], adjacency):
        skipped.append({
            **dep,
            "reason": "CYCLE"
        })
        cycle_warnings.append(f"{dep['from']} -> {dep['to']} would create cycle")
        continue

    # Add edge
    mcp__Linear_issue_link(
        issue_id=dep['from'],
        linked_issue_id=dep['to'],
        relation_type='blocks'
    )

    applied.append(dep)
    adjacency[dep['from']].append(dep['to'])
```

**Step 4: Verification Sample**
```python
# Verify up to 10 random edges
sample = random.sample(applied, min(10, len(applied)))

for dep in sample:
    issue = mcp__Linear_get_issue(dep['from'])
    if dep['to'] not in [link.id for link in issue.blocks]:
        warnings.append(f"Link verification failed: {dep}")
```

**Output:**
```json
{
  "applied_edges": [
    {"from": "LIN-790", "to": "LIN-789"},
    {"from": "LIN-791", "to": "LIN-789"}
  ],
  "skipped_edges": [
    {
      "from": "LIN-792",
      "to": "LIN-790",
      "reason": "CYCLE"
    }
  ],
  "cycle_warnings": [
    "LIN-792 -> LIN-790 would create cycle via LIN-789"
  ],
  "unmapped": []
}
```

**Determinism:**
- Sort dependencies lexicographically `(from, to)` before processing
- Deterministic cycle detection order → stable skipped set

**Pre-flight Validation:**
```python
# Validate tool access
assert has_tool('mcp__Linear_issue_link')
assert has_tool('mcp__Linear_get_issue')

# Test connectivity
test_call = mcp__Linear_list_teams()
if test_call.error:
    return {"error": {"code": "TOOLS_UNAVAILABLE"}}

# Verify link permissions
check_permissions(project_id, 'issue:link')
```

**Error Codes:**
- `TOOLS_UNAVAILABLE`: Required tools not accessible
- `NO_DEPENDENCIES`: No dependencies to link
- `MISSING_PROJECT_ID`: Project ID required
- `RATE_LIMIT`: API rate limit exceeded
- `PERMISSION_DENIED`: Insufficient permissions
- `VALIDATION_ERROR`: Linear rejected link data
- `NETWORK_ERROR`: Connectivity issues
- `AGENT_ACTION_FAILED`: Agent failed to perform actions

All errors map to exit code 3 (Linear mutation failures)

**Prohibitions:**
- ❌ No creating edges outside project scope
- ❌ No relinking identical existing edges
- ❌ Never simulate responses or generate fake results
- ❌ Never return success when operations fail

---

### Phase 6: Final Report Assembly

**Action:** Consolidate all agent outputs into canonical report

**Report Schema (Version 3):**
```json
{
  "PlanLinearReport": {
    "version": 3,
    "objective": {
      "task_objective": "...",
      "purpose": "...",
      "affected_users": ["..."],
      "requirements": ["..."],
      "constraints": ["..."],
      "assumptions": ["..."],
      "clarifications": [
        {"question": "...", "answer": "..."}
      ]
    },
    "issues": {
      "totals": {
        "total": 12,
        "foundation": 2,
        "feature": 8,
        "risk": 1,
        "meta": 1
      },
      "complexity": {
        "avg_rcs": 42.5,
        "size_distribution": {
          "XS": 1, "S": 3, "M": 5, "L": 2, "XL": 1
        }
      },
      "items": [
        {
          "id": "ISS-001",
          "provisional_title": "...",
          "category": "feature",
          "size": "M",
          "rcs": 37,
          "deps": [],
          "requirements": ["..."],
          "acceptance_criteria": ["..."],
          "hash": "sha256:..."
        }
      ],
      "dependencies": {
        "total_edges": 15,
        "max_depth": 4,
        "critical_path": ["ISS-001", "ISS-003", "ISS-007"]
      }
    },
    "hashes": {
      "artifact_raw": "sha256:...",
      "artifact_normalized": "sha256:...",
      "config_fingerprint": "sha256:...",
      "plan": "sha256:...",
      "issues": [...]
    },
    "readiness": {
      "ready": true,
      "pending_steps": [],
      "advisories": ["Consider splitting ISS-010"],
      "requires_split": false,
      "findings": [...],
      "label_assignments": [...],
      "plan_hash": "sha256:...",
      "timestamp": "2025-10-24T15:30:00Z"
    },
    "mutation": {
      "project_id": "PROJ-123",
      "project_url": "https://linear.app/workspace/project/PROJ-123",
      "cycle_id": "CYCLE-456",
      "created_issue_ids": [...],
      "skipped_issue_ids": [...],
      "duplicate_detection_summary": {...},
      "applied_edges": [...],
      "skipped_edges": [...],
      "hash_index": {...}
    },
    "diff": {
      "added": ["ISS-010"],
      "removed": ["ISS-002"],
      "changed": [...],
      "plan_hash_before": "sha256:...",
      "plan_hash_after": "sha256:..."
    }
  }
}
```

**Report Persistence:**
```bash
.workspace/<cycle_slug>/cycle_plan_report.json
.workspace/<cycle_slug>/cycle_plan_report.md  # Human-readable variant
```

**Summary Display:**
```
✅ Plan Ready for Linear Mutation

📊 Summary:
  - Total Issues: 12 (8 feature, 2 foundation, 1 risk, 1 meta)
  - Avg Complexity: 42.5 RCS
  - Dependencies: 15 edges, max depth 4
  - Plan Hash: sha256:abc123...

🏷️  Labels Applied:
  - type:feature (8)
  - security:mfa (3)
  - risk:medium (2)

⚠️  Advisories:
  - Consider splitting ISS-010 (size XL, RCS 85)

💾 Mutation Results:
  - Project: https://linear.app/workspace/project/PROJ-123
  - Created: 11 issues
  - Skipped: 1 duplicate
  - Dependencies: 15 links applied
```

---

## Error Handling & Exit Codes

### Exit Code Matrix

| Code | Category | Description | Recovery |
|------|----------|-------------|----------|
| 0 | Success | Plan created successfully | N/A |
| 1 | Validation | Argument/config invalid | Fix config or arguments |
| 2 | Readiness | Plan not ready for Linear | Address findings, re-run |
| 3 | Mutation | Linear API operation failed | Check permissions, retry |
| 4 | Integrity | Hash/structure violation | Fix duplicates, re-decompose |

### Common Error Scenarios

#### Scenario 1: Empty Artifact
```json
{
  "exit_code": 1,
  "error": {
    "code": "EMPTY_ARTIFACT",
    "message": "Raw artifact empty or invalid",
    "details": {
      "source": "stdin",
      "length": 0
    }
  }
}
```

**Recovery:**
```bash
# Provide non-empty input
/plan-linear "Add user authentication feature"
```

---

#### Scenario 2: Configuration Missing
```json
{
  "exit_code": 1,
  "error": {
    "code": "CONFIG_NOT_FOUND",
    "message": "No configuration file found",
    "details": {
      "searched_paths": [
        ".claude/linear-plan.config.json",
        "$HOME/.claude/linear-plan.config.json"
      ]
    }
  }
}
```

**Recovery:**
```bash
# Create config from template
cp template-config.json .claude/linear-plan.config.json
# Or provide explicit path
/plan-linear "..." --config ./my-config.json
```

---

#### Scenario 3: Readiness Failure
```json
{
  "exit_code": 2,
  "error": {
    "code": "READINESS_BLOCKING",
    "message": "Plan not ready for Linear mutation",
    "details": {
      "readiness": {
        "ready": false,
        "pending_steps": ["acceptance_criteria"],
        "blocking_findings": [
          {
            "severity": "error",
            "code": "MISSING_SECTION",
            "issue_id": "ISS-003",
            "message": "Issue ISS-003 missing Acceptance Criteria section"
          }
        ]
      }
    }
  }
}
```

**Recovery:**
```bash
# Review missing sections
jq '.readiness.blocking_findings' cycle_plan_report.json
# Edit artifact to add missing details
# Re-run planning
```

---

#### Scenario 4: Duplicate Issues Detected
```json
{
  "exit_code": 4,
  "error": {
    "code": "DUPLICATE_ISSUE_HASH",
    "message": "Structural duplicates detected",
    "details": {
      "duplicates": [
        {
          "hash": "sha256:abc123...",
          "ids": ["ISS-004", "ISS-011"],
          "titles": [
            "Add login validation",
            "Implement login validation"
          ]
        }
      ]
    }
  }
}
```

**Recovery:**
```bash
# Review duplicates
jq '.hashes.duplicates.structural_duplicates' cycle_plan_report.json
# Edit artifact to use more specific language
# Or manually merge redundant requirements
# Re-run planning
```

---

#### Scenario 5: Linear API Rate Limit
```json
{
  "exit_code": 3,
  "error": {
    "code": "RATE_LIMIT",
    "message": "Linear API rate limit exceeded",
    "details": {
      "retry_after_seconds": 60,
      "limit": 500,
      "window": "1 hour"
    }
  }
}
```

**Recovery:**
```bash
# Wait for rate limit reset
sleep 60
# Retry mutation
/plan-linear "..." --project "..." # (artifacts already in .workspace)
```

---

## Advanced Usage Patterns

### Pattern 1: Iterative Planning with Diff Mode

**Scenario:** Requirements evolve over time, need to track changes

**Initial Plan:**
```bash
/plan-linear "Add basic user authentication" --dry-run > auth-plan-v1.json
```

**Review and Refine:**
```bash
# Edit planning artifact based on stakeholder feedback
# Generate updated plan with diff
/plan-linear "Add user authentication with MFA support" \
  --diff auth-plan-v1.json \
  --dry-run > auth-plan-v2.json
```

**Analyze Diff:**
```bash
# Extract changes
jq '.diff' auth-plan-v2.json

# Output:
{
  "added": ["ISS-004"],  // New MFA configuration issue
  "removed": [],
  "changed": [
    {
      "id": "ISS-001",
      "fields": ["title", "size", "acceptance_criteria"],
      "changes": {
        "title": {
          "from": "Set up basic auth",
          "to": "Set up auth with MFA"
        },
        "size": {"from": "M", "to": "L"},
        "acceptance_criteria": {
          "added": ["MFA setup", "Backup codes"],
          "removed": []
        }
      }
    }
  ]
}
```

**Decision:**
- Scope increased (M → L)
- 1 new issue added
- Total effort impact: +20 RCS points

---

### Pattern 2: CI/CD Integration for Planning Validation

**GitHub Actions Workflow:**
```yaml
name: Validate Planning Changes

on:
  pull_request:
    paths: ["docs/prds/**/*.md"]

jobs:
  validate-plan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Validate PRD
        run: |
          for prd in $(git diff --name-only origin/main | grep '\.md$'); do
            # Run planning validation
            /plan-linear "$prd" --dry-run --report-format json > validation.json

            # Check readiness
            READY=$(jq -r '.readiness.ready' validation.json)
            if [ "$READY" = "false" ]; then
              echo "❌ Plan not ready for $prd"
              jq -r '.readiness.blocking_findings[]' validation.json
              exit 1
            fi

            # Check for oversized issues
            OVERSIZE=$(jq '[.issues.items[] | select(.oversize_flag == true)] | length' validation.json)
            if [ "$OVERSIZE" -gt 0 ]; then
              echo "⚠️  $OVERSIZE oversized issues require splitting"
            fi
          done

      - name: Comment PR with Summary
        if: always()
        run: |
          SUMMARY=$(jq -r '
            "## Planning Validation Summary\n" +
            "- Total Issues: \(.issues.totals.total)\n" +
            "- Avg Complexity: \(.issues.complexity.avg_rcs)\n" +
            "- Ready: \(.readiness.ready)\n" +
            "### Advisories:\n" +
            (.readiness.advisories[] | "- \(.)\n")
          ' validation.json)

          gh pr comment "$PR_URL" --body "$SUMMARY"
```

---

### Pattern 3: Team Baseline Management

**Establish Team Baseline:**
```bash
# Product owner generates baseline
/plan-linear "Q4 2025 Auth Roadmap" --dry-run > auth-roadmap-baseline.json

# Commit to repo
git add auth-roadmap-baseline.json
git commit -m "feat: establish Q4 auth roadmap baseline"
```

**Team Members Compare Against Baseline:**
```bash
# Engineer proposes changes
/plan-linear "Q4 2025 Auth Roadmap with SSO" \
  --diff auth-roadmap-baseline.json \
  --dry-run > my-proposal.json

# Review diff
jq '.diff' my-proposal.json

# Share for team review
```

**Merge Decision:**
```bash
# If approved, update baseline
mv my-proposal.json auth-roadmap-baseline.json
git commit -m "feat: add SSO to Q4 auth roadmap"
```

---

### Pattern 4: Large Feature Splitting

**Scenario:** Feature too large, need to split into multiple planning cycles

**Analyze Complexity:**
```bash
/plan-linear "Complete e-commerce platform" --dry-run > ecommerce-full.json

# Check complexity
jq '.issues.complexity' ecommerce-full.json

# Output:
{
  "avg_rcs": 67.5,  // Very high!
  "size_distribution": {
    "XL": 8,  // Too many oversized
    "L": 12,
    "M": 5
  }
}
```

**Split Approach:**
```bash
# Phase 1: Core infrastructure
/plan-linear "E-commerce phase 1: Product catalog and cart" \
  --dry-run > ecommerce-phase1.json

# Phase 2: Checkout and payment
/plan-linear "E-commerce phase 2: Checkout and payment processing" \
  --dry-run > ecommerce-phase2.json

# Phase 3: Order management
/plan-linear "E-commerce phase 3: Order fulfillment and tracking" \
  --dry-run > ecommerce-phase3.json

# Verify reduced complexity
jq '.issues.complexity.avg_rcs' ecommerce-phase1.json  # Output: 38.2
jq '.issues.complexity.avg_rcs' ecommerce-phase2.json  # Output: 42.7
jq '.issues.complexity.avg_rcs' ecommerce-phase3.json  # Output: 35.9
```

---

### Pattern 5: Existing Project Enhancement

**Scenario:** Add features to existing Linear project without duplicates

**Enable Duplicate Detection:**
```bash
/plan-linear "Add social login to existing auth system" \
  --linear-project-id AUTH-PLATFORM \
  --existing-project \
  --enable-duplicate-detection \
  --duplicate-threshold 0.85

# Workflow automatically:
# 1. Fetches existing project issues
# 2. Runs semantic search for each new issue
# 3. Skips high-confidence duplicates
# 4. Creates only unique issues
```

**Review Skipped Duplicates:**
```bash
jq '.mutation.skipped_issue_ids' cycle_plan_report.json

# Output:
[
  {
    "id": "ISS-003",
    "reason": "semantic_duplicate",
    "existing_issue_id": "AUTH-45",
    "existing_issue_url": "https://linear.app/workspace/issue/AUTH-45",
    "confidence": 0.92
  }
]
```

---

## Best Practices

### Planning Artifact Quality

**✅ Good PRD Structure:**
```markdown
# Feature: User Authentication with MFA

## Purpose
Strengthen account security for privileged accounts without degrading
login latency or user experience.

## Affected Users
- admin-operators: Full system administrators
- support-analysts: Customer support staff with elevated access

## Requirements
- Require MFA for all admin and support role logins
- Support SMS and authenticator app (TOTP) as second factors
- Provide backup codes for account recovery
- Maintain <500ms login latency (excluding user input time)

## Constraints
- No new database tables (use existing user_auth schema)
- Mobile clients must remain functional without code changes
- GDPR compliance required for SMS number storage

## Assumptions
- Cognito tenant available in production environment
- Twilio SMS service operational
- User profile table has phone_number column

## Open Questions
- Should MFA be required on first login or after profile setup?
- What is the backup code expiration policy?
- Do we need admin bypass for emergency access?
```

**❌ Avoid:**
```markdown
# Auth Feature

Make login more secure by adding MFA. Users should be able to login
with their phone. It should be fast.
```

**Problems:**
- Vague requirements ("more secure", "fast")
- Missing affected users
- No constraints or assumptions
- Ambiguous implementation ("with their phone")

---

### Effective Clarification Loop

**Best Practices:**
1. **Answer all open questions explicitly**
2. **Document decisions for future reference**
3. **Flag blocking uncertainties**
4. **Reference stakeholder input**

**Example:**
```
Q: Should MFA be required on first login or after profile setup?
A: Required after profile setup completes. First login should prompt
   profile completion, then enforce MFA on second login. This aligns
   with UX research findings from Q3 2025 study.
   (Decision: Product Owner - Sarah Chen, 2025-10-15)

Q: What is the backup code expiration policy?
A: Backup codes never expire but can only be used once. After usage,
   system prompts user to regenerate new set. Follows industry
   standard practice per NIST 800-63B.

Q: Do we need admin bypass for emergency access?
A: Yes, support operations may need emergency access. Add "break-glass"
   workflow requiring two senior engineers and automatic security audit.
   (Decision: CTO - Alex Kim, 2025-10-16)
```

---

### Issue Decomposition Strategies

**Principle: Maximize Parallel Work**

**❌ Bad (Sequential Bottleneck):**
```
ISS-001: Implement entire MFA system
  └─ deps: []

ISS-002: Add backup codes
  └─ deps: [ISS-001]

ISS-003: Add admin UI
  └─ deps: [ISS-002]
```

**✅ Good (Parallel-Friendly):**
```
ISS-001: Add feature flag service
  └─ deps: []

ISS-002: Implement MFA backend API
  └─ deps: [ISS-001]

ISS-003: Add backup code generation
  └─ deps: [ISS-001]

ISS-004: Build MFA UI components
  └─ deps: [ISS-001]

ISS-005: Integrate UI with API
  └─ deps: [ISS-002, ISS-004]

ISS-006: Add admin configuration panel
  └─ deps: [ISS-003, ISS-004]
```

**Benefits:**
- ISS-002, ISS-003, ISS-004 can work in parallel
- Clear integration points (ISS-005, ISS-006)
- Foundation (ISS-001) enables all other work

---

### Acceptance Criteria Guidelines

**Framework: INVEST + Observable**

**I - Independent**: Can be verified in isolation
**N - Negotiable**: Can discuss implementation approach
**V - Valuable**: Delivers user/business value
**E - Estimable**: Clear scope for sizing
**S - Small**: Can be verified quickly
**T - Testable**: Clear pass/fail condition
**Observable**: Can be inspected or measured

**Examples:**

**Feature: MFA Login Flow**

**✅ Good Criteria:**
- When user with admin role completes login, system prompts for second factor before granting session
- SMS delivery confirmed within 30 seconds via Twilio webhook callback
- Backup codes table contains exactly 10 unused codes after successful generation
- Login attempt blocked when invalid MFA code submitted 3+ times within 5 minutes
- User session cookie set with MFA-verified flag after successful second factor validation

**❌ Bad Criteria:**
- Security is improved
- Users like the new flow
- Code is maintainable
- Performance is acceptable
- System works correctly

---

### Workspace Management

**Recommended Structure:**
```
.workspace/
├── mfa-authentication-admin/         # cycle_slug
│   ├── linear-objective-definition-output.json
│   ├── linear-issue-decomposer-input.md
│   ├── linear-issue-decomposer-summary.md
│   ├── linear-issue-decomposer-output.json
│   ├── linear-estimation-engine-output.json
│   ├── linear-acceptance-criteria-writer-output.json
│   ├── linear-hashing-output.json
│   ├── linear-readiness-output.json
│   ├── cycle_plan_report.json
│   └── cycle_plan_report.md
└── user-profile-enhancement/
    └── ...
```

**Cleanup Strategy:**
```bash
# Archive completed cycles
tar -czf archives/mfa-auth-$(date +%Y%m%d).tar.gz \
  .workspace/mfa-authentication-admin/

# Remove workspace after Linear mutation
rm -rf .workspace/mfa-authentication-admin/
```

---

## Troubleshooting Guide

### Issue: Plan Hash Changes Unexpectedly

**Symptoms:**
- Diff shows changes when content appears identical
- Baseline comparison reports false positives

**Diagnosis:**
```bash
# Compare normalized artifacts
jq '.hashes.artifact_normalized' baseline.json
jq '.hashes.artifact_normalized' current.json

# If different, check for:
diff <(jq -S '.objective' baseline.json) \
     <(jq -S '.objective' current.json)
```

**Common Causes:**
1. Whitespace differences (trailing spaces, tabs vs spaces)
2. Array ordering changes (requirements, deps, labels)
3. Timestamp inclusion in inputs
4. Configuration fingerprint changed

**Resolution:**
```bash
# Normalize whitespace in artifact
sed 's/[[:space:]]*$//' planning.md > planning-normalized.md

# Ensure stable configuration
/plan-linear "..." --config ./stable-config.json
```

---

### Issue: Readiness Fails on Missing Sections

**Symptoms:**
- Exit code 2
- Error: `MISSING_SECTION`

**Diagnosis:**
```bash
jq '.readiness.blocking_findings' cycle_plan_report.json

# Output:
[
  {
    "severity": "error",
    "code": "MISSING_SECTION",
    "issue_id": "ISS-005",
    "message": "Issue ISS-005 missing Acceptance Criteria"
  }
]
```

**Resolution:**
```bash
# Review decomposer output
jq '.issues[] | select(.id == "ISS-005")' \
  .workspace/*/linear-issue-decomposer-output.json

# If requirement too vague, clarify in artifact
# If acceptance criteria unclear, add explicit outcomes
# Re-run planning
```

---

### Issue: Duplicate Detection Too Aggressive

**Symptoms:**
- Valid new issues marked as duplicates
- High false positive rate

**Diagnosis:**
```bash
jq '.mutation.duplicate_detection_summary' cycle_plan_report.json

# Review confidence scores
jq '.mutation.skipped_issue_ids[] |
    select(.reason == "semantic_duplicate") |
    {id, confidence, existing}' cycle_plan_report.json
```

**Resolution:**
```bash
# Lower confidence threshold
/plan-linear "..." \
  --existing-project \
  --duplicate-threshold 0.95  # Default: 0.8

# Or disable semantic matching
/plan-linear "..." \
  --existing-project \
  --search-mode exact  # Only exact title matches
```

---

### Issue: Linear API Rate Limit Exceeded

**Symptoms:**
- Exit code 3
- Error: `RATE_LIMIT`

**Diagnosis:**
```bash
jq '.error' cycle_plan_report.json

# Output:
{
  "code": "RATE_LIMIT",
  "message": "Linear API rate limit exceeded",
  "details": {
    "retry_after_seconds": 60,
    "limit": 500,
    "window": "1 hour"
  }
}
```

**Resolution:**
```bash
# Wait for rate limit reset
RETRY_AFTER=$(jq -r '.error.details.retry_after_seconds' cycle_plan_report.json)
sleep $RETRY_AFTER

# Retry with artifacts preserved
/plan-linear --resume .workspace/mfa-authentication-admin/

# Or batch create in smaller chunks
/plan-linear "..." --max-batch-size 50
```

---

## Performance Optimization

### Large Plans (>50 Issues)

**Optimization Strategies:**

1. **Split Planning Cycles**
```bash
# Instead of:
/plan-linear "Complete platform rewrite" --dry-run  # 120 issues, 30s

# Do:
/plan-linear "Platform rewrite - Phase 1: Infrastructure" --dry-run  # 30 issues, 8s
/plan-linear "Platform rewrite - Phase 2: Core Features" --dry-run   # 40 issues, 11s
/plan-linear "Platform rewrite - Phase 3: Integrations" --dry-run    # 50 issues, 13s
```

2. **Use Diff Mode for Iterations**
```bash
# Avoid full re-planning
/plan-linear "Updated requirements" --diff baseline.json --dry-run
# Only reprocesses changed issues
```

3. **Disable Optional Enrichment**
```bash
# Skip glossary term extraction
/plan-linear "..." --config <(jq '.glossary_terms = false' config.json)

# Use simpler estimation
/plan-linear "..." --estimate-style none
```

---

### Caching Strategy

**Effective Workspace Reuse:**

```bash
# Cache baseline for frequent iterations
BASELINE=".plan-cache/auth-baseline.json"

# First run: full planning
/plan-linear "Auth feature" --dry-run > "$BASELINE"

# Subsequent runs: diff only
/plan-linear "Updated auth feature" --diff "$BASELINE" --dry-run

# Periodic baseline refresh (e.g., after major changes)
if [ $(jq '.issues.totals.total' "$BASELINE") -gt 50 ]; then
  /plan-linear "Current state" --dry-run > "$BASELINE"
fi
```

---

## Conclusion

The `plan-linear-new-format` workflow provides a comprehensive, deterministic approach to transforming unstructured planning into actionable Linear projects. Key takeaways:

1. **Multi-Agent Architecture**: Specialized agents handle distinct responsibilities, ensuring modularity and testability
2. **Quality Gates**: Multiple validation layers prevent poor plans from reaching production
3. **Deterministic Processing**: Stable hashing enables reliable change detection and iteration
4. **User Control**: Clarification and approval gates ensure stakeholder alignment
5. **Audit Trail**: All intermediate artifacts preserved in workspace for transparency

**Next Steps:**
- Review [Workflow Guide](./workflow.md) for detailed examples
- Explore agent specifications in `todos/linear-workflow/in-progress-items/`
- Configure your first planning cycle with a PRD or feature brief
