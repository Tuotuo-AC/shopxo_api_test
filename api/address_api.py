from api.base_api import BaseApi

class AddressApi(BaseApi):
    """收货地址接口（ShopXO 前台路由为 useraddress）"""
    ADDRESS_LIST_PATH = '/?s=useraddress/index.html'

    def address_list(self):
        """我的地址列表页"""
        return self.get(self.ADDRESS_LIST_PATH)
