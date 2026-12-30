# pytest全局配置

from pathlib import Path

import pytest
import requests
import yaml

from api.address_api import AddressApi
from api.cart_api import CartApi
from api.goods_api import GoodsApi
from api.login_api import LoginApi
from api.order_api import OrderApi
from api.user_api import UserApi
from utils.assert_util import assert_json_code, parse_cart_items

ROOT_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def config():
    """加载配置，session级，整个测试会话加载一次（使用绝对路径，避免 cwd 影响）"""
    with open(ROOT_DIR / "config" / "config.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="function")
def session():
    """每个用例独立session，隔离cookie，与driver fixture思路一致"""
    s = requests.Session()
    yield s
    s.close()


def _build_api(api_class, session, config):
    return api_class(session, config["base_url"], config["timeout"])


@pytest.fixture(scope="function")
def login_api(session, config):
    """登录接口对象 fixture"""
    return _build_api(LoginApi, session, config)


@pytest.fixture(scope="function")
def goods_api(session, config):
    return _build_api(GoodsApi, session, config)


@pytest.fixture(scope="function")
def cart_api(session, config):
    return _build_api(CartApi, session, config)


@pytest.fixture(scope="function")
def order_api(session, config):
    return _build_api(OrderApi, session, config)


@pytest.fixture(scope="function")
def user_api(session, config):
    return _build_api(UserApi, session, config)


@pytest.fixture(scope="function")
def address_api(session, config):
    return _build_api(AddressApi, session, config)


@pytest.fixture(scope="function")
def logged_in_session(session, login_api, config):
    """已登录的独立 session：登录成功并强校验业务响应码"""
    user = config["test_user"]
    resp = login_api.login(user["username"], user["password"])
    assert_json_code(resp, 0, "登录成功")
    return session


@pytest.fixture(scope="function")
def logged_cart_api(logged_in_session, config):
    """已登录态的购物车接口对象"""
    return _build_api(CartApi, logged_in_session, config)


@pytest.fixture(scope="function")
def logged_order_api(logged_in_session, config):
    """已登录态的订单接口对象"""
    return _build_api(OrderApi, logged_in_session, config)


@pytest.fixture(scope="function")
def logged_goods_api(logged_in_session, config):
    """已登录态的商品接口对象"""
    return _build_api(GoodsApi, logged_in_session, config)


@pytest.fixture(scope="function")
def logged_address_api(logged_in_session, config):
    """已登录态的收货地址接口对象"""
    return _build_api(AddressApi, logged_in_session, config)


@pytest.fixture(scope="function")
def logged_user_api(logged_in_session, config):
    """已登录态的用户接口对象"""
    return _build_api(UserApi, logged_in_session, config)


@pytest.fixture(scope="function")
def cart_snapshot(logged_cart_api):
    """记录购物车初始状态，用例结束后删除新增条目并恢复被修改的数量，避免污染本地环境"""
    before = parse_cart_items(logged_cart_api.cart_list().text)
    before_ids = {item["cart_id"] for item in before}
    yield before
    after = parse_cart_items(logged_cart_api.cart_list().text)
    after_by_id = {item["cart_id"]: item for item in after}
    for item in after:
        if item["cart_id"] not in before_ids:
            logged_cart_api.cart_delete(item["cart_id"])
    for item in before:
        current = after_by_id.get(item["cart_id"])
        if current and current["stock"] != item["stock"] and item["stock"] > 0:
            logged_cart_api.cart_stock(item["cart_id"], item["goods_id"], item["stock"])
