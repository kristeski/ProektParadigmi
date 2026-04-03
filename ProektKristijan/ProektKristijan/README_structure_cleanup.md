# Project structure cleanup

This copy removes redundant wrapper folders created by nested zip exports and keeps the active Django project at the repository root.

## What was changed
- Flattened the project so `manage.py`, `db.sqlite3`, `math_quiz_app/`, `quiz/`, `templates/`, and `static/` are at the top level.
- Removed editor-specific folders (`.idea/`) and Python cache folders (`__pycache__/`).
- Consolidated the active exam script into `quiz/static/quiz/js/exam.js`.
  - The latest logic from the previous layered files was preserved.
  - `take_test.html` now loads only `exam.js`.

## Clean top-level structure
- `manage.py`
- `db.sqlite3`
- `math_quiz_app/`
- `quiz/`
- `templates/`
- `static/`

No quiz functionality was intentionally removed; the goal was to keep the current working version while reducing unnecessary nesting and duplicate files.
