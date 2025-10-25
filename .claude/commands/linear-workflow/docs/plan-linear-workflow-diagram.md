# Plan Linear Workflow - Visual Diagrams

## 1. High-Level Workflow Overview

```mermaid
flowchart TD
    Start([User Invokes /plan-linear]) --> Init[Phase 1: Initialization]
    Init --> Objective[Phase 2: Objective Definition]
    Objective --> Planning[Phase 3: Planning Loop]
    Planning --> Quality[Phase 4: Quality Gates]
    Quality --> Decision{Ready for Linear?}
    Decision -->|Yes| Approve{User Approves?}
    Decision -->|No| Exit1[Exit Code 2<br/>Readiness Failure]
    Approve -->|Yes & Not Dry Run| Mutation[Phase 5: Mutation]
    Approve -->|No or Dry Run| Report[Phase 6: Report Only]
    Mutation --> Report
    Report --> Success[Exit Code 0<br/>Success]

    style Init fill:#e1f5ff
    style Objective fill:#fff4e1
    style Planning fill:#e8f5e8
    style Quality fill:#ffe8e8
    style Mutation fill:#f0e8ff
    style Report fill:#e8ffe8
    style Success fill:#90ee90
    style Exit1 fill:#ffcccb
```

## 2. Detailed Sequential Agent Flow

```mermaid
sequenceDiagram
    participant User
    participant Command as /plan-linear Command
    participant A1 as Agent 1:<br/>Objective Definition
    participant A2 as Agent 2:<br/>Issue Decomposer
    participant A3 as Agent 3:<br/>Estimation Engine
    participant A4 as Agent 4:<br/>Acceptance Criteria
    participant A5 as Agent 5:<br/>Hashing
    participant A6 as Agent 6:<br/>Readiness
    participant A7 as Agent 7:<br/>Issue Search
    participant A8 as Agent 8:<br/>Issue Writer
    participant A9 as Agent 9:<br/>Dependency Linker
    participant Linear as Linear API

    User->>Command: /plan-linear "Add MFA" --project "Auth"

    Note over Command: Phase 1: Initialization
    Command->>Command: Validate arguments
    Command->>Command: Resolve config
    Command->>Command: Create workspace

    Note over Command,A1: Phase 2: Objective Definition
    Command->>A1: Raw artifact text
    A1->>A1: Extract objective, requirements,<br/>constraints, open questions
    A1-->>Command: Structured objective
    Command->>User: Present summary + questions
    User->>Command: Provide clarifications

    Note over Command,A4: Phase 3: Planning Loop
    Command->>A2: Requirements + clarifications
    A2->>A2: Decompose into atomic issues<br/>with dependencies
    A2-->>Command: Issue graph

    Command->>A3: Issues + complexity weights
    A3->>A3: Calculate RCS scores<br/>Assign size buckets
    A3-->>Command: Sized issues

    Command->>A4: Sized issues + objectives
    A4->>A4: Generate observable,<br/>testable criteria
    A4-->>Command: Enriched issues

    Command->>A5: Complete plan state
    A5->>A5: Compute structural hashes<br/>Detect duplicates
    A5-->>Command: Hash registry

    Note over Command,A6: Phase 4: Quality Gates
    Command->>A6: Enriched plan + hashes
    A6->>A6: Validate completeness<br/>Check dependencies<br/>Generate label assignments
    A6-->>Command: Readiness assessment

    alt Readiness Check Failed
        Command->>User: ❌ Plan not ready (Exit 2)
    else Readiness Check Passed
        Command->>User: ✅ Ready. Proceed? (y/n)
        User->>Command: y

        Note over Command,Linear: Phase 5: Optional Mutation

        loop For each issue
            Command->>A7: Issue title + context
            A7->>Linear: Search existing issues
            Linear-->>A7: Existing issues
            A7->>A7: Semantic matching<br/>Confidence scoring
            A7-->>Command: Duplicate matches
        end

        Command->>A8: Project + Issues + Labels
        A8->>Linear: Create/find project
        Linear-->>A8: Project ID

        loop For each non-duplicate
            A8->>Linear: Create issue with metadata
            Linear-->>A8: Issue ID + URL
        end

        A8-->>Command: Created issues + hash index

        Command->>A9: Dependencies + ID mapping
        A9->>A9: Translate local→remote IDs<br/>Detect cycles

        loop For each safe edge
            A9->>Linear: Create blocking link
            Linear-->>A9: Link confirmation
        end

        A9-->>Command: Applied edges + warnings

        Note over Command: Phase 6: Report Assembly
        Command->>Command: Consolidate all outputs
        Command->>User: 📊 Complete report + URLs
    end
```

