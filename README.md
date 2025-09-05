# Online Voting System with OTP + AI-powered Resume Generator

## Quick start

1. Create and activate a virtualenv, then install deps:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Optionally set OPENAI_API_KEY and OPENAI_MODEL in .env
```

3. Run the API:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open docs at: `http://localhost:8000/docs`

## Features
- JWT auth with register/login
- OTP issuance and verification (printed to console)
- Elections, candidates, one vote per user per election
- Results tally per election
- AI resume generator (OpenAI if configured; template fallback otherwise)

## Key Endpoints
- POST `/auth/register` — create user
- POST `/auth/login` — OAuth2 password grant (username=email)
- POST `/auth/otp/request` — request OTP for a purpose (e.g., `vote`)
- POST `/auth/otp/verify` — verify an OTP for a purpose
- POST `/elections` — create an election
- GET `/elections` — list elections
- POST `/elections/{id}/candidates` — add a candidate
- GET `/elections/{id}/candidates` — list candidates
- POST `/votes` — cast a vote (requires OTP code for purpose `vote`)
- GET `/results/{id}` — get vote tallies
- POST `/resume/generate` — returns resume Markdown

## Notes
- OTP delivery is printed to server console for demo. Integrate email/SMS providers in production.
- SQLite is default. Change `DATABASE_URL` in `.env` to Postgres/MySQL for production.
- Use a strong `SECRET_KEY` and HTTPS in production.