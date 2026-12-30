# ShopXO 接口自动化测试项目实战步骤

被测系统：https://d2.shopxo.vip/（本地 Docker 部署地址 http://localhost:8080）
设计模式：API Object Model（对标 UI 的 POM，接口对象模型）
技术栈：Python 3.11 + Requests + Pytest + PyYAML + pytest-html（OCR 依赖保留：pytesseract + Pillow）

测试范围：登录、商品搜索、购物车增删、下单结算、用户信息、退出登录，覆盖正向 + 异常入参场景。

## 环境说明（与初版方案的差异，以项目实际代码为准）

1. `base_url` 以 `config/config.yaml` 为准，当前本地为 `http://localhost:8081`（早期 8080 已调整），接口路径统一写成 `/?s=xxx`（ThinkPHP 短路由），不带 `/index.php`。
2. 后台已关闭“登录图片验证码”：登录不再传 `verify`；`utils/ocr_util.py`、`test_env.py` 保留，用于单独验证验证码接口。
3. 登录 POST 必须同时满足：`X-Requested-With: XMLHttpRequest`（前端 action 里 `IS_AJAX` 判断）+ `Accept` 含 `application/json`（ThinkPHP `autoResponse` 按 Accept 决定 JSON/HTML）+ 表单带 `type=username`（服务层 `ParamsChecked` 强校验）。缺任一项会得到“非法访问”页面或 `{"msg":"variable type error： array","code":-500}`。
4. 商品搜索走数据接口 `/?s=search/goodslist`；GET 时 `wd` 必须是 `StrToAscii()` 编码后的十六进制串，传明文会让 PHP 的 `hexdec` 报 deprecation 并返回 500。
5. 加入购物车是 `/?s=cart/save`，数量字段是 `stock`（不是 `goods_number`）。
6. 退出登录后的页面提示是“退出成功”，页面内不含“登录”二字（头部导航仍使用退出前的用户信息）。
7. `config.yaml` 中 `timeout: 30`；本机首页响应约 7s（640KB+ 全量渲染），`timeout: 10` 偏紧易偶发超时。
8. `goods_id=9` 在本地 Docker 数据库中存在且已上架，可直接使用；按需求不覆盖支付流程，也不调用 `/?s=buy/add.html` 产生真实订单。

## 第一步：环境搭建

1. 创建独立虚拟环境

```bash
# 新建项目文件夹 shopxo_api_test
cd shopxo_api_test
python -m venv venv

# Windows 激活
venv\Scripts\activate
# Mac / Linux 激活
# source venv/bin/activate
```

2. 安装依赖

```bash
pip install requests pytest pyyaml pytest-html allure-pytest pytesseract pillow
```

3. 导出依赖清单（必须在虚拟环境激活状态下执行）

```bash
pip freeze > requirements.txt
```

4. 验证环境：`test_env.py`（先访问首页初始化 session，否则验证码接口直接 401）

```python
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'D:\Tesseract-OCR\tesseract.exe'
import requests
s = requests.Session()
base_url = "http://localhost:8080"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
}
resp_index = s.get(base_url, headers=headers)
print("首页状态码：", resp_index.status_code)
resp_verify = s.get(base_url + "/index.php?s=verify", headers=headers)
print("验证码接口状态码：", resp_verify.status_code)
if resp_verify.status_code == 200:
    with open("code.jpg", "wb") as f:
        f.write(resp_verify.content)
    print("✅ 验证码图片保存成功：code.jpg")
else:
    print("❌ 获取验证码失败")
```

运行：

```bash
python test_env.py
```

首页返回 200 即环境正常。验证码接口依赖当前 session，直接裸请求验证码地址会返回 401，必须先访问首页。

## 第二步：项目结构设计

