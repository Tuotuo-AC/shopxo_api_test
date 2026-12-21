from api.base_api import BaseApi

class GoodsApi(BaseApi):
    # 商品搜索数据接口（页面列表由 ajax 异步加载）
    SEARCH_PATH = '/?s=search/goodslist'

    @staticmethod
    def _str_to_ascii(keyword):
        """对齐 ShopXO StrToAscii：逐字节取 hex 并交换两位后转大写"""
        result = ""
        for b in keyword.encode("utf-8"):
            h = format(b, "x")
            result += (h[1] if len(h) > 1 else "") + h[0]
        return result.upper()

    def search_goods(self, keyword):
        """搜索商品接口，GET 的 wd 必须传 StrToAscii 编码值"""
        url = self.base_url + self.SEARCH_PATH
        params = {"wd": self._str_to_ascii(keyword)}
        return self.session.get(url, headers=self.ajax_headers, params=params, timeout=self.timeout)
