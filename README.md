# AI Support Bot — Telegram Customer Support with Gemini

![Python](https://img.shields.io/badge/python-3.12-blue)
![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0)
![CI](https://github.com/Amirm227/ai-support-bot/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green)

A production-shaped customer-support bot for online stores. It answers common
questions instantly from a FAQ knowledge base, tracks orders, escalates to a
human agent with a ticket, and falls back gracefully when the AI provider is
unavailable — in English and Persian.

Built by [Amirmahdi Kangarani](https://github.com/Amirm227) as a portfolio
project demonstrating clean architecture, async Python, and real test coverage.

## Features

- **FAQ-first answers (RAG-lite)** — TF-IDF keyword retrieval over a JSON
  knowledge base; confident matches never call the AI (fast, free, exact).
  An optional embedding model can re-rank the shortlist.
- **AI answers with guardrails** — Gemini by default, OpenAI swappable behind
  a provider interface; the model only sees retrieved store facts and is told
  never to invent prices or policies.
- **Order tracking** — send an order code (`MD-1001`) anywhere in a message
  and get status/ETA; demo data included, repository is swappable for a real API.
- **Human handoff** — one tap creates a support ticket in the database and
  notifies the support chat.
- **Admin panel** — `/stats`, `/tickets`, `/broadcast` for configured admin ids.
- **Conversation memory** — bounded per-user history passed to the AI.
- **Multilingual** — automatic EN/FA detection; UI strings and FAQ answers in both.
- **Rate limiting** — per-user sliding window against spam and API-cost abuse.
- **Graceful degradation** — if the AI is down, users get the best FAQ answer
  or a clear message with a human-handoff button, never a crash.
- Typing indicators, inline keyboards, structured JSON logging (structlog).

## Architecture

```mermaid
flowchart TD
    U[Telegram user] -->|message / callback| H[aiogram handlers]
    H --> CS[ChatService]
    CS --> RL[Rate limiter]
    CS --> ORD[Order service]
    CS --> FAQ[FAQ index<br/>TF-IDF + optional embeddings]
    CS -->|low confidence| AI[AiProvider interface]
    AI --> GEM[Gemini]
    AI -.fallback.-> OAI[OpenAI]
    CS --> MEM[Conversation memory]
    H --> DB[(SQLite / SQLAlchemy async<br/>users · messages · tickets)]
    H -->|handoff| SUP[Support chat]
    ADM[Admin] -->|/stats /broadcast| H
```

Layers are kept separate on purpose: handlers only translate Telegram updates,
services hold the business logic (and are unit-tested without Telegram), and
repositories are the only code that touches the database.

```
src/support_bot/
├── ai/          # provider interface + Gemini / OpenAI implementations
├── bot/         # aiogram wiring, keyboards, handlers (start/chat/orders/admin/handoff)
├── db/          # SQLAlchemy models + repositories
├── services/    # chat orchestration, FAQ retrieval, orders, memory, rate limit, language
├── data/        # faq.json, orders.json (demo data)
├── config.py    # pydantic-settings
└── logging.py   # structlog setup
tests/           # pytest suite for services, chat flow, repositories, config
```

## Quick start

```bash
git clone https://github.com/Amirm227/ai-support-bot.git
cd ai-support-bot
python -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env   # set BOT_TOKEN and GEMINI_API_KEY
python -m support_bot
```

You need a bot token from [@BotFather](https://t.me/BotFather) and a free
Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).
No AI key? The bot still runs: FAQ and order answers work, open questions get
the graceful fallback with human handoff.

### Docker

```bash
cp .env.example .env   # fill in tokens
docker compose up --build
```

## Configuration

| Variable | Required | Description |
|---|---|---|
| `BOT_TOKEN` | yes | Telegram bot token from BotFather |
| `AI_PROVIDER` | no | `gemini` (default) or `openai` |
| `GEMINI_API_KEY` | for AI | Google AI Studio key |
| `OPENAI_API_KEY` | optional | Enables OpenAI provider / fallback |
| `ADMIN_IDS` | no | Comma-separated Telegram ids for `/stats`, `/broadcast` |
| `SUPPORT_CHAT_ID` | no | Chat receiving handoff tickets (defaults to first admin) |
| `DATABASE_URL` | no | SQLAlchemy async URL (SQLite by default) |
| `SHOP_NAME` | no | Store name used in prompts and greetings |
| `RATE_LIMIT_MESSAGES` | no | Messages per window per user (default 20/60s) |

## Commands

| Command | Who | What |
|---|---|---|
| `/start` | everyone | Welcome message + main menu |
| `/track MD-1001` | everyone | Order status |
| `/human` | everyone | Create a support ticket |
| `/stats` | admins | Users / messages / open tickets |
| `/tickets` | admins | List open tickets |
| `/broadcast <text>` | admins | Message all known users |

## Development

```bash
pip install -e ".[dev]"
make check        # ruff + mypy (strict) + pytest
```

CI runs the same checks on every push (see `.github/workflows/ci.yml`).

## Screenshots

> _Screenshots coming soon: `/start` menu, FAQ answer, order tracking,
> human handoff, and the admin `/stats` view._

| Start menu | Order tracking | Human handoff |
|---|---|---|
| _placeholder_ | _placeholder_ | _placeholder_ |

## Roadmap

- Webhook mode behind a reverse proxy (long polling is used for simplicity)
- Vector-store retrieval (pgvector/Qdrant) as the FAQ grows
- Admin reply-from-ticket flow and ticket closing
- Postgres via `DATABASE_URL` (already supported by SQLAlchemy)

## License

MIT — see [LICENSE](LICENSE).
