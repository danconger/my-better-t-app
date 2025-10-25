# Linear Issue Search Input

## Configuration
- **Project ID**: test-todo-app-project-590e62ba2ec8
- **Search Mode**: both (exact + semantic)
- **Confidence Threshold**: 0.8
- **Total Issues to Search**: 20

## Search Strategy
For each of the 20 planned issues, search Linear project for potential duplicates using:
1. Exact title matching (case-insensitive)
2. Technical term matching (auth, schema, IndexedDB, sync, etc.)
3. Semantic similarity analysis

## Issues to Search
1. ISS-001: Design and implement database schema for tasks, lists, and users
2. ISS-002: Integrate better-auth with organization plugin
3. ISS-003: Set up offline-first IndexedDB storage layer
4. ISS-004: Build user authentication flow with registration and login
5. ISS-005: Create default lists initialization (Inbox, Today, Completed)
6. ISS-006: Implement inline task creation with keyboard shortcuts
7. ISS-007: Implement task completion toggle with animation
8. ISS-008: Build list management CRUD operations
9. ISS-009: Add due date management to tasks
10. ISS-010: Implement drag-and-drop task reordering between lists
11. ISS-011: Build Today view with due today and overdue task filtering
12. ISS-012: Build Upcoming view with day/week grouping
13. ISS-013: Add completed tasks visibility toggle
14. ISS-014: Implement task progress counter display
15. ISS-015: Create empty state components for lists and tasks
16. ISS-016: Implement minimal single-column UI layout
17. ISS-017: Build offline-first sync engine with last-write-wins
18. ISS-018: Optimize performance to meet <1.5s task creation and <2s load targets
19. ISS-019: Validate multi-device sync with conflict scenarios
20. ISS-020: End-to-end onboarding flow validation

## Technical Terms
- better-auth, IndexedDB, SQLite, Drizzle
- offline-first, sync, conflict resolution, last-write-wins
- CRUD, authentication, organization, multi-tenant
- drag-and-drop, keyboard shortcuts, animations
- performance, optimization, validation

## Expected Outcome
- List of existing issues with confidence scores
- High confidence duplicates (>0.9) to skip
- Medium confidence duplicates (0.8-0.9) to review
- Recommendations for issue creation
