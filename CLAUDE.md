# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CLI tool that parses salon/beauty business text into structured SQLite data via an LLM. Uses the `openai` Python SDK against any OpenAI-compatible API (default: DeepSeek).

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run with direct text
OPENAI_API_KEY=xxx python main.py "业务文本..."

# Run with a text file
OPENAI_API_KEY=xxx python main.py input.txt

# Run with piped input
echo "文本" | OPENAI_API_KEY=xxx python main.py

# Use a different API endpoint/model
python main.py --base-url https://api.openai.com/v1 --model gpt-4o input.txt
```

No test framework or linter is configured yet.

## Architecture

Three modules, single-file each:

- **`main.py`** — CLI entry point (argparse). Reads input from arg, file, or stdin, then orchestrates parsing and saving.
- **`src/parser.py`** — Calls the LLM with a Chinese system prompt that extracts structured JSON (store name, department, date, customer orders with service items). Strips markdown code fences from the response.
- **`db/database.py`** — SQLite with WAL mode and foreign keys. Three tables: `daily_record` → `customer_order` → `service_item` (one-to-many hierarchy). DB file lives at `db/salon.db`.

## Key Details

- The LLM prompt is in Chinese; parsed fields are Chinese strings. Keep the prompt and field names in sync when modifying.
- `OPENAI_API_KEY` env var is required. The `--base-url` flag allows switching API providers without code changes.
- `requirements.txt` only lists `openai>=1.0.0`. Python 3.12+ (uses `X | None` union syntax).
