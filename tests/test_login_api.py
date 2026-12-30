# tests/test_login_api.py
from pathlib import Path

import pytest
import yaml

from api.login_api import LoginApi
from utils.assert_util import assert_json_code, page_title

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "login_data.yaml"
LOGIN_DATA = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8"))


class TestLoginApi:
    @pytest.mark.parametrize("case", LOGIN_DATA["success_cases"], ids=lambda c: c["case"])
    def test_login_success(self, login_api, user_api, case):
        """正向登录：校验登录响应码，并通过用户中心页确认会话已建立"""
        resp = login_api.login(case["username"], case["password"])
        assert_json_code(resp, 0, "登录成功")

        info_resp = user_api.get_user_info()
        assert "user/login" not in info_resp.url, "登录失败，跳转回登录页"
        assert "用户中心" in page_title(info_resp.text), "页面没有用户中心标识"
        assert case["username"] in info_resp.text, "用户中心未显示当前登录账号"

    @pytest.mark.parametrize("case", LOGIN_DATA["fail_cases"], ids=lambda c: c["case"])
    def test_login_fail(self, login_api, user_api, case):
        """异常登录：错误账号、错误密码、空入参、注入样式、超长账号"""
        resp = login_api.login(case["username"], case["password"])
        assert_json_code(resp, case["expected_code"], case["expected_msg"])
        assert "user/logininfo.html" in user_api.get_user_info().url, "登录失败却未跳转登录页"

    @pytest.mark.parametrize("case", LOGIN_DATA["type_error_cases"], ids=lambda c: c["case"])
    def test_login_type_error(self, login_api, config, case):
        """异常登录：登录类型缺失或非法（type != username）"""
        user = config["test_user"]
        resp = login_api.login(user["username"], user["password"], login_type=case["login_type"])
        assert_json_code(resp, case["expected_code"], case["expected_msg"])

    def test_login_requires_ajax_header(self, session, config):
        """登录 POST 缺少 X-Requested-With / JSON Accept 时，ShopXO 返回 HTML 而非登录成功 JSON"""
        session.get(config["base_url"] + "/", timeout=config["timeout"])
        resp = session.post(
            config["base_url"] + LoginApi.LOGIN_PATH,
            data={
                "accounts": config["test_user"]["username"],
                "pwd": config["test_user"]["password"],
                "type": "username",
            },
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=config["timeout"],
        )
        assert resp.status_code == 200
        assert "<html" in resp.text.lower(), "缺少 AJAX 头时应返回 HTML 提示页"
        assert '"code":0' not in resp.text, "缺少 AJAX 头却返回了登录成功"
