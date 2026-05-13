# it-assistant-api

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A FastAPI backend that wraps the Anthropic Claude API to provide an IT helpdesk Q&A endpoint.

## Architecture

```
Client (curl, app, chatbot)
    |
    v
FastAPI (auth, rate limit, logging)
    |
    v
Anthropic Claude API
```

## Features

- Rate limiting per client IP
- Structured request logging with JSON output
- Streaming responses via Server-Sent Events
- Optional API key authentication
- Docker deployment ready

## Quick Start

### Local

```bash
git clone https://github.com/S3nna13/it-assistant-api.git
cd it-assistant-api
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Docker

```bash
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY
docker compose up -d
```

## API Reference

### GET /health

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "model": "claude-sonnet-4-20250514",
  "version": "1.0.0",
  "uptime_seconds": 123.45
}
```

### POST /ask

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Outlook keeps crashing on startup",
    "context": "Windows 11, Office 365",
    "category": "email"
  }'
```

Response:
```json
{
  "answer": "1. Open Outlook in Safe Mode...",
  "model": "claude-sonnet-4-20250514",
  "input_tokens": 45,
  "output_tokens": 120,
  "request_id": "uuid-here"
}
```

### POST /ask/stream

```bash
curl -X POST http://localhost:8000/ask/stream \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I reset a user password in Azure AD?"}'
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key (required) | - |
| `MODEL` | Claude model identifier | `claude-sonnet-4-20250514` |
| `MAX_TOKENS` | Max tokens per response | `1024` |
| `RATE_LIMIT_PER_MINUTE` | Requests per minute per IP | `30` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `APP_NAME` | App title | `IT Assistant API` |
| `API_KEY` | Optional endpoint protection key | - |

## Testing

```bash
pytest tests/
```

## Deployment

For production, run behind a reverse proxy (nginx, Caddy) with HTTPS:

```bash
# Using gunicorn
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## License

MIT License — see [LICENSE](LICENSE)