## 3. Agent Responsibility Matrix

```mermaid
flowchart LR
    subgraph "Input Processing"
        A1[Agent 1:<br/>Objective Definition]
    end

    subgraph "Planning Agents"
        A2[Agent 2:<br/>Issue Decomposer]
        A3[Agent 3:<br/>Estimation Engine]
        A4[Agent 4:<br/>Acceptance Criteria]
    end

    subgraph "Validation Agents"
        A5[Agent 5:<br/>Hashing]
        A6[Agent 6:<br/>Readiness]
    end

    subgraph "Mutation Agents"
        A7[Agent 7:<br/>Issue Search]
        A8[Agent 8:<br/>Issue Writer]
        A9[Agent 9:<br/>Dependency Linker]
    end

    A1 -->|Structured<br/>Objective| A2
    A2 -->|Issue<br/>Graph| A3
    A3 -->|Sized<br/>Issues| A4
    A4 -->|Enriched<br/>Issues| A5
    A5 -->|Hash<br/>Registry| A6
    A6 -->|Readiness<br/>Report| A7
    A7 -->|Duplicate<br/>Analysis| A8
    A8 -->|Created<br/>Issues| A9

    style A1 fill:#e1f5ff
    style A2 fill:#fff4e1
    style A3 fill:#ffe8f0
    style A4 fill:#e8f5e8
    style A5 fill:#f0e8ff
    style A6 fill:#ffe8e8
    style A7 fill:#fff8e1
    style A8 fill:#e1ffe8
    style A9 fill:#ffe8f8
```

## 4. Data Flow Through Agents

```mermaid
flowchart TD
    Raw[Raw Planning Artifact] --> A1

    A1[Agent 1: Objective Definition] --> O1{{"
        task_objective
        purpose
        affected_users
        requirements[]
        constraints[]
        open_questions[]
        hashes
    "}}

    O1 --> Clarify[User Clarification Loop]
    Clarify --> O2{{"
        + clarifications[]
    "}}

    O2 --> A2[Agent 2: Issue Decomposer]
    A2 --> O3{{"
        issues[] {
            id
            provisional_title
            category
            deps[]
            initial_sections
        }
    "}}

    O3 --> A3[Agent 3: Estimation Engine]
    A3 --> O4{{"
        + size: XS|S|M|L|XL
        + rcs: integer
        + oversize_flag: bool
    "}}

    O4 --> A4[Agent 4: Acceptance Criteria]
    A4 --> O5{{"
        + acceptance_criteria[]
    "}}

    O5 --> A5[Agent 5: Hashing]
    A5 --> O6{{"
        + hash per issue
        + plan hash
        + duplicates report
    "}}

    O6 --> A6[Agent 6: Readiness]
    A6 --> O7{{"
        + ready: bool
        + findings[]
        + label_assignments[]
        + dependency_suggestions[]
    "}}

    O7 --> Decision{Ready?}
    Decision -->|No| Exit1[Exit 2]
    Decision -->|Yes| Approve{Approved?}

    Approve -->|No| Exit2[Exit 0<br/>Dry Run]
    Approve -->|Yes| A7[Agent 7: Issue Search]

    A7 --> O8{{"
        + duplicate_matches[]
        + confidence_scores
    "}}

    O8 --> A8[Agent 8: Issue Writer]
    A8 --> O9{{"
        + project_id
        + created_issue_ids[]
        + skipped_issue_ids[]
        + hash_index
    "}}

    O9 --> A9[Agent 9: Dependency Linker]
    A9 --> O10{{"
        + applied_edges[]
        + skipped_edges[]
        + cycle_warnings[]
    "}}

    O10 --> Report[Final Report]

    style Raw fill:#e1f5ff
    style A1 fill:#fff4e1
    style A2 fill:#ffe8f0
    style A3 fill:#e8f5e8
    style A4 fill:#f0e8ff
    style A5 fill:#ffe8e8
    style A6 fill:#fff8e1
    style A7 fill:#e1ffe8
    style A8 fill:#ffe8f8
    style A9 fill:#f8e8ff
    style Report fill:#90ee90
    style Exit1 fill:#ffcccb
    style Exit2 fill:#fff8e1
```

