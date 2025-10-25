# Readiness Check Input

## Configuration
- **Enforce Sections**: true
- **Max Acceptance Criteria**: 10
- **Max Size**: M (from config)
- **Label Rules**: risk (high, medium, low), type (foundation, feature, risk, meta)

## Data Sources
- 20 issues from decomposer
- Sizes/RCS from estimation
- Acceptance criteria from criteria writer
- Hashes from hashing agent
- Objective definition with requirements, constraints, clarifications

## Validation Checklist

### Structural Completeness
- [ ] All issues have size field
- [ ] All issues have rcs field
- [ ] All issues have requirements (from initial_sections)
- [ ] All issues have acceptance_criteria

### Size Constraints
- [ ] No issues exceed max_size (M)
- [ ] Oversize flags checked

### Dependency Integrity
- [ ] No self-referencing dependencies
- [ ] All dependency IDs exist
- [ ] No circular dependencies

### Content Quality
- [ ] Acceptance criteria count ≤ max_acceptance (10)
- [ ] Glossary terms used in issues
- [ ] Section completeness (objective → requirements → criteria)

### Hash Integrity
- [ ] Plan hash present
- [ ] Artifact hashes present
- [ ] Config fingerprint present

## Expected Outcome
- ready: true/false
- findings: error and warning list
- label_assignments: type and risk labels per issue
- dependency_suggestions: potential missing dependencies
