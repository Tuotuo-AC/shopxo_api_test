from api.base_api import BaseApi

class GoodsApi(BaseApi):
    # 商品搜索数据接口（页面列表由 ajax 异步加载）
    SEARCH_PATH = '/?s=search/goodslist'
    # 商品详情页面
    GOODS_DETAIL_PATH = '/?s=goods/index/id/{goods_id}.html'

    @staticmethod
    def _str_to_ascii(keyword):
        """对齐 ShopXO StrToAscii：逐字节取 hex 并交换两位后转大写"""
        result = ""
        for b in keyword.encode("utf-8"):
            h = format(b, "x")
            result += (h[1] if len(h) > 1 else "") + h[0]
        return result.upper()

    def search_goods(self, keyword, page=None):
        """搜索商品接口，GET 的 wd 必须传 StrToAscii 编码值"""
        params = {"wd": self._str_to_ascii(keyword)}
        if page is not None:
            params["page"] = page
        return self.ajax_get(self.SEARCH_PATH, params=params)

    def goods_detail(self, goods_id):
        """商品详情页面"""
        return self.get(self.GOODS_DETAIL_PATH.format(goods_id=goods_id))