## 5. Error Handling Flow

```mermaid
flowchart TD
    Start([Command Start]) --> Validate{Valid<br/>Arguments?}

    Validate -->|No| E1[Exit 1:<br/>EMPTY_ARTIFACT<br/>CONFIG_NOT_FOUND]
    Validate -->|Yes| A1[Agent 1: Objective]

    A1 --> A1Check{Output<br/>Valid?}
    A1Check -->|No| E1
    A1Check -->|Yes| A2[Agent 2: Decomposer]

    A2 --> A2Check{Output<br/>Valid?}
    A2Check -->|No| E2[Exit 2:<br/>NO_REQUIREMENTS]
    A2Check -->|Yes| A3[Agent 3: Estimation]

    A3 --> A3Check{Output<br/>Valid?}
    A3Check -->|No| E2
    A3Check -->|Yes| A4[Agent 4: Criteria]

    A4 --> A4Check{Output<br/>Valid?}
    A4Check -->|No| E2
    A4Check -->|Yes| A5[Agent 5: Hashing]

    A5 --> A5Check{Duplicates<br/>or Errors?}
    A5Check -->|Yes| E4[Exit 4:<br/>DUPLICATE_ISSUE_HASH<br/>SCHEMA_VIOLATION]
    A5Check -->|No| A6[Agent 6: Readiness]

    A6 --> A6Check{Ready?}
    A6Check -->|No| E2R[Exit 2:<br/>READINESS_BLOCKING]
    A6Check -->|Yes| Approve{User<br/>Approves?}

    Approve -->|No| E0[Exit 0:<br/>Dry Run Success]
    Approve -->|Yes| Mutation[Mutation Agents]

    Mutation --> MutCheck{Linear<br/>Success?}
    MutCheck -->|No| E3[Exit 3:<br/>RATE_LIMIT<br/>PERMISSION_DENIED<br/>TOOLS_UNAVAILABLE]
    MutCheck -->|Yes| E0S[Exit 0:<br/>Success]

    style E1 fill:#ff6b6b
    style E2 fill:#ff9999
    style E2R fill:#ff9999
    style E3 fill:#ffb366
    style E4 fill:#cc6666
    style E0 fill:#90ee90
    style E0S fill:#66cc66
```

## 6. Workspace Artifact Structure

