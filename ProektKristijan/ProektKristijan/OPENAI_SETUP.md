# OpenAI grading setup

## 1) Add open questions in the admin
Create at least 5 entries in **OpenQuestion** and fill in:
- prompt text
- expected final answer
- sample solution (recommended)
- grading rubric (recommended)

## 2) Configure the API key on the server
This project reads the key from the server environment.

### PowerShell
```powershell
setx OPENAI_API_KEY "your_api_key_here"
setx OPENAI_MODEL "gpt-4o-mini"
```

Restart the terminal after running `setx`.

## 3) Run migrations
```powershell
py manage.py migrate
```

## 4) Start the server
```powershell
py manage.py runserver
```

## Notes
- If `OPENAI_API_KEY` is missing or the API call fails, the app falls back to a very basic exact-answer comparison using the expected final answer.
- The leaderboard now compares users by **percentage success**, so older 20-question attempts and newer 25-question attempts remain comparable.
