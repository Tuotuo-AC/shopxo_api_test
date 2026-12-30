from api.base_api import BaseApi

class OrderApi(BaseApi):
    # ShopXO 前台结算入口是 POST /?s=buy/index.html（ids 为购物车行 id，0 表示全部）
    CHECKOUT_PATH = '/?s=buy/index.html'
    # 真实提交订单接口
    SUBMIT_ORDER_PATH = '/?s=buy/add.html'

    def checkout(self, cart_ids, buy_type="cart"):
        """结算预下单，获取订单确认页（使用页面请求头，AJAX 头会导致页面渲染异常）"""
        data = {
            "ids": str(cart_ids),
            "buy_type": buy_type
        }
        resp = self.post(self.CHECKOUT_PATH, data=data, headers=self.headers)
        return resp

    def submit_order(self, address_id, cart_ids=None, buy_type="cart"):
        """提交订单（默认不调用，避免产生真实订单）"""
        data = {
            "address_id": address_id,
            "buy_type": buy_type
        }
        if cart_ids is not None:
            data["ids"] = str(cart_ids)
        resp = self.post(self.SUBMIT_ORDER_PATH, data=data, headers=self.headers)
        return resp

    def order_list(self):
        """我的订单列表页"""
        return self.get('/?s=order/index')
