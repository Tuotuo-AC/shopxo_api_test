class TestCartApi:
    def test_add_cart(self, login_api, cart_api, config):
        # 前置：先登录
        login_api.login(config["test_user"]["username"],
                        config["test_user"]["password"])
        # ==========【重要备注】线上goods_id=9不能直接用，需要F12抓包拿到本地Docker里真实商品id替换 ==========
        resp = cart_api.cart_add(goods_id=9, goods_number=1)
        assert resp.status_code == 200
        assert resp.json()["code"] == 0, resp.text
        # 查询购物车
        list_resp = cart_api.cart_list()
        assert 'id="data-list-' in list_resp.text, "购物车中未出现商品"