import os
import sys

from db.database import execute_query, init_db, save_record
from src.intent import detect_intent
from src.parser import parse_business_text
from src.query import generate_sql

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-v4-flash"


def main():
    api_key = os.environ.get("OPENAI_API_KEY", "sk-a834619716c7475a856b7fa86428cc1d")
    base_url = os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL)
    model = os.environ.get("MODEL", DEFAULT_MODEL)

    init_db()
    print(" salon AI assistant (type 'quit' to exit)")
    print("-" * 40)

    while True:
        try:
            print("\nInput:")
            lines = []
            while True:
                line = input()
                if line.strip() == "":
                    break
                lines.append(line)
            text = "\n".join(lines).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not text:
            continue
        if text.lower() == "quit":
            print("Bye!")
            break

        try:
            intent = detect_intent(text, api_key, base_url, model)
        except Exception as e:
            print(f"Intent detection failed: {e}", file=sys.stderr)
            continue

        if intent == "query":
            _handle_query(text, api_key, base_url, model)
        else:
            _handle_record(text, api_key, base_url, model)


def _handle_record(text, api_key, base_url, model):
    try:
        print("Parsing...")
        data = parse_business_text(text, api_key, base_url, model)
        record_id = save_record(data)
        print(f"Record saved (id={record_id})")
        print(f"  Store: {data.get('store_name')} / {data.get('department')}")
        print(f"  Date:  {data.get('date')}")
        for order in data.get("orders", []):
            items = ", ".join(i["item_name"] for i in order.get("service_items", []))
            print(f"  Customer: {order.get('customer_name')} | Items: {items}")
    except Exception as e:
        print(f"Record failed: {e}", file=sys.stderr)


def _handle_query(text, api_key, base_url, model):
    try:
        print("Generating query...")
        sql = generate_sql(text, api_key, base_url, model)
        print(f"SQL: {sql}")
        columns, rows = execute_query(sql)
        if not rows:
            print("No results found.")
            return
        # Format as table
        widths = [len(c) for c in columns]
        for row in rows:
            for i, val in enumerate(row):
                widths[i] = max(widths[i], len(str(val)))
        header = " | ".join(c.ljust(widths[i]) for i, c in enumerate(columns))
        sep = "-+-".join("-" * w for w in widths)
        print(header)
        print(sep)
        for row in rows:
            line = " | ".join(str(val).ljust(widths[i]) for i, val in enumerate(row))
            print(line)
        print(f"\n({len(rows)} rows)")
    except ValueError as e:
        print(f"Unsafe SQL blocked: {e}", file=sys.stderr)
    except Exception as e:
        print(f"Query failed: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
