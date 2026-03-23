# Smart Notes - Personal Database

## Vision
A local-first smart notes app that auto-detects, auto-sorts, and consolidates notes based on user-defined patterns.

## Core Features
1. **Smart Note Creation** - Add notes with optional tags/prefixes
2. **Pattern-Based Categorization** - User defines rules (regex/prefix)
3. **Auto-Sort** - Notes auto-filed to categories based on rules
4. **Duplicate Detection** - Flag similar notes, offer to merge
5. **Category View** - Browse notes by category
6. **Search** - Full-text search across all notes

## Tech Stack
- Python + Flask (web server)
- SQLite (local database)
- Local-only (localhost only, no cloud)

## Data Model
- **Note**: id, content, created_at, category_id
- **Category**: id, name, pattern (regex), color
- **Rule**: id, pattern, target_category_id

## UI Layout
- Sidebar: Categories list
- Main: Note list or note editor
- Modal: Create note, manage rules

## Privacy
All data stays local. No cloud sync, no external connections.
