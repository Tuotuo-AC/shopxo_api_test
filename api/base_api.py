# 基础接口类,封装公共请求

import requests

class BaseApi():
    def __init__(self, session: requests.Session, base_url: str, timeout: int):
        self.session = session
        self.base_url = base_url
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }
        # 接口（AJAX）请求头，ShopXO 依赖 X-Requested-With 与 json 的 Accept 才返回 JSON
        self.ajax_headers = {
            **self.headers,
            "X-Requested-With": "XMLHttpRequest",
            "Accept": "application/json, text/javascript, */*; q=0.01"
        }

    # 封装get请求
    def get(self,path,params=None):
        url = self.base_url + path
        resp = self.session.get(url, headers=self.headers, params=params,timeout=self.timeout)
        return resp

    def post(self,path,data=None,params=None):
        """封装 POST 表单 / JSON 请求（ShopXO 前台登录为表单提交 data）"""
        url = self.base_url + path
        resp = self.session.post(url, headers=self.ajax_headers, data=data, params=params, timeout=self.timeout)
        return resp
