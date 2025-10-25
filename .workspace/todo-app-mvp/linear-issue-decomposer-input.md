# Issue Decomposer Input

## Source Objective
Build a minimal, fast, cross-platform todo app that enables users to capture, organize, and complete tasks with zero learning curve and offline-first reliability

## Requirements (26 total)
1. 80% of users complete first task within 2 minutes of sign-up
2. Add tasks inline via input bar or shortcut key (Cmd+N)
3. Adding a task is non-blocking — user can immediately add the next one
4. Allow users to toggle between hiding or showing completed tasks
5. App load time: <2s on 3G connection
6. Background sync when reconnected
7. Completed tasks visually differentiate (gray out + subtle check animation)
8. Create and organize tasks in seconds, not minutes
9. Display remaining vs. completed count in Today view for motivation
10. Each task has fields for title, optional due date, and list
11. Each task optionally includes a due date
12. Empty states encourage usage (Add your first task)
13. Lists persist across sessions and sync across devices
14. Minimal network calls for low data consumption
15. No data loss when switching between devices
16. Offline-first design using IndexedDB or local cache
17. One-click checkbox toggling with subtle animation feedback
18. Tasks are easily dragged between lists
19. Tasks without due dates remain in Inbox
20. Time to first task added: <1.5s
21. Today auto-populates tasks due today or overdue
22. Upcoming groups tasks by day/week
23. Users can create, rename, and delete lists
24. Users must create account using better-auth before adding tasks
25. Use better-auth organization plugin for multi-tenant support

## Constraints
- Avoid nested subtasks or attachments in v1
- Default lists: Inbox, Today, Completed
- Defer custom recurrence patterns to v2
- Keep schema flat for clarity and speed
- Last-write-wins conflict resolution for offline sync conflicts
- Launch a clean MVP with zero learning curve
- Minimal icons, keyboard-friendly interface
- Neutral color palette
- Simple recurrence settings: daily, weekly, monthly
- Single-column layout focused on task text input
- Subtle micro-interactions for add/complete actions

## Clarifications
1. **Q:** Should users create an account before adding tasks?
   **A:** Yes, users should create an account before adding tasks using better-auth with organization plugin support

2. **Q:** How to handle conflicts when editing same list offline?
   **A:** Use last-write-wins conflict resolution strategy

## Sequencing Principles
1. Foundation before features
2. Core data models before UI
3. Authentication before data access
4. Local storage before sync
5. Basic CRUD before advanced views
6. Performance constraints validated throughout