```mermaid
flowchart TD
    Root[.workspace/] --> Cycle[cycle-slug/]

    Cycle --> A1Out[linear-objective-definition-output.json]
    Cycle --> A2In[linear-issue-decomposer-input.md]
    Cycle --> A2Sum[linear-issue-decomposer-summary.md]
    Cycle --> A2Out[linear-issue-decomposer-output.json]
    Cycle --> A3Out[linear-estimation-engine-output.json]
    Cycle --> A4Out[linear-acceptance-criteria-writer-output.json]
    Cycle --> A5Out[linear-hashing-output.json]
    Cycle --> A6Out[linear-readiness-output.json]
    Cycle --> Report[cycle_plan_report.json]
    Cycle --> ReportMD[cycle_plan_report.md]

    A1Out -.->|Feeds| A2In
    A2Out -.->|Feeds| A3Out
    A3Out -.->|Feeds| A4Out
    A4Out -.->|Feeds| A5Out
    A5Out -.->|Feeds| A6Out
    A6Out -.->|Feeds| Report

    style Root fill:#e1f5ff
    style Cycle fill:#fff4e1
    style Report fill:#90ee90
    style ReportMD fill:#90ee90
```

## 7. Complexity Calculation Model

```mermaid
flowchart LR
    Issue[Issue Content] --> Metrics[Metric Extraction]

    Metrics --> B[B: Bespoke Code<br/>Weight: 3]
    Metrics --> T[T: Technology Surface<br/>Weight: 2]
    Metrics --> S[S: System Touchpoints<br/>Weight: 4]
    Metrics --> A[A: Acceptance Criteria<br/>Weight: 1]
    Metrics --> U[U: User Journey<br/>Weight: 2]

    B --> BVal["Patterns:<br/>new module<br/>create table<br/>add endpoint"]
    T --> TVal["Allowlist:<br/>React<br/>Express<br/>PostgreSQL"]
    S --> SVal["External Systems:<br/>DBs<br/>APIs<br/>Queues"]
    A --> AVal["Criteria Count"]
    U --> UVal["Actors:<br/>user<br/>admin<br/>operator"]

    BVal --> Calc[Calculate RCS]
    TVal --> Calc
    SVal --> Calc
    AVal --> Calc
    UVal --> Calc

    Calc --> RCS["RCS = Σ(metric × weight)"]
    RCS --> Map[Size Mapping]

    Map --> XS["XS: 0-19"]
    Map --> SSize["S: 20-39"]
    Map --> M["M: 40-59"]
    Map --> L["L: 60-79"]
    Map --> XL["XL: 80+"]

    style Issue fill:#e1f5ff
    style Metrics fill:#fff4e1
    style B fill:#ffe8f0
    style T fill:#e8f5e8
    style S fill:#f0e8ff
    style A fill:#ffe8e8
    style U fill:#fff8e1
    style RCS fill:#90ee90
    style Map fill:#e1ffe8
```

## 8. Duplicate Detection Algorithm

```mermaid
flowchart TD
    NewIssue[New Issue] --> Search[Agent 7: Issue Search]

    Search --> Fetch[Fetch Existing Issues<br/>from Linear Project]
    Fetch --> Exact[Exact Symbol Matching]
    Fetch --> Semantic[Semantic Analysis]

    Exact --> E1[Title Match<br/>Weight: 0.5]
    Exact --> E2[Technical Terms<br/>Weight: 0.3]
    Exact --> E3[Components<br/>Weight: 0.2]

    Semantic --> S1[Intent Similarity<br/>Weight: 0.4]
    Semantic --> S2[Domain Similarity<br/>Weight: 0.3]
    Semantic --> S3[Feature Overlap<br/>Weight: 0.3]

    E1 --> ExactScore[Exact Score]
    E2 --> ExactScore
    E3 --> ExactScore

    S1 --> SemanticScore[Semantic Score]
    S2 --> SemanticScore
    S3 --> SemanticScore

    ExactScore --> Final["Final Confidence =<br/>(Exact × 0.6) + (Semantic × 0.4)"]
    SemanticScore --> Final

    Final --> Threshold{Confidence<br/>>= 0.8?}

    Threshold -->|No| Create[Proceed with Creation]
    Threshold -->|Yes| ConfCheck{Confidence<br/>>= 0.9?}

    ConfCheck -->|Yes| Skip[Skip Creation<br/>High Confidence Duplicate]
    ConfCheck -->|No| Flag[Flag for Manual Review<br/>Medium Confidence]

    style NewIssue fill:#e1f5ff
    style Search fill:#fff4e1
    style Exact fill:#ffe8f0
    style Semantic fill:#e8f5e8
    style Final fill:#f0e8ff
    style Create fill:#90ee90
    style Skip fill:#ffcccb
    style Flag fill:#fff8e1
```

