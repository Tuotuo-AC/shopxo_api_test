# tests/test_user_api.py
from utils.assert_util import assert_json_code, page_title


class TestUserApi:
    def test_user_info_success(self, logged_user_api, config):
        """登录态访问用户中心，校验页面标题与账号信息"""
        resp = logged_user_api.get_user_info()
        assert resp.status_code == 200
        assert "用户中心" in page_title(resp.text)
        assert config["test_user"]["username"] in resp.text

    def test_user_info_requires_login(self, user_api):
        """未登录访问用户中心跳转登录页"""
        resp = user_api.get_user_info()
        assert "user/logininfo.html" in resp.url
        assert "用户登录" in page_title(resp.text)

    def test_logout(self, login_api, user_api, config):
        """退出登录：先登录，再校验退出成功页面"""
        user = config["test_user"]
        assert_json_code(login_api.login(user["username"], user["password"]), 0, "登录成功")
        resp = user_api.logout()
        assert resp.status_code == 200
        assert "退出成功" in resp.text
        assert "登录" not in resp.text, "退出成功页面不应包含登录字样"

    def test_logout_invalidates_session(self, login_api, user_api, cart_api, config):
        """退出登录后会话失效：访问用户中心跳转登录页，购物车接口返回 -400"""
        user = config["test_user"]
        assert_json_code(login_api.login(user["username"], user["password"]), 0, "登录成功")
        user_api.logout()

        info_resp = user_api.get_user_info()
        assert "user/logininfo.html" in info_resp.url, "退出后仍可访问用户中心"
        cart_resp = cart_api.cart_add(config["test_data"]["valid_goods_id"], 1)
        assert_json_code(cart_resp, -400, "登录失效，请重新登录")
