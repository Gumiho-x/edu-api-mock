# 本文件用于测试登录接口，覆盖登录成功、参数错误、认证失败、非法 JSON、字段类型错误、Content-Type 异常等场景
# 使用 pytest 参数化可以让同一个测试函数执行多组请求数据，减少重复代码
import requests
import pytest
import json
import allure
from Project_Address import login_url

# 登录接口断言


# 登录成功场景：分别验证 teacher01、student01、teacher02 登录成功后的返回信息
# 参数说明：body 为请求体，userid/username/role 为预期返回值
@pytest.mark.parametrize(
    "body, userid, username, role",
    [
        (
            {
                "username": "teacher01",
                "password": "123456"
            },
            1,
            "teacher01",
            "teacher"
        ),
        (
            {
                "username": "student01",
                "password": "123456"
            },
            3,
            "student01",
            "student"
        ),
        (
            {
                "username": "teacher02",
                "password": "654321"
            },
            2,
            "教师02",
            "teacher"
        )
    ],
    ids = [
        "teacher01 账号登录成功",
        "student01 账号登录成功",
        "teacher02 账号登录成功"
    ]
)

# 测试登录成功：校验状态码、业务码、message、data 结构和用户信息
def test_login_success(body, userid, username, role, request):
    
    case_name = request.node.callspec.id
    allure.dynamic.title(f"登录成功:{case_name}")

    # 发送登录请求，json=body 会自动以 JSON 格式发送请求体
    response = requests.post(login_url, json = body)
    # 将响应体转换为 Python 字典，方便后续断言字段值
    res = response.json()

    # 断言 HTTP 状态码
    assert response.status_code == 200
    assert res["code"] == 0
    assert res["message"] == "登录成功"

    # 断言响应体中存在 data 字段
    assert "data" in res
    assert res["data"] is not None
    assert isinstance(res["data"], dict)
    
    assert isinstance(res["data"]["token"], str)
    assert res["data"]["token"].strip() != ""

    assert isinstance(res["data"]["userId"], int)
    assert res["data"]["userId"] == userid

    assert isinstance(res["data"]["username"], str)
    assert res["data"]["username"] == username

    assert res["data"]["role"] == role


# 登录参数错误场景：请求格式正确，但账号、密码内容不符合业务规则
# 这些用例统一预期返回 400、业务码 1001，只有 message 不同
@pytest.mark.parametrize(
    "body, message",
    [
        (
            {
                "username": "",
                "password": "123456"
            },
            "账号不能为空"
        ),
        (
            {
                "username": "teacher01",
                "password": ""
            },
            "密码不能为空"
        ),
        (
            {
                "username": "tea",
                "password": "123456"
            },
            "账号长度必须在4到20位之间"
        ),
        (
            {
                "username": "student01",
                "password": "12345"
            },
            "密码长度必须在6到20位之间"
        ),
        (
            {
                "username": "student00000000000000",
                "password": "123456"
            },
            "账号长度必须在4到20位之间"
        ),
        (
            {
                "username": "teacher01",
                "password": "123456789123456789123"
            },
            "密码长度必须在6到20位之间"
        ),
        (
            {
                "password": "123456"
            },
            "username字段缺失"
        ),
        (
            {
                "username": "teacher01"
            },
            "password字段缺失"
        ),
        (
            {
                "username": "teacher01@",
                "password": "123456"
            },
            "账号只允许英文、数字、下划线，不允许中文、特殊字符或空格"
        ),
        (
            {
                "username": "老师01",
                "password": "123456"
            },
            "账号只允许英文、数字、下划线，不允许中文、特殊字符或空格"
        ),
        (
            {
                "username": " teacher01 ",
                "password": "123456"
            },
            "账号只允许英文、数字、下划线，不允许中文、特殊字符或空格"
        ),
        (
            {
                "username": "teacher01",
                "password": "一23456"
            },
            "密码只允许英文、数字、下划线，不允许中文、特殊字符或空格"
        ),
        (
            {
                "username": "teacher01",
                "password": "123@456"
            },
            "密码只允许英文、数字、下划线，不允许中文、特殊字符或空格"
        ),
        (
            {
                "username": "teacher01",
                "password": " 123456 "
            },
            "密码只允许英文、数字、下划线，不允许中文、特殊字符或空格"
        ),
        (
            {},
            "username字段缺失"
        ),
    ],
    ids = [
        "账号为空",
        "密码为空",
        "账号过短",
        "密码过短",
        "账号过长",
        "密码过长",
        "用户名字段缺失",
        "密码字段缺失",
        "账号不支持中文和特殊字符'teacher01@'",
        "账号不支持中文和特殊字符'老师01'",
        "账号不支持中文和特殊字符' teacher01 '",
        "密码不支持中文和特殊字符'一23456'",
        "密码不支持中文和特殊字符'123@456'",
        "密码不支持中文和特殊字符' 123456 '",
        "请求体为空json"
    ]
)

# 测试登录参数错误：校验业务参数不合法时的错误响应
def test_login_invalid_params(body, message, request):

    case_name = request.node.callspec.id
    allure.dynamic.title(f"登录参数错误:{case_name}")

    # 发送登录请求，json=body 会自动以 JSON 格式发送请求体
    response = requests.post(login_url, json = body)
    # 将响应体转换为 Python 字典，方便后续断言字段值
    res = response.json()

    # 参数错误类用例预期返回 400
    assert response.status_code == 400
    
    assert res["code"] == 1001
    
    assert res["message"] == message

    assert res["data"] is None


