# tests/test_address_api.py
from utils.assert_util import page_title


class TestAddressApi:
    def test_address_list_requires_login(self, address_api):
        """未登录访问我的地址页应跳转登录页"""
        resp = address_api.address_list()
        assert resp.status_code == 200
        assert "user/logininfo.html" in resp.url

    def test_address_list_success(self, logged_address_api):
        """登录态访问我的地址页，校验页面标题与新增地址入口"""
        resp = logged_address_api.address_list()
        assert resp.status_code == 200
        assert "我的地址" in page_title(resp.text)
        assert "useraddress/saveinfo.html" in resp.text