## 9. Dependency Cycle Detection

```mermaid
flowchart TD
    Start[Dependency List] --> Normalize[Remove Duplicates<br/>Sort by from,to]
    Normalize --> Translate[Translate Local→Remote IDs]
    Translate --> Graph[Build Adjacency Graph]

    Graph --> Loop{For Each<br/>Dependency}

    Loop -->|Next| Check[Check: DFS from Target to Source]
    Check --> Reachable{Source<br/>Reachable?}

    Reachable -->|Yes| Skip[Skip Edge<br/>Would Create Cycle]
    Reachable -->|No| Safe[Safe to Add]

    Safe --> Apply[Apply Blocking Link<br/>via Linear API]
    Apply --> Update[Update Adjacency Graph]
    Update --> Loop

    Skip --> SkipList[Add to Skipped Edges]
    SkipList --> Loop

    Loop -->|Done| Result[Return Applied + Skipped]

    style Start fill:#e1f5ff
    style Check fill:#fff4e1
    style Safe fill:#90ee90
    style Skip fill:#ffcccb
    style Result fill:#e1ffe8
```

## 10. Complete Issue Lifecycle

```mermaid
stateDiagram-v2
    [*] --> RawRequirement: User Input

    RawRequirement --> Objective: Agent 1
    Objective --> Clarified: User Clarifies

    Clarified --> Decomposed: Agent 2
    note right of Decomposed
        Atomic issues with
        provisional IDs
        and dependencies
    end note

    Decomposed --> Estimated: Agent 3
    note right of Estimated
        RCS scores
        Size buckets
        Oversize flags
    end note

    Estimated --> Enriched: Agent 4
    note right of Enriched
        Acceptance criteria
        Observable outcomes
    end note

    Enriched --> Hashed: Agent 5
    note right of Hashed
        Structural hash
        Duplicate detection
    end note

    Hashed --> Validated: Agent 6
    Validated --> Ready: Readiness Check

    Ready --> DuplicateCheck: Agent 7
    DuplicateCheck --> Skipped: High Confidence Duplicate
    DuplicateCheck --> Created: No Duplicate Found

    Created --> LinearIssue: Agent 8
    note right of LinearIssue
        Linear ID assigned
        Labels applied
        Body with footer
    end note

    LinearIssue --> Linked: Agent 9
    note right of Linked
        Blocking edges
        applied to Linear
    end note

    Linked --> [*]: Complete
    Skipped --> [*]: Duplicate Avoided
```

## 11. Configuration Resolution Flow

```mermaid
flowchart TD
    Start[Command Starts] --> Flag{--config<br/>Flag Set?}

    Flag -->|Yes| Explicit[Load from Explicit Path]
    Explicit --> Valid1{Valid<br/>Config?}
    Valid1 -->|Yes| Success[Config Loaded]
    Valid1 -->|No| Error[Exit 1: CONFIG_NOT_FOUND]

    Flag -->|No| Project[Check .claude/linear-plan.config.json]
    Project --> Exists1{File<br/>Exists?}
    Exists1 -->|Yes| Load1[Load Project Config]
    Load1 --> Valid2{Valid<br/>Config?}
    Valid2 -->|Yes| Success
    Valid2 -->|No| Error

    Exists1 -->|No| User[Check $HOME/.claude/linear-plan.config.json]
    User --> Exists2{File<br/>Exists?}
    Exists2 -->|Yes| Load2[Load User Config]
    Load2 --> Valid3{Valid<br/>Config?}
    Valid3 -->|Yes| Success
    Valid3 -->|No| Error

    Exists2 -->|No| Error

    Success --> Fingerprint[Compute Config Fingerprint<br/>SHA256 of resolved config]
    Fingerprint --> Ready[Ready for Planning]

    style Start fill:#e1f5ff
    style Success fill:#90ee90
    style Error fill:#ffcccb
    style Fingerprint fill:#fff4e1
    style Ready fill:#e1ffe8
```

