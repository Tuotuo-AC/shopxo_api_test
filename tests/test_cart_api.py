# tests/test_cart_api.py
from pathlib import Path

import pytest
import yaml

from utils.assert_util import assert_json_code, parse_cart_items

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "cart_data.yaml"
CART_DATA = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8"))


class TestCartApi:
    # ---------- 鉴权校验 ----------
    def test_cart_list_requires_login(self, cart_api):
        """未登录访问购物车页面应跳转登录页"""
        resp = cart_api.cart_list()
        assert resp.status_code == 200
        assert "user/logininfo.html" in resp.url

    def test_cart_add_requires_login(self, cart_api, config):
        """未登录添加购物车返回登录失效 code=-400"""
        resp = cart_api.cart_add(config["test_data"]["valid_goods_id"], 1)
        assert_json_code(resp, -400, "登录失效，请重新登录")

    def test_cart_delete_requires_login(self, cart_api):
        """未登录删除购物车返回登录失效 code=-400"""
        resp = cart_api.cart_delete(1)
        assert_json_code(resp, -400, "登录失效，请重新登录")

    def test_cart_stock_requires_login(self, cart_api, config):
        """未登录修改购物车数量返回登录失效 code=-400"""
        resp = cart_api.cart_stock(1, config["test_data"]["valid_goods_id"], 1)
        assert_json_code(resp, -400, "登录失效，请重新登录")

    # ---------- 正向流程 ----------
    def test_add_cart_and_verify(self, logged_cart_api, cart_snapshot, config):
        """加入购物车：校验响应码，并通过购物车列表验证商品与数量变化"""
        goods_id = config["test_data"]["valid_goods_id"]
        before_total = sum(i["stock"] or 0 for i in cart_snapshot)

        resp = logged_cart_api.cart_add(goods_id=goods_id, goods_number=1)
        body = assert_json_code(resp, 0, "加入成功")
        assert isinstance(body["data"], int), "加入成功应返回购物车总件数"

        items = parse_cart_items(logged_cart_api.cart_list().text)
        assert any(i["goods_id"] == str(goods_id) for i in items), "购物车中未出现该商品"
        assert sum(i["stock"] or 0 for i in items) == before_total + 1, "购物车商品总数量未正确增加"

    def test_delete_cart_item(self, logged_cart_api, cart_snapshot, config):
        """删除购物车：先新增商品拿到 cart_id，再删除并验证列表不再包含该行"""
        goods_id = config["test_data"]["valid_goods_id"]
        before_ids = {item["cart_id"] for item in cart_snapshot}
        assert_json_code(logged_cart_api.cart_add(goods_id=goods_id, goods_number=1), 0, "加入成功")

        after_items = parse_cart_items(logged_cart_api.cart_list().text)
        new_items = [i for i in after_items if i["cart_id"] not in before_ids]
        assert new_items, "未找到新增的购物车行"
        cart_id = new_items[0]["cart_id"]

        body = assert_json_code(logged_cart_api.cart_delete(cart_id), 0, "删除成功")
        assert isinstance(body["data"], int), "删除成功应返回剩余商品数量"
        assert cart_id not in {i["cart_id"] for i in parse_cart_items(logged_cart_api.cart_list().text)}

    def test_update_cart_stock(self, logged_cart_api, cart_snapshot):
        """修改购物车数量：校验响应中的商品信息与列表中的数量"""
        assert cart_snapshot, "前置条件：购物车中至少有一件商品"
        target = cart_snapshot[0]
        new_stock = target["stock"] + 1

        body = assert_json_code(
            logged_cart_api.cart_stock(target["cart_id"], target["goods_id"], new_stock),
            0, "更新成功"
        )
        assert body["data"]["stock"] == new_stock
        assert str(body["data"]["goods_id"]) == target["goods_id"]

        items = parse_cart_items(logged_cart_api.cart_list().text)
        current = next((i for i in items if i["cart_id"] == target["cart_id"]), None)
        assert current and current["stock"] == new_stock, "购物车列表数量未同步更新"

    # ---------- 异常入参 ----------
    @pytest.mark.parametrize("case", CART_DATA["invalid_stock_cases"], ids=lambda c: c["case"])
    def test_add_cart_invalid_stock(self, logged_cart_api, config, case):
        """加入购物车：数量为 0 或负数时被拒绝"""
        resp = logged_cart_api.cart_add(config["test_data"]["valid_goods_id"], case["stock"])
        assert_json_code(resp, case["expected_code"], case["expected_msg"])

    @pytest.mark.parametrize("case", CART_DATA["invalid_goods_id_cases"], ids=lambda c: c["case"])
    def test_add_cart_invalid_goods_id(self, logged_cart_api, case):
        """加入购物车：不存在或非数字商品 ID 被拒绝"""
        resp = logged_cart_api.cart_add(case["goods_id"], 1)
        assert_json_code(resp, case["expected_code"], case["expected_msg"])

    @pytest.mark.parametrize("case", CART_DATA["invalid_cart_id_cases"], ids=lambda c: c["case"])
    def test_delete_cart_invalid_id(self, logged_cart_api, case):
        """删除购物车：不存在、非数字或空 cart_id 被拒绝"""
        resp = logged_cart_api.cart_delete(case["cart_id"])
        assert_json_code(resp, case["expected_code"], case["expected_msg"])
