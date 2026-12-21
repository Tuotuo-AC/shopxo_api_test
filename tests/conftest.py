# pytest全局配置

import pytest
import yaml
import requests
from api.login_api import LoginApi

@pytest.fixture(scope="session")
def config():
    """加载配置，session级，整个测试会话加载一次"""
    with open("config/config.yaml", 'r',encoding="utf-8") as f:
        return yaml.safe_load(f)

@pytest.fixture(scope="function")
def session():
    """每个用例独立session，隔离cookie，与driver fixture思路一致"""
    s = requests.Session()
    yield s
    s.close()

@pytest.fixture(scope="function")
def login_api(session, config):
    """登录接口对象 fixture"""
    api = LoginApi(session, config["base_url"], config["timeout"])
    return api

@pytest.fixture(scope="function")
def goods_api(session, config):
    from api.goods_api import GoodsApi
    api = GoodsApi(session, config["base_url"], config["timeout"])
    return api

@pytest.fixture(scope="function")
def cart_api(session, config):
    from api.cart_api import CartApi
    api = CartApi(session, config["base_url"], config["timeout"])
    return api

@pytest.fixture(scope="function")
def order_api(session, config):
    from api.order_api import OrderApi
    api = OrderApi(session, config["base_url"], config["timeout"])
    return api

@pytest.fixture(scope="function")
def user_api(session, config):
    from api.user_api import UserApi
    api = UserApi(session, config["base_url"], config["timeout"])
    return api
