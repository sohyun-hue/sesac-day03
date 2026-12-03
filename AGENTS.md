# Repository Guidelines

## Project Structure & Modules

- `index.html` is the single-file personal introduction site; keep its CSS and markup together unless requirements change.
- `requirements.md` records the current page content and acceptance checklist.
- `interview/chat.py` is the terminal interview chatbot. `error-practice/broken.py` is a small Python debugging exercise.
- `todo/` contains the to-do app requirements, design, and manual input checklist. `resume/samples/` holds sample documents for a future resume tool.
- `docs/` contains practice materials. The README describes planned `collect/` scripts; add generated CSVs to `.gitignore` before collecting data.

## Build, Test, and Development Commands

- `python3 -m http.server 8000` serves the site from the repository root at `http://localhost:8000`; stop it with `Ctrl+C`.
- `uv run --with requests --with python-dotenv python interview/chat.py` runs the chatbot without creating a project manifest. Set `UPSTAGE_API_KEY` in the root `.env` first.
- When `todo/app.py` is implemented, follow its requirements: `uv run streamlit run todo/app.py`.
- No shared build, test, or lint command is configured. Use the relevant checklist and verify changes manually.

## Coding Style & Naming

- Python: use four-space indentation, descriptive `snake_case` names, and small functions with clear responsibilities.
- HTML/CSS: keep the page semantic and accessible, use two-space indentation to match `index.html`, and preserve its responsive layout.
- No formatter or linter is configured. Avoid adding dependencies unless the task requires them.

## Testing Guidelines

- For `index.html`, check the page in a browser at desktop and narrow widths, test navigation links, and compare it with `requirements.md`.
- For the chatbot, verify API-key loading, follow-up questions that reflect prior answers, and exit with `종료`.
- For the to-do app, use `todo/check-inputs.md` and confirm persistence after restarting it. No automated test suite or coverage threshold exists.

## Commits & Pull Requests

Recent commits use short, descriptive Korean subjects (for example, `2단계 요구사항 체크리스트로 다시 만든 자기소개 페이지`); keep that style and state the outcome. There is no PR template. Include a concise summary, manual verification performed, and screenshots for visible page changes. Link or name the relevant requirements when applicable.

## Security & Configuration

Keep API keys in the root `.env` as `UPSTAGE_API_KEY=...`. `.env` is ignored by Git; never commit or print its contents. Keep local databases and generated data out of commits as well.

## Agent Instructions

- Write responses and commit messages in Korean.
- Read the requirements file named in the request before starting work.
- When work is complete, report each checklist item as yes or no.
- Do not invent details that are absent from the requirements.
- Never write API keys or passwords into files.