```
shopxo_api_test/
├── config/                 # 配置层
│   └── config.yaml         # 域名、账号、密码、超时等
├── api/                    # API 对象层（API Object Model，对标 pages）
│   ├── __init__.py
│   ├── base_api.py         # 基础接口类，封装公共请求 + AJAX 头
│   ├── login_api.py        # 登录接口（验证码逻辑保留但已注释，支持 login_type 异常入参）
│   ├── goods_api.py        # 商品搜索（StrToAscii 编码 + goodslist 数据接口）、商品详情
│   ├── cart_api.py         # 购物车新增、删除、查询、修改数量
│   ├── order_api.py        # 结算入口 buy/index、订单列表、提交订单封装（不触发）
│   ├── address_api.py      # 收货地址列表
│   └── user_api.py         # 用户信息、退出登录
├── data/                   # YAML 数据驱动层
│   ├── login_data.yaml     # 登录正向/异常/类型异常用例数据
│   ├── goods_data.yaml     # 商品搜索用例数据
│   ├── cart_data.yaml      # 购物车异常入参数据
│   └── order_data.yaml     # 结算异常入参数据
├── tests/                  # 测试用例层（对标 UI 的 tests）
│   ├── __init__.py
│   ├── conftest.py         # pytest 全局 fixture、登录态、购物车快照清理
│   ├── test_login_api.py
│   ├── test_goods_api.py
│   ├── test_cart_api.py
│   ├── test_order_api.py
│   ├── test_user_api.py
│   └── test_address_api.py
├── utils/                  # 工具层
│   ├── assert_util.py      # JSON 响应码断言、页面标题与购物车行解析
│   ├── logger.py           # 日志（占位）
│   └── ocr_util.py         # 验证码识别工具（当前未启用）
├── reports/                # 测试报告目录，自动生成
├── test_env.py             # 环境自检脚本
├── pytest.ini              # pytest 配置
└── requirements.txt        # 项目依赖清单
```

## 第三步：核心代码实现

### 1. 配置文件 config/config.yaml

```yaml
base_url: "http://localhost:8080"
timeout: 10

# 测试账号
test_user:
  username: "test01"
  password: "123456"
```

### 2. 基础接口类 api/base_api.py

页面 GET 用浏览器头（不能带 json 的 Accept，否则视图会被 json 编码）；接口 POST 用 `ajax_headers`。

```python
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
```

### 3. 验证码工具 utils/ocr_util.py（保留，当前未启用）

```python
import io
import pytesseract
from PIL import Image, ImageFilter

# ========== 指定tesseract路径 ==========
pytesseract.pytesseract.tesseract_cmd = r'D:\Tesseract-OCR\tesseract.exe'

class OcrUtil:
    @staticmethod
    def _preprocess_image(img):
        """灰度、二值化、中值滤波去噪"""
        img = img.convert('L')
        threshold = 150
        img = img.point(lambda p: p > threshold and 255)
        img = img.filter(ImageFilter.MedianFilter(size=3))
        return img

    @staticmethod
    def recognize_code(img_bytes, max_retries=3):
        """
        识别验证码图片二进制流
        :param img_bytes: 验证码图片 bytes
        :param max_retries: 重试次数
        :return: 4 位数字验证码字符串
        """
        for attempt in range(max_retries):
            img = Image.open(io.BytesIO(img_bytes))
            processed_img = OcrUtil._preprocess_image(img)
            code = pytesseract.image_to_string(
                processed_img,
                config='--psm 8 -c tessedit_char_whitelist=0123456789'
            ).strip()
            if len(code) >= 4:
                return code[:4]
        return ""
```

### 4. 登录接口 api/login_api.py

登录提交地址 `/?s=user/login`，表单参数 `accounts`、`pwd`、`type`（验证码已关闭，`verify` 相关逻辑保留为注释）。

```python
# 封装登录相关接口地址、接口请求动作

from api.base_api import BaseApi
from utils.ocr_util import OcrUtil

class LoginApi(BaseApi):
    # 把两个接口路径写成类变量，统一管理，方便后面改地址（线上 / 本地切换）
    # 登录提交接口路径
    LOGIN_PATH = '/?s=user/login'

    def login(self, username, password):
        """登录接口，自动获取验证码，表单提交"""
        # verify_code = self.get_verify_code()
        # 先访问首页初始化session，ShopXO必须保留这一步
        self.get("/")
        data = {
            "accounts": username,
            "pwd": password,
            "type": "username",
            # "verify": verify_code
        }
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
```

