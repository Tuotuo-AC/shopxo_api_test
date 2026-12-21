from api.base_api import BaseApi

class UserApi(BaseApi):
    USER_INFO_PATH = "/?s=user/index"
    LOGOUT_PATH = "/?s=user/logout"

    def get_user_info(self):
        """获取用户信息，原来判断是否登录成功"""
        resp = self.get(self.USER_INFO_PATH)
        return resp

    def logout(self):
        """退出登录"""
        resp = self.get(self.LOGOUT_PATH)
        return resp

