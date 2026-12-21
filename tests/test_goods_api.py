import pytest

class TestGoodsApi:
    def test_search_exist_goods(self, goods_api):
        """搜索存在商品"""
        resp = goods_api.search_goods("手机")
        assert resp.status_code == 200
        body = resp.json()
        assert body["code"] == 0, body["msg"]
        assert body["data"]["total"] > 0
        assert "手机" in body["data"]["data"]

    def test_search_no_exist_goods(self, goods_api):
        """搜索不存在商品"""
        resp = goods_api.search_goods("asdfghjklzxcvbnm123456")
        assert resp.status_code == 200
        assert resp.json()["code"] == -100, resp.text