### 5. 商品接口 api/goods_api.py

搜索数据来自 `/?s=search/goodslist`（页面列表由 ajax 异步加载），GET 的 `wd` 必须传 `StrToAscii` 编码值。

```python
from api.base_api import BaseApi

class GoodsApi(BaseApi):
    # 商品搜索数据接口（页面列表由 ajax 异步加载）
    SEARCH_PATH = '/?s=search/goodslist'

    @staticmethod
    def _str_to_ascii(keyword):
        """对齐 ShopXO StrToAscii：逐字节取 hex 并交换两位后转大写"""
        result = ""
        for b in keyword.encode("utf-8"):
            h = format(b, "x")
            result += (h[1] if len(h) > 1 else "") + h[0]
        return result.upper()

    def search_goods(self, keyword):
        """搜索商品接口，GET 的 wd 必须传 StrToAscii 编码值"""
        url = self.base_url + self.SEARCH_PATH
        params = {"wd": self._str_to_ascii(keyword)}
        return self.session.get(url, headers=self.ajax_headers, params=params, timeout=self.timeout)
```

### 6. 购物车接口 api/cart_api.py

加入购物车是 `/?s=cart/save`，数量字段 `stock`。

```python
from api.base_api import BaseApi

class CartApi(BaseApi):
    # 购物车列表、添加购物车、删除购物车
    CART_LIST_PATH = '/?s=cart/index'
    CART_ADD_PATH = '/?s=cart/save'
    CART_DELETE_PATH = '/?s=cart/delete'

    def cart_list(self):
        """查询购物车列表"""
        resp = self.get(self.CART_LIST_PATH)
        return resp

    def cart_add(self,goods_id,goods_number=1):
        """添加商品到购物车"""
        data={
            "goods_id":goods_id,
            "stock":goods_number
        }
        resp = self.post(self.CART_ADD_PATH, data=data)
        return resp

    def cart_delete(self,cart_id):
        """删除购物车"""
        data = {
            "id":cart_id
        }
        resp = self.post(self.CART_DELETE_PATH, data=data)
        return resp
```

### 7. 订单接口 api/order_api.py

```python
from api.base_api import BaseApi

class OrderApi(BaseApi):
    # ShopXO 前台结算入口是 POST /?s=buy/index.html（ids 为购物车行 id，0 表示全部）
    CHECKOUT_PATH = '/?s=buy/index.html'
    # 真实提交订单接口（按需求不调用，避免产生真实订单/支付）
    SUBMIT_ORDER_PATH = '/?s=buy/add.html'

    def checkout(self, cart_ids, buy_type="cart"):
        """结算预下单，获取订单确认页（使用页面请求头）"""
        data = {"ids": str(cart_ids), "buy_type": buy_type}
        return self.post(self.CHECKOUT_PATH, data=data, headers=self.headers)

    def submit_order(self, address_id, cart_ids=None, buy_type="cart"):
        data = {"address_id": address_id, "buy_type": buy_type}
        if cart_ids is not None:
            data["ids"] = str(cart_ids)
        return self.post(self.SUBMIT_ORDER_PATH, data=data, headers=self.headers)

    def order_list(self):
        """我的订单列表页"""
        return self.get('/?s=order/index')
```

### 8. 用户接口 api/user_api.py

```python
from api.base_api import BaseApi

class UserApi(BaseApi):
    USER_INFO_PATH = '/?s=user/index'
    LOGOUT_PATH = '/?s=user/logout'

    def get_user_info(self):
        """获取用户信息，原来判断是否登录成功"""
        resp = self.get(self.USER_INFO_PATH)
        return resp

    def logout(self):
        """退出登录"""
        resp = self.get(self.LOGOUT_PATH)
        return resp
```

### 9. pytest 全局配置 tests/conftest.py

```python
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
```

### 10. 测试用例 tests/test_login_api.py