## 12. User Interaction Points

```mermaid
journey
    title Plan Linear User Journey
    section Initialization
      Invoke command: 5: User
      Provide artifact: 5: User

    section Objective Clarification
      Review extracted objective: 3: User, System
      Answer open questions: 4: User
      Type 'proceed': 5: User

    section Planning
      Wait for agents: 1: System
      Review generated plan: 4: User, System

    section Quality Review
      Review readiness report: 4: User, System
      Review findings/advisories: 3: User, System
      Approve/reject mutation: 5: User

    section Mutation (if approved)
      Wait for Linear creation: 2: System
      Review created issues: 5: User, System
      Check Linear URLs: 5: User

    section Completion
      Review final report: 4: User, System
      Archive artifacts: 3: User
```

## 13. Parallel vs Sequential Processing

```mermaid
flowchart TD
    subgraph "Sequential Processing (Cannot Parallelize)"
        S1[Agent 1: Objective] --> S2[Agent 2: Decomposer]
        S2 --> S3[Agent 3: Estimation]
        S3 --> S4[Agent 4: Criteria]
        S4 --> S5[Agent 5: Hashing]
        S5 --> S6[Agent 6: Readiness]
    end

    subgraph "Parallel Processing (During Mutation)"
        P1[Agent 7: Search Issue 1]
        P2[Agent 7: Search Issue 2]
        P3[Agent 7: Search Issue 3]
        P4[Agent 7: Search Issue N]

        P1 --> Collect[Collect Results]
        P2 --> Collect
        P3 --> Collect
        P4 --> Collect
    end

    S6 --> P1
    S6 --> P2
    S6 --> P3
    S6 --> P4

    Collect --> Sequential[Agent 8: Issue Writer<br/>Sequential Creation]
    Sequential --> Final[Agent 9: Dependency Linker]

    style S1 fill:#ff9999
    style S2 fill:#ff9999
    style S3 fill:#ff9999
    style S4 fill:#ff9999
    style S5 fill:#ff9999
    style S6 fill:#ff9999
    style P1 fill:#90ee90
    style P2 fill:#90ee90
    style P3 fill:#90ee90
    style P4 fill:#90ee90
```

---

## Legend

### Color Coding

- 🔵 **Blue** (`#e1f5ff`): Input/Initialization
- 🟡 **Yellow** (`#fff4e1`): Processing/Transformation
- 🟢 **Green** (`#90ee90`): Success/Completion
- 🔴 **Red** (`#ffcccb`): Error/Failure
- 🟣 **Purple** (`#f0e8ff`): Validation/Quality
- 🟠 **Orange** (`#fff8e1`): Warning/Advisory

### Agent Numbering

1. **Agent 1**: Objective Definition
2. **Agent 2**: Issue Decomposer
3. **Agent 3**: Estimation Engine
4. **Agent 4**: Acceptance Criteria Writer
5. **Agent 5**: Hashing
6. **Agent 6**: Readiness
7. **Agent 7**: Issue Search
8. **Agent 8**: Issue Writer
9. **Agent 9**: Dependency Linker

### Exit Codes

- **0**: Success (plan created or dry run completed)
- **1**: Validation failure (bad arguments, missing config, empty artifact)
- **2**: Readiness failure (incomplete plan, missing sections)
- **3**: Mutation failure (Linear API errors, permissions, rate limits)
- **4**: Integrity violation (hash conflicts, structural duplicates)
