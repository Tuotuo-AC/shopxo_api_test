"""接口响应通用断言与页面解析工具"""

import re


def assert_json_code(resp, expected_code=0, msg_contains=None):
    """校验 HTTP 200 与 ShopXO 统一的 JSON 响应码，失败时输出响应原文便于定位"""
    assert resp.status_code == 200, f"HTTP 状态码异常: {resp.status_code}, body={resp.text[:300]}"
    body = resp.json()
    assert body.get("code") == expected_code, (
        f"期望 code={expected_code}, 实际 code={body.get('code')}, msg={body.get('msg')}, body={resp.text[:300]}"
    )
    if msg_contains is not None:
        assert msg_contains in body.get("msg", ""), f"期望 msg 包含 '{msg_contains}', 实际 msg={body.get('msg')}"
    return body


def page_title(html):
    """提取页面 <title>"""
    match = re.search(r"<title>(.*?)</title>", html, re.S)
    return match.group(1).strip() if match else ""


def parse_cart_items(html):
    """解析购物车页面商品行，返回 [{'cart_id': str, 'goods_id': str, 'stock': int, 'title': str}]"""
    items = []
    rows = list(re.finditer(r'<tr[^>]*id="data-list-(\d+)"[^>]*data-goods-id="(\d+)"', html))
    for idx, match in enumerate(rows):
        end = rows[idx + 1].start() if idx + 1 < len(rows) else len(html)
        row_html = html[match.start():end]
        stock_match = re.search(r'<input[^>]*type="number"[^>]*value="(\d+)"', row_html)
        title_match = re.search(r'class="goods-title"[^>]*>(.*?)</a>', row_html, re.S)
        items.append({
            "cart_id": match.group(1),
            "goods_id": match.group(2),
            "stock": int(stock_match.group(1)) if stock_match else None,
            "title": re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else "",
        })
    return items


def parse_goods_ids_from_html(html):
    """从搜索结果/详情页 HTML 中提取去重后的商品 id 列表"""
    return list(dict.fromkeys(re.findall(r"goods/index/id/(\d+)", html)))
