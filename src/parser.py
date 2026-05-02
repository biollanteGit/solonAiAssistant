import json
from src.client import create_client

SYSTEM_PROMPT = """你是一个美容美发行业的数据提取助手。用户会给你一段业务营收文本，请将其提取为以下 JSON 格式，不要输出任何其他内容：

{
  "store_name": "店名",
  "department": "部门",
  "date": "YYYY-MM-DD",
  "total_performance": 日总业绩(数字, 如"业绩：10000", 如无则null),
  "order_count": 日客单数(数字, 如"客单：100", 如无则null),
  "orders": [
    {
      "customer_name": "客户姓名",
      "performance_amount": 业绩金额(数字, 如无则null),
      "service_items": [
        {
          "item_name": "项目名称",
          "package_price": 套餐价格(数字, 无则null),
          "package_total_count": 套餐总次数(数字, 无则null),
          "remaining_count": 剩余次数(数字, 无则null)
        }
      ],
      "staff_id": "服务人员编号",
      "satisfaction": "满意度",
      "membership_discount": "会员卡折扣",
      "customer_type": "客户类型(新客/老客等)"
    }
  ]
}

规则：
- 日期要转为 YYYY-MM-DD 格式，年份默认为当前年份
- 价格和次数必须为数字类型，没有的填 null
- 如果文本中有多个客单，放在 orders 数组里
- 缺失字段填 null
- "今日服务项目"格式为"项目名 价格/总次 余次数"时分别对应 package_price, package_total_count, remaining_count
- 如果项目只有名称没有价格和次数(如"理发""烫发")，package_price/package_total_count/remaining_count 填 null"""


def parse_business_text(text: str, api_key: str, base_url: str, model: str) -> dict:
    """Call LLM to parse business text into structured JSON."""
    client = create_client(api_key, base_url)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        temperature=0,
    )
    content = response.choices[0].message.content
    # Strip markdown code fences if present
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        content = content.rsplit("```", 1)[0]
    return json.loads(content)
