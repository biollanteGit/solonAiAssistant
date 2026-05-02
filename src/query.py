import json
import re
from src.client import create_client

SYSTEM_PROMPT = """你是一个 SQL 生成助手。根据用户的自然语言查询请求，生成一条 SQLite SELECT 语句，并用一句话描述你在查什么。

数据库表结构：
- daily_record(id, store_name, department, record_date, total_performance, order_count)
- customer_order(id, record_id, customer_name, staff_id, satisfaction, membership_discount, customer_type, performance_amount)
- service_item(id, order_id, item_name, package_price, package_total_count, remaining_count)

关联：customer_order.record_id → daily_record.id, service_item.order_id → customer_order.id

规则：
- 只能生成 SELECT 语句
- 日期格式为 YYYY-MM-DD
- 不要加分号
- 输出 JSON 格式：{"sql": "SELECT ...", "desc": "简要中文描述查询内容，15字以内"}
- 不要加 markdown 格式"""


_BLOCKED_PATTERNS = [
    r"\bDROP\b", r"\bDELETE\b", r"\bINSERT\b", r"\bUPDATE\b",
    r"\bALTER\b", r"\bCREATE\b", r"\bTRUNCATE\b", r"\bATTACH\b",
    r"\bDETACH\b", r"\bREPLACE\b", r"\bPRAGMA\b",
    r";", r"--", r"/\*", r"\*/",
]


def _validate_sql(sql: str) -> bool:
    upper = sql.upper().strip()
    if not upper.startswith("SELECT"):
        return False
    for pattern in _BLOCKED_PATTERNS:
        if re.search(pattern, upper):
            return False
    return True


def generate_sql(question: str, api_key: str, base_url: str, model: str) -> dict:
    """Generate a safe SELECT SQL and description from a natural language question."""
    client = create_client(api_key, base_url)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        temperature=0,
    )
    content = response.choices[0].message.content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        content = content.rsplit("```", 1)[0]

    data = json.loads(content.strip())
    sql = data["sql"].strip()

    if not _validate_sql(sql):
        raise ValueError(f"Generated SQL failed safety validation: {sql}")
    return {"sql": sql, "desc": data.get("desc", "")}
