# SUVUS

SUVUS is an independent, Turkish-first AI agent project. It is separate from NOVA TEAM.

## Current stage
This repository starts with a small FastAPI service and a web chat interface. The service exposes a stable API so an AI model provider and additional tools can be connected later.

**Important:** A real language model needs either a configured model provider or a locally hosted model. Internet access alone does not provide free, unlimited model inference. Never commit API keys or passwords.

## Run locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open `http://127.0.0.1:8000` for the interface and `http://127.0.0.1:8000/docs` for API documentation.

## Environment
Copy `.env.example` to `.env` and configure an OpenAI-compatible endpoint if you have one. Keep secrets out of GitHub.

## API
- `GET /api/health` — service status
- `POST /api/chat` — send a message

## Safety
SUVUS does not execute arbitrary shell commands or make purchases. Tool execution must be explicitly implemented with scoped permissions and user confirmation.
