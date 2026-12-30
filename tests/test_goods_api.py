# tests/test_goods_api.py
from pathlib import Path

import pytest
import yaml

from utils.assert_util import assert_json_code, parse_goods_ids_from_html, page_title

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "goods_data.yaml"
GOODS_DATA = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8"))


class TestGoodsApi:
    @pytest.mark.parametrize("case", GOODS_DATA["search_cases"], ids=lambda c: c["case"])
    def test_search_goods(self, goods_api, case):
        """商品搜索数据驱动：存在商品返回 code=0 与 HTML 列表，无结果返回 code=-100"""
        resp = goods_api.search_goods(case["keyword"])
        assert resp.status_code == 200
        body = resp.json()

        if case["exists"]:
            assert body["msg"] == "处理成功"
            assert body["data"]["total"] > 0
            assert body["data"]["page_total"] >= 1
            assert isinstance(body["data"]["data"], str) and body["data"]["data"].strip()
            if case["expected_in_html"]:
                assert case["expected_in_html"] in body["data"]["data"]
        else:
            assert body["code"] == -100
            assert body["msg"] == "没有更多数据啦"
            assert not body["data"], "无结果时 data 应为空"

    def test_search_result_contains_goods_id(self, goods_api):
        """搜索结果 HTML 中可提取商品 ID，用于接口关联（购物车/商品详情）"""
        resp = goods_api.search_goods("手机")
        body = assert_json_code(resp)
        goods_ids = parse_goods_ids_from_html(body["data"]["data"])
        assert goods_ids, "搜索结果中未解析到商品 ID"
        assert all(gid.isdigit() for gid in goods_ids)

    def test_str_to_ascii_encoding(self, goods_api):
        """校验 ShopXO StrToAscii 编码规则：逐字节 hex 两位交换后转大写"""
        assert goods_api._str_to_ascii("A") == "14"
        # "中" UTF-8 = E4 B8 AD -> 交换后 4E 8B DA
        assert goods_api._str_to_ascii("中") == "4E8BDA"

    def test_goods_detail_success(self, goods_api, config):
        """商品详情：有效商品 ID 返回对应商品标题与加购入口"""
        goods_id = config["test_data"]["valid_goods_id"]
        resp = goods_api.goods_detail(goods_id)
        assert resp.status_code == 200
        title = page_title(resp.text)
        assert title and "演示站点" not in title, f"商品详情标题异常: {title}"
        assert "加入购物车" in resp.text
        assert str(goods_id) in parse_goods_ids_from_html(resp.text)

    def test_goods_detail_not_exist(self, goods_api, config):
        """商品详情：不存在的商品 ID 返回资源不存在提示"""
        goods_id = config["test_data"]["invalid_goods_id"]
        resp = goods_api.goods_detail(goods_id)
        assert resp.status_code == 200
        assert "资源不存在或已被删除" in resp.text