```python
# tests/test_login_api.py
import pytest

class TestLoginApi:
    @pytest.mark.parametrize("username,password", [
        ("test01", "123456")
    ])
    def test_login_success(self, login_api, user_api, username, password):
        """正向登录：正确账号密码"""
        login_api.login(username, password)
        info_resp = user_api.get_user_info()
        assert "user/login" not in info_resp.url, "登录失败，跳转回登录页"
        assert "用户中心" in info_resp.text, "页面没有用户中心标识"

    @pytest.mark.parametrize("username,password", [
        ("wronguser", "123456"),
        ("", ""),
    ])
    def test_login_fail(self, login_api, username, password):
        """异常登录：错误账号、空账号"""
        resp = login_api.login(username, password)
        assert "登录" in resp.text, "异常登录场景跳转异常"
```

### 11. 测试用例 tests/test_goods_api.py

搜索结果接口返回 JSON：有结果 `code=0` 且 `data.total>0`，无结果 `code=-100`（“没有更多数据啦”）。

```python
import pytest

class TestGoodsApi:
    def test_search_exist_goods(self, goods_api):
        """搜索存在商品"""
        resp = goods_api.search_goods("手机")
        assert resp.status_code == 200
        body = resp.json()
        assert body["code"] == 0, body["msg"]
        assert body["data"]["total"] > 0
        assert "手机" in body["data"]["data"]

    def test_search_no_exist_goods(self, goods_api):
        """搜索不存在商品"""
        resp = goods_api.search_goods("asdfghjklzxcvbnm123456")
        assert resp.status_code == 200
        assert resp.json()["code"] == -100, resp.text
```

### 12. 测试用例 tests/test_cart_api.py

购物车页面商品行标识是 `<tr id="data-list-{id}">`，没有 `cart-item` 类。

```python
class TestCartApi:
    def test_add_cart(self, login_api, cart_api, config):
        # 前置：先登录
        login_api.login(config["test_user"]["username"],
                        config["test_user"]["password"])
        # ==========【重要备注】线上goods_id=9不能直接用，需要F12抓包拿到本地Docker里真实商品id替换 ==========
        resp = cart_api.cart_add(goods_id=9, goods_number=1)
        assert resp.status_code == 200
        assert resp.json()["code"] == 0, resp.text
        # 查询购物车
        list_resp = cart_api.cart_list()
        assert 'id="data-list-' in list_resp.text, "购物车中未出现商品"
```

### 13. 测试用例 tests/test_order_api.py

```python
class TestOrderApi:
    def test_checkout_success(self, logged_order_api, logged_cart_api):
        """结算入口：携带购物车行 id 进入订单确认页"""
        items = parse_cart_items(logged_cart_api.cart_list().text)
        assert items, "前置条件：购物车中至少有一件商品"
        cart_id = items[0]["cart_id"]

        resp = logged_order_api.checkout(cart_id)
        assert resp.status_code == 200
        assert "订单确认" in page_title(resp.text)
        assert f'name="ids" value="{cart_id}"' in resp.text

    # 按需求不覆盖支付流程，不调用 submit_order 产生真实订单
```

### 14. 测试用例 tests/test_user_api.py

```python
class TestUserApi:
    def test_logout(self, login_api, user_api, config):
        login_api.login(config["test_user"]["username"],
                        config["test_user"]["password"])
        resp = user_api.logout()
        assert "退出成功" in resp.text
```

### 15. pytest.ini 配置

```ini
[pytest]
addopts = -v -s --html=reports/api_report.html --self-contained-html
testpaths = tests
```

### 16. 后台关闭登录验证码（可选，当前环境已关闭）

1. 浏览器打开后台：http://localhost:8080/admin.php
2. 菜单：站点 → 站点设置 → 用户登录 → 基础配置
3. 找到“登录图片验证码”，选择【关闭】并保存

## 第四步：运行测试

```bash
# 运行全部接口用例（当前 47 条：登录 10、商品 10、购物车 14、订单 7、用户 4、地址 2）
pytest tests/

# 单独运行登录接口用例
pytest tests/test_login_api.py -v -s

# 生成 Allure 报告
# pytest tests/ --alluredir=reports/allure-result
# allure serve reports/allure-result
```

当前全量执行结果：47 passed（`reports/api_report.html` 自动生成）。不覆盖支付流程、不做真实下单。

