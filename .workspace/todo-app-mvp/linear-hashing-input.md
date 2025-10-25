# Hashing Input

## Mode
compute

## Configuration
- **Include Issue Hashes**: true
- **Issue Hash Fields**: id, provisional_title, category, deps, size, rcs, acceptance_criteria

## Data Sources
- Objective definition output: artifact raw/normalized hashes
- Issue decomposer output: issues with id, provisional_title, category, deps
- Estimation engine output: size, rcs per issue
- Acceptance criteria writer output: acceptance_criteria per issue
- Config file: for config fingerprint

## Normalization Rules
1. Whitespace normalization for artifact.raw
2. Lexicographic sorting for deps arrays
3. Issues sorted by provisional_title then id before hashing
4. Hash = sha256(JSON.stringify(sorted_fields))
5. Plan hash = sha256(concat(sorted issue hashes + config fingerprint))

## Duplicate Detection
- Check for duplicate issue IDs
- Check for structural duplicates (same hash, different IDs)
