from api.base_api import BaseApi

class CartApi(BaseApi):
    # 购物车列表、添加购物车、删除购物车、修改购物车数量
    CART_LIST_PATH = '/?s=cart/index'
    CART_ADD_PATH = '/?s=cart/save'
    CART_DELETE_PATH = '/?s=cart/delete'
    CART_STOCK_PATH = '/?s=cart/stock.html'

    def cart_list(self):
        """查询购物车列表"""
        resp = self.get(self.CART_LIST_PATH)
        return resp

    def cart_add(self, goods_id, goods_number=1):
        """添加商品到购物车"""
        data = {
            "goods_id": goods_id,
            "stock": goods_number
        }
        resp = self.post(self.CART_ADD_PATH, data=data)
        return resp

    def cart_delete(self, cart_id):
        """删除购物车"""
        data = {
            "id": cart_id
        }
        resp = self.post(self.CART_DELETE_PATH, data=data)
        return resp

    def cart_stock(self, cart_id, goods_id, stock):
        """修改购物车商品数量（id 为购物车行 id，goods_id 为商品 id）"""
        data = {
            "id": cart_id,
            "goods_id": goods_id,
            "stock": stock
        }
        resp = self.post(self.CART_STOCK_PATH, data=data)
        return resp
