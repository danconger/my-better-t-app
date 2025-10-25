# Acceptance Criteria Writer Input

## Configuration
- **Style**: Concise
- **Criteria Range**: 3-7 per issue (2-5 for foundation if limited scope)
- **Format**: Observable, testable, binary criteria

## Project Objectives
Build a minimal, fast, cross-platform todo app that enables users to capture, organize, and complete tasks with zero learning curve and offline-first reliability

## Key Constraints
- Flat schema for clarity and speed
- Last-write-wins conflict resolution
- Default lists: Inbox, Today, Completed
- Zero learning curve MVP
- Performance: <1.5s task creation, <2s app load

## Clarifications Applied
1. Users must create account using better-auth before adding tasks
2. Use last-write-wins conflict resolution strategy

## Issues to Enrich
20 issues from decomposer (ISS-001 through ISS-020)

## Glossary Terms
- Cognitive Overhead
- IndexedDB
- Offline-First
- MVP
- Task Paralysis
