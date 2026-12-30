# 封装登录相关接口地址、接口请求动作

from api.base_api import BaseApi
from utils.ocr_util import OcrUtil

class LoginApi(BaseApi):
    # 把两个接口路径写成类变量，统一管理，方便后面改地址（线上 / 本地切换）
    # 登录提交接口路径
    LOGIN_PATH = '/?s=user/login'

    def login(self, username, password, login_type="username"):
        """登录接口，先访问首页初始化 session，再表单提交"""
        # verify_code = self.get_verify_code()
        # 先访问首页初始化session，ShopXO必须保留这一步
        self.get("/")
        data = {
            "accounts": username,
            "pwd": password,
            # "verify": verify_code
        }
        if login_type is not None:
            data["type"] = login_type
        resp = self.post(self.LOGIN_PATH, data=data)
        return resp
"""去掉验证码   
    # 验证码接口路径
    VERIFY_CODE_PATH = '/?s=verify'

    def get_verify_img_bytes(self):
        # 新增：先访问首页，初始化session，解决401
        self.get("/")
        resp = self.get(self.VERIFY_CODE_PATH)
        return resp.content

    def get_verify_code(self):
        # 获取并识别验证码
        img_bytes = self.get_verify_img_bytes()
        code = OcrUtil.recognize_code(img_bytes)
        return code
"""