# 登录认证失败场景：账号或密码错误，预期返回 401 和业务码 2001
@pytest.mark.parametrize(
    "body, message",
    [
        (
            {
                "username": "teacher03",
                "password": "123456"
            },
            "账号或密码错误"
        ),
        (
            {
                "username": "teacher01",
                "password": "654321"
            },
            "账号或密码错误"
        ),
        (
            {
                "username": "student02",
                "password": "1234567"
            },
            "账号或密码错误"
        )
    ],
    ids = [
        "账号错误",
        "密码错误",
        "账号密码错误"
    ]
)

# 测试登录认证失败：账号不存在、密码错误、账号密码都错误
def test_login_certification_error(body, message, request):

    case_name = request.node.callspec.id
    allure.dynamic.title(f"登录认证失败:{case_name}")

    # 发送登录请求，json=body 会自动以 JSON 格式发送请求体
    response = requests.post(login_url, json = body)
    # 将响应体转换为 Python 字典，方便后续断言字段值
    res = response.json()

    # 认证失败类用例预期返回 401
    assert response.status_code == 401
    assert res["code"] == 2001
    assert res["message"] == message
    assert res["data"] is None

@allure.title("请求体不是合法json")
# 测试请求体不是合法 JSON 的情况
# 注意：这里必须使用 data 传入非法 JSON 字符串，不能使用 json 参数
def test_login_malformed_json_body():

    body = '{"username": teacher01, "password": "123456"}'

    response = requests.post(
        login_url, data = body, 
        headers={"Content-Type": "application/json"}
    )

    # 将响应体转换为 Python 字典，方便后续断言字段值
    res = response.json()
    # FastAPI/Pydantic 校验失败类用例预期返回 422
    assert response.status_code == 422
    # 断言响应体中存在 detail 字段
    assert "detail" in res
    # detail 应为列表，用于承载一个或多个字段校验错误
    assert isinstance(res["detail"], list)
    assert len(res["detail"]) > 0
    assert res["detail"][0]["type"] == "json_invalid"
    assert "body" in res["detail"][0]["loc"] 
    assert res["detail"][0]["msg"]


# 字段类型错误场景：请求体是合法 JSON，但字段类型不符合接口要求
# 这类错误由 FastAPI/Pydantic 校验，预期返回 422 和 detail 错误信息
@pytest.mark.parametrize("body, expected_type, loc",
    [
        (
            {
                "username": 123456,
                "password": "123456"
            },
            "string_type",
            ["body", "username"]
        ),
        (
            {
                "username": "teacher01",
                "password": 123456
            },
            "string_type",
            ["body", "password"]
        )
    ],
    ids = [
        "username类型错误",
        "password类型错误"
    ]
)

# 测试字段类型错误：重点校验 detail[0].type 和 detail[0].loc
def test_login_type_error(body, expected_type, loc, request):

    case_name = request.node.callspec.id
    allure.dynamic.title(f"字段类型错误:{case_name}")

    # 发送登录请求，json=body 会自动以 JSON 格式发送请求体
    response = requests.post(login_url, json=body)
    # 将响应体转换为 Python 字典，方便后续断言字段值
    res = response.json()

    # FastAPI/Pydantic 校验失败类用例预期返回 422
    assert response.status_code == 422
    # 断言响应体中存在 detail 字段
    assert "detail" in res
    # detail 应为列表，用于承载一个或多个字段校验错误
    assert isinstance(res["detail"], list)
    assert len(res["detail"]) > 0

    assert res["detail"][0]["type"] == expected_type
    assert res["detail"][0]["loc"] == loc


# Content-Type 异常场景：请求体内容是合法 JSON 字符串，但缺少或错误声明 Content-Type
# 这类请求无法被接口按模型正确解析，预期返回 422
@pytest.mark.parametrize(
    "body, headers, expected_type, message",
    [
        (
            {
                "username": "teacher01",
                "password": "123456" 
            },
            None,
            "model_attributes_type",
            "Input should be a valid dictionary or object to extract fields from"
        ),
        (
            {
                "username": "teacher01",
                "password": "123456" 
            },
            {
                "Content-Type": "application/javascript"
            },
            "model_attributes_type",
            "Input should be a valid dictionary or object to extract fields from"
        ),
    ],
    ids = [
        "未携带Content-Type进行登录",
        "携带错误的Content-Type进行登录"
    ]
)

# 测试未携带 Content-Type 或携带错误 Content-Type 的情况
# 注意：这里使用 data=json.dumps(body)，避免 requests 自动添加 application/json
def test_login_invalid_or_missing_content_type(body, headers, expected_type, message, request):

    case_name = request.node.callspec.id
    allure.dynamic.title(f"请求头格式校验:{case_name}")

    response = requests.post(
        login_url,
        data = json.dumps(body),
        headers = headers
    )
    # 将响应体转换为 Python 字典，方便后续断言字段值
    res = response.json()

    # FastAPI/Pydantic 校验失败类用例预期返回 422
    assert response.status_code == 422
    # 断言响应体中存在 detail 字段
    assert "detail" in res
    # detail 应为列表，用于承载一个或多个字段校验错误
    assert isinstance(res["detail"], list)
    assert len(res["detail"]) > 0

    assert res["detail"][0]["type"] == expected_type
    assert res["detail"][0]["msg"] == message
