# tests/test_login_api.py
from pathlib import Path

import pytest
import yaml

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "login_data.yaml"
LOGIN_DATA = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8"))


class TestLoginApi:
    @pytest.mark.parametrize("case", LOGIN_DATA["success_cases"], ids=lambda c: c["case"])
    def test_login_success(self, login_api, user_api, case):
        """正向登录：正确账号密码"""
        login_api.login(case["username"], case["password"])
        info_resp = user_api.get_user_info()
        assert "user/login" not in info_resp.url, "登录失败，跳转回登录页"
        assert "用户中心" in info_resp.text, "页面没有用户中心标识"

    @pytest.mark.parametrize("case", LOGIN_DATA["fail_cases"], ids=lambda c: c["case"])
    def test_login_fail(self, login_api, case):
        """异常登录：错误账号、空账号"""
        resp = login_api.login(case["username"], case["password"])
        assert "登录" in resp.text, "异常登录场景跳转异常"
