from src.client import create_client

SYSTEM_PROMPT = """你是一个意图分类器。判断用户输入属于哪种意图，只输出一个词：

- "record"：用户在录入业务数据（包含店名、客户、服务项目、业绩等）
- "query"：用户在提问或查询（如"查一下..."、"本月业绩..."、"张三消费了多少"）

只输出 record 或 query，不要输出任何其他内容。"""


def detect_intent(text: str, api_key: str, base_url: str, model: str) -> str:
    """Return 'record' or 'query'."""
    client = create_client(api_key, base_url)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        temperature=0,
    )
    result = response.choices[0].message.content.strip().lower()
    if result not in ("record", "query"):
        # Default to record for ambiguous input
        return "record"
    return result
