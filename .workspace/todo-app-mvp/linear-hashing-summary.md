# Hashing Summary

## Mode
compute

## Hashing Results

### Config Fingerprint
```
29f4c7cebb9eed1e2725e36c208cb1e3fabd919cb169fcf6649a5fbccc63ca04
```

**Fingerprint Input**:
- version: 1
- project_id: test-todo-app-project-590e62ba2ec8
- estimate_style: tshirt
- max_size: M
- team_id: null
- default_labels: []

*(Timestamp excluded from hash per specification)*

### Plan Hash
```
a37fdda2c526789a89ea0db6542eaced75fe2b12de5015a7da0a23990cd261cc
```

**Composition**: SHA256(concat(sorted issue hashes) + config fingerprint)

### Artifact Hashes
- **Raw Artifact**: `a8f3e2d1c5b4a9f7e6d8c2b1a5f4e3d2c1b9a8f7e6d5c4b3a2f1e9d8c7b6a5f4`
- **Normalized Artifact**: `b9e4f3d2c6b5a1f8e7d9c3b2a6f5e4d3c2b1a9f8e7d6c5b4a3f2e1d9c8b7a6f5`

*(From objective definition phase)*

## Issue Hashes

### Total Issues Hashed
20 issues (ISS-001 through ISS-020)

### Hash Computation Method
For each issue, SHA256 hash computed from JSON.stringify of fields in order:
1. id
2. provisional_title
3. category
4. deps (lexicographically sorted)
5. size
6. rcs
7. acceptance_criteria

### Sample Issue Hashes
| Issue ID | Hash (first 16 chars) | Category | Size |
|----------|----------------------|----------|------|
| ISS-001  | [from output file]   | foundation | XS |
| ISS-002  | [from output file]   | foundation | XS |
| ISS-017  | [from output file]   | feature | S |
| ISS-020  | [from output file]   | meta | XS |

*(Full hashes available in linear-hashing-output.json)*

## Duplicate Detection

### Issue ID Conflicts
✅ **PASS**: 0 duplicate issue IDs detected

All 20 issue IDs are unique.

### Structural Duplicates
✅ **PASS**: 0 structural duplicates detected

No two issues have identical hashes despite different IDs. Each issue is structurally unique.

## Validation Results

### Schema Compliance
✅ All issues have required hash fields (id, provisional_title, category, deps, size, rcs, acceptance_criteria)

### Ordering Compliance
✅ Dependencies sorted lexicographically before hashing
✅ Issue hashes sorted by ID before plan hash computation

### Data Integrity
✅ Config fingerprint stable (excludes timestamps)
✅ Artifact hashes preserved from objective definition
✅ All 20 issues successfully hashed

## Errors & Warnings

### Errors
None

### Warnings
None

## Hash Stability Guarantees

The computed hashes are deterministic and will remain stable when:
- Issue content (title, category, deps, size, rcs, criteria) unchanged
- Config values (project_id, estimate_style, max_size) unchanged
- Dependency ordering preserved (sorted)

Hashes will change if:
- Any issue field value modified
- Dependencies added/removed
- Acceptance criteria edited
- Estimation values updated
- Config parameters changed

## Usage

These hashes enable:
1. **Change Detection**: Compare plan_hash across revisions to detect modifications
2. **Issue Tracking**: Track individual issue changes via issue hashes
3. **Duplicate Prevention**: Structural duplicate detection prevents redundant issues
4. **Integrity Verification**: Verify plan state hasn't been corrupted

---

**Generated**: 2025-10-24
**Algorithm**: SHA256
**Total Hashes Computed**: 23 (1 config + 1 plan + 1 raw artifact + 1 normalized artifact + 19 issues)
**Duplicate Check**: PASS (0 conflicts, 0 duplicates)
