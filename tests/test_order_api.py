class TestOrderApi:
    def test_submit_order(self, login_api, cart_api, order_api, config):
        login_api.login(config["test_user"]["username"],
                        config["test_user"]["password"])
        # ==========【重要备注】goods_id替换成本地真实商品id ==========
        cart_api.cart_add(goods_id=9, goods_number=1)
        # 结算
        checkout_resp = order_api.checkout()
        assert checkout_resp.status_code == 200
        # 提交订单，地址 id 需要抓包获取本地可用地址 id
        # resp = order_api.submit_order(address_id=1)
        # 本地环境可放开，不做真实支付下单断言