## 第五步：简历描述

项目：基于 Python + Requests + Pytest 的 ShopXO 电商接口自动化测试框架

核心设计：采用 API Object Model 接口对象模式，独立封装登录、商品搜索与详情、购物车增删改查、结算、订单列表、收货地址、用户模块接口，实现接口请求、业务逻辑、测试用例分层解耦；基于 requests.Session 维持 Cookie 会话，适配 ShopXO 的 Session 鉴权机制；通过购物车快照 fixture 自动清理新增/修改数据，保障环境可重复执行。

技术实现：使用 Pytest + YAML 数据驱动实现用例管理与参数化异常场景；区分页面请求头与 AJAX 接口请求头，解决 ShopXO 依赖 `X-Requested-With` 与 JSON Accept 的返回格式判定；商品搜索按 ShopXO 规则做 `StrToAscii` 关键字编码；封装统一响应码断言与页面解析工具，从搜索结果/购物车页提取 goods_id、cart_id 实现接口关联；支持 pytest-html / Allure 可视化测试报告。

测试覆盖：共 47 条用例，覆盖正向流程、异常入参、未登录鉴权与退出后会话失效，包含登录、商品检索与详情、购物车增删与数量修改、订单确认与订单列表、收货地址、退出登录等电商核心业务接口（不覆盖支付流程，不做真实下单）。

项目价值：被测系统采用 Docker 容器化部署，环境独立干净，用于后端接口快速回归，校验接口入参合法性、返回数据、业务逻辑正确性，提升版本回归效率。

## 坑点备注（实战前必读）

1. ShopXO 前台接口是表单提交，不是 JSON，用 `data` 传参。
2. 鉴权依靠 session cookie，必须用 `requests.Session`，不要每次请求新建。
3. 登录三要素缺一不可：先 GET `/` 初始化 session；POST 带 `X-Requested-With: XMLHttpRequest` 且 `Accept` 含 `application/json`；表单带 `type=username`。否则分别得到“非法访问”页面和 `variable type error： array`（500 包装成 `{"code":-500}`）。
4. 页面 GET 不要带 JSON 的 Accept，否则 ThinkPHP 会把视图 HTML 当 JSON 输出。
5. 搜索接口 GET 的 `wd` 必须 `StrToAscii` 编码，明文会触发 PHP deprecation 导致 500；结果列表是 ajax 异步加载，页面源码里“没有相关数据”是隐藏占位，不能作为断言依据。
6. 购物车接口是 `cart/save`，数量字段是 `stock`；页面行标识是 `id="data-list-{id}"`。
7. 退出登录页提示“退出成功”，页面中不含“登录”字样。
8. 访问地址以 `config/config.yaml` 为准（当前 `http://localhost:8081`），本地 Nginx 未配置 SSL。
9. 首页单次响应约 7s，配置 `timeout: 30` 避免偶发 ReadTimeout。
10. 结算真实入口是 POST `/?s=buy/index.html`（`ids` 为购物车行 id、`buy_type=cart`，用页面请求头）；直接 GET `/?s=order/checkout` 会返回「checkout 非法访问」，不能以 HTTP 200 作为通过依据。
11. 购物车初始已有商品，不能仅用 `id="data-list-"` 判断加购成功，应比较操作前后总数量或新增 cart_id；修改数量走 `/?s=cart/stock.html`，需同时传 `id`（cart_id）、`goods_id`、`stock`；地址页路由为 `/?s=useraddress/index.html`。
12. 未登录调用 AJAX 接口返回 `{"code":-400,"msg":"登录失效，请重新登录"}`，未登录访问页面 GET 跳转 `?s=user/logininfo.html`；搜索无结果时 `code=-100` 且 `data` 为空字符串（不是 `[]`）。

## 可选扩展（后续可自行补充）

- utils/logger.py 日志封装
- 接口返回 JSON Schema 校验
- pytest-rerunfailures 失败重试
- Allure 步骤注解、截图、日志上报
- 已完成：YAML 数据驱动、统一响应断言、接口关联提取（goods_id / cart_id）、购物车快照清理
