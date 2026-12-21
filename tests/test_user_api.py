class TestUserApi:
    def test_logout(self, login_api, user_api, config):
        login_api.login(config["test_user"]["username"],
                        config["test_user"]["password"])
        resp = user_api.logout()
        assert "退出成功" in resp.text