# tests/test_order_api.py
from pathlib import Path

import pytest
import yaml

from utils.assert_util import parse_cart_items, page_title

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "order_data.yaml"
ORDER_DATA = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8"))


class TestOrderApi:
    def test_checkout_requires_login(self, order_api):
        """未登录访问结算入口应跳转登录页"""
        resp = order_api.checkout("0")
        assert resp.status_code == 200
        assert "user/logininfo.html" in resp.url

    def test_checkout_success(self, logged_order_api, logged_cart_api):
        """结算入口：携带购物车行 id 进入订单确认页，校验商品与提交表单"""
        items = parse_cart_items(logged_cart_api.cart_list().text)
        assert items, "前置条件：购物车中至少有一件商品"
        cart_id = items[0]["cart_id"]

        resp = logged_order_api.checkout(cart_id)
        assert resp.status_code == 200
        assert "订单确认" in page_title(resp.text), f"未进入订单确认页: {page_title(resp.text)}"
        assert 'action="' in resp.text and '?s=buy/add.html' in resp.text
        assert f'name="ids" value="{cart_id}"' in resp.text

    @pytest.mark.parametrize("case", ORDER_DATA["invalid_checkout_cases"], ids=lambda c: c["case"])
    def test_checkout_invalid_params(self, logged_order_api, case):
        """结算入口：非法 cart_id / buy_type 返回参数错误提示"""
        resp = logged_order_api.checkout(case["ids"], buy_type=case["buy_type"])
        assert resp.status_code == 200
        assert case["expected_tip"] in resp.text

    def test_order_list_requires_login(self, order_api):
        """未登录访问我的订单页应跳转登录页"""
        resp = order_api.order_list()
        assert "user/logininfo.html" in resp.url

    def test_order_list_success(self, logged_order_api):
        """登录态访问我的订单页"""
        resp = logged_order_api.order_list()
        assert resp.status_code == 200
        assert "我的订单" in page_title(resp.text)

    # 说明：按需求不覆盖支付流程，也不调用 submit_order 产生真实订单；
    # OrderApi.submit_order 仅保留封装，供需要时在隔离环境手工验证。
