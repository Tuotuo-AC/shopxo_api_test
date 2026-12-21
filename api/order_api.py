from api.base_api import BaseApi

class OrderApi(BaseApi):
    CHECKOUT_PATH = '/?s=order/checkout'
    SUBMIT_ORDER_PATH = '/?s=order/save'

    def checkout(self):
        """结算预下单，获取地址、商品信息"""
        resp = self.get(self.CHECKOUT_PATH)
        return resp

    def submit_order(self,address_id):
        data = {
            "address_id":address_id
        }
        resp = self.post(self.SUBMIT_ORDER_PATH, data=data)
        return resp

    