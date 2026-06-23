# 导入 requests，用来在测试用例中直接发送 HTTP 请求
import requests
# 导入 pytest，用来编写和执行自动化测试用例
import pytest
import allure
# 导入创建试卷接口地址
from Project_Address import create_url
# 导入获取 token 的方法，创建试卷接口需要先登录后才能访问
from auth import get_token
# 导入删除试卷 的方法，用来清除数据
from delete_paper import delete_paper

# 参数化创建成功用例：覆盖合法 paperName、合法 subject、合法 grade、合法 questionIds 等场景
@pytest.mark.parametrize(
    "paperName, subject, grade, questionIds",
    [
        (
            "teacher01创建的试卷1",
            "数学",
            "七年级",
            [20101,20103,20104]
        ),
        (
            "创建第一张试卷",
            "英语",
            "七年级",
            [30101,30102,30103]
        ),
        (
            "2",
            "英语",
            "七年级",
            [30101,30102,30103]
        ),
        (
            "papertext",
            "英语",
            "七年级",
            [30101,30102,30103]
        ),
        (
            "papertext(1)",
            "英语",
            "七年级",
            [30101,30102,30103]
        ),
        (
            "papertext（2）",
            "英语",
            "七年级",
            [30101,30102,30103]
        ),
        (
            "期中-试卷",
            "英语",
            "七年级",
            [30101,30102,30103]
        ),
        (
            "期末_试卷",
            "英语",
            "七年级",
            [30101,30102,30103]
        ),
        (
            "政治期末考",
            "政治",
            "七年级",
            [90101,90102,90103]
        ),
        (
            "物理期末考",
            "物理",
            "高三",
            [40601,40604,40605]
        ),
    ],
    ids = [
        "正常创建试卷",
        "paperName包含中文",
        "paperName包含数字",
        "paperName包含英文",
        "paperName包含英文括号",
        "paperName包含中文括号",
        "paperName包含中划线",
        "paperName包含下划线",
        "subject为枚举值内的值",
        "grade为枚举值内的值"
    ]
)

# 测试创建试卷成功，重点校验状态码、业务 code、message 和返回的 paperId
def test_create_paper(paperName, subject, grade, questionIds,teacher01_token, request):

    case_name = request.node.callspec.id
    allure.dynamic.title(f"创建试卷成功:{case_name}")

    # 组装创建试卷请求体，参数值来自上面的参数化数据
    create_body = {
        "paperName": paperName,
        "subject": subject,
        "grade": grade,
        "questionIds": questionIds
    }
    paper_id = None

    try:
        # 发送创建试卷请求，Authorization 请求头用于身份认证
        create_response = requests.post(
            create_url,
            json = create_body,
            headers = {
                "Authorization": teacher01_token
            }
        )

        # 将响应结果转换成字典，方便后续按字段断言
        create_res = create_response.json()
        paper_id = create_res["data"]["paperId"]

        # 断言创建成功时的 HTTP 状态码和业务响应字段
        assert create_response.status_code == 201
        assert create_res["code"] == 0
        assert create_res["message"] == "创建试卷成功"

        # 断言 data 字段存在、是字典，并且不是空字典
        assert "data" in create_res
        assert isinstance(create_res["data"], dict)
        assert create_res["data"]

        # 断言创建成功后返回 paperId，且 paperId 是大于 0 的整数
        assert "paperId" in create_res["data"]
        assert isinstance(create_res["data"]["paperId"], int)
        assert paper_id > 0
    
    finally:
        if paper_id is not None:
            delete_paper(paper_id, teacher01_token)

# 参数化业务参数错误用例：请求格式正确，但业务字段值不符合规则，预期返回 400
@pytest.mark.parametrize("create_body, code, message, case_name",
    [
        (
            {
                "paperName": "",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName不能为空",
            "paperName为空"
        ),
        (
            {
                "paperName": "subject为空",
                "subject": "",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "subject不能为空",
            "subject为空"
        ),
        (
            {
                "paperName": "grade为空",
                "subject": "英语",
                "grade": "",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "grade不能为空",
            "grade为空"
        ),
        (
            {
                "paperName": "questionIds为空数组",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": []
            },
            3002,
            "questionIds不能为空",
            "questionIds为空数组"
        ),
        (
            {
                "paperName": "期末.试卷",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含点号"
        ),
        (
            {
                "paperName": "期末、试卷",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含间隔号"
        ),
        (
            {
                "paperName": "期末 试卷",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含空格"
        ),
        (
            {
                "paperName": " 期末试卷 ",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName前后都包含空格"
        ),
        (
            {
                "paperName": "'期末试卷'",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含引号"
        ),
        (
            {
                "paperName": "期末试卷<script>",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含尖括号"
        ),
        (
            {
                "paperName": "期末/试卷",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含斜杠"
        ),
        (
            {
                "paperName": "期末;试卷",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含分号"
        ),
        (
            {
                "paperName": "期末试卷&subject=英语",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线",
            "paperName包含URL特殊字符"
        ),
        (
            {
                "paperName": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
                "subject": "英语",
                "grade": "七年级",
                "questionIds": [30101,30102,30103]
            },
            1001,
            "paperName长度不能超过50个字符",
            "paperName超出长度限制"
        ),
        (
            {
                "paperName": "物理期末考",
                "subject": "量子力学",
                "grade": "七年级",
                "questionIds": [40101,40102,40103]
            },
            1001,
            "subject不在允许范围内",
            "subject为枚举值外的值"
        ),
        (
            {
                "paperName": "物理期末考2",
                "subject": "物理",
                "grade": "7",
                "questionIds": [40101,40104,40105]
            },
            1001,
            "grade不在允许范围内",
            "grade为枚举值外的值"
        ),
        (
            {
                "paperName": "questionIds数组题目ID重复",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,20102]
            },
            1001,
            "questionIds不允许重复",
            "questionIds数组题目ID重复"
        ),
        (
            {
                "paperName": "questionIds数组包含不存在的题目ID",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,999999]
            },
            1001,
            "题目ID不存在：999999",
            "questionIds数组包含不存在的题目ID"
        ),
        (
            {
                "paperName": "questionIds数组包含负数",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,-20103]
            },
            1001,
            "题目ID不存在：-20103",
            "questionIds数组包含负数"
        ),
        (
            {
                "paperName": "questionIds数组传入的题目ID与学科不一致",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,30103]
            },
            1001,
            "题目ID 30103 的学科与试卷学科不一致",
            "questionIds数组传入的题目ID与学科不一致"
        ),
        (
            {
                "paperName": "questionIds数组传入的题目ID与年级不一致",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,20204]
            },
            1001,
            "题目ID 20204 的年级与试卷年级不一致",
            "questionIds数组传入的题目ID与年级不一致"
        ),
        (
            {
                "paperName": "questionIds数组包含已停用的题目ID",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,900001]
            },
            1001,
            "题目ID 900001 当前不可用",
            "questionIds数组包含已停用的题目ID"
        ),
    ]
)

@allure.title("创建试卷时业务参数错误:{case_name}")
# 测试创建试卷时的业务参数错误，例如空值、非法字符、枚举值错误、题目 ID 错误等
def test_create_parameter_error(create_body, code, message, teacher01_token, case_name):
    
    # 发送携带错误业务参数的创建试卷请求
    create_response = requests.post(
        create_url,
        json = create_body,
        headers = {
            "Authorization": teacher01_token
        }
    )

    create_res = create_response.json()

    # 断言业务参数错误时返回 400，并校验业务 code、message 和 data
    assert create_response.status_code == 400
    assert create_res["code"] == code
    assert create_res["message"] == message
    assert create_res["data"] is None

# 参数化鉴权错误用例：覆盖缺少 Authorization 和 token 无效两种情况
@pytest.mark.parametrize(
    "headers, message, case_name",
    [
        (
            None,
            "缺少Authorization请求头",
            "缺少Authorization请求头"
        ),
        (
            {
                "Authorization": "Bearer" + " " + "28128f59692242b2854ece961ea1dd35"
            },
            "token无效或过期",
            "token无效或过期"
        )
    ]
)

@allure.title("测试创建试卷接口的认证校验:{case_name}")
# 测试创建试卷接口的登录态校验，未登录或 token 错误都应返回 401
def test_create_authorization_error(headers, message, case_name):

    # 准备一个合法的创建试卷请求体，避免参数问题干扰鉴权测试
    body = {
        "paperName": "创建第一张试卷",
        "subject": "英语",
        "grade": "七年级",
        "questionIds": [30101,30102,30103]
    }

    # 使用参数化传入的 headers 发送请求，分别模拟缺少 token 和 token 无效
    create_response = requests.post(create_url, json = body, headers=headers)
    create_res = create_response.json()

    # 断言鉴权失败时返回 401 和对应错误信息
    assert create_response.status_code == 401
    assert create_res["code"] == 1002

    assert create_res["message"] == message
    assert create_res["data"] is None

@allure.title("测试无创建权限的用户访问创建试卷接口")
# 测试无创建权限的用户访问创建试卷接口，预期返回 403
def test_create_no_permission(student01_token):

    create_body = {
        "paperName": "创建第一张试卷",
        "subject": "英语",
        "grade": "七年级",
        "questionIds": [30101,30102,30103]
    }

    # 发送创建试卷请求，验证接口是否正确限制学生角色
    create_response = requests.post(
        create_url,
        json = create_body,
        headers = {
            "Authorization": student01_token
        }
    )

    create_res = create_response.json()
    
    # 断言有登录态但无权限时返回 403
    assert create_response.status_code == 403
    assert create_res["code"] == 1003

    assert create_res["message"] == "当前用户无创建权限"
    assert create_res["data"] is None

@allure.title("测试未按 JSON 方式发送请求体")
# 测试未按 JSON 方式发送请求体时，接口返回的 422 参数解析错误
def test_create_no_content_type(teacher01_token):

    create_body = {
        "paperName": "创建第一张试卷",
        "subject": "英语",
        "grade": "七年级",
        "questionIds": [30101,30102,30103]
    }

    # 这里使用 data 而不是 json，请求体不会按 JSON 对象发送
    create_response = requests.post(
        create_url,
        data = create_body,
        headers = {
            "Authorization": teacher01_token,
        }
    )

    create_res = create_response.json()
    
    # 断言 FastAPI/Pydantic 返回 422，并且 detail 中包含错误详情
    assert create_response.status_code == 422
    assert "detail" in create_res
    assert create_res["detail"]
    assert isinstance(create_res["detail"], list)
    assert len(create_res["detail"]) > 0

    assert "loc" in create_res["detail"][0]
    assert "input" in create_res["detail"][0]

    # 断言错误类型为 model_attributes_type, loc内含有body, msg有返回值
    assert create_res["detail"][0]["type"] == "model_attributes_type"
    assert "body" in create_res["detail"][0]["loc"]
    assert create_res["detail"][0]["msg"]

@allure.title("测试 Content-Type 设置错误")
# 测试 Content-Type 设置错误时，接口返回的 422 参数解析错误
def test_create_content_type_error(teacher01_token):

    create_body = {
        "paperName": "创建第一张试卷",
        "subject": "英语",
        "grade": "七年级",
        "questionIds": [30101,30102,30103]
    }

    # 故意把 Content-Type 设置为 application/javascript，模拟请求头类型错误
    create_response = requests.post(
        create_url,
        data = create_body,
        headers = {
            "Authorization": teacher01_token,
            "Content-Type": "application/javascript"
        }
    )

    create_res = create_response.json()
    
    # 断言错误的 Content-Type 会导致 422，并返回 detail 错误详情
    assert create_response.status_code == 422
    assert "detail" in create_res
    assert create_res["detail"]
    assert isinstance(create_res["detail"], list)
    assert len(create_res["detail"]) > 0

    assert "loc" in create_res["detail"][0]
    assert "input" in create_res["detail"][0]

    # 断言错误类型为 model_attributes_type, loc内含有body, msg有返回值
    assert create_res["detail"][0]["type"] == "model_attributes_type"
    assert "body" in create_res["detail"][0]["loc"]
    assert create_res["detail"][0]["msg"]

# 参数化字段缺失用例：分别验证 paperName、subject、grade、questionIds 缺失时的 422 错误
@pytest.mark.parametrize(
    "create_body, loc, case_name",
    [
        (
            {
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,20103,20104,20105]
            },
            ["body", "paperName"],
            "paperName缺失"
        ),
        (
            {
                "paperName": "创建第一张试卷",
                "grade": "七年级",
                "questionIds": [20101,20102,20103,20104,20105]
            },
            ["body", "subject"],
            "subject缺失"
        ),
        (
            {
                "paperName": "创建第一张试卷",
                "subject": "数学",
                "questionIds": [20101,20102,20103,20104,20105]
            },
            ["body", "grade"],
            "grade缺失"
        ),
        (
            {
                "paperName": "创建第一张试卷",
                "subject": "数学",
                "grade": "七年级"
            },
            ["body", "questionIds"],
            "questionIds缺失"
        ),
    ]
)

@allure.title("测试创建试卷body字段缺失:{case_name}")
# 测试必填字段缺失时，接口是否返回正确的 missing 类型和 loc 路径
def test_create_field_missing(create_body, loc, teacher01_token, case_name):

    # 发送缺少必填字段的请求体
    create_response = requests.post(
        create_url,
        json = create_body,
        headers = {
            "Authorization": teacher01_token
        }
    )

    create_res = create_response.json()

    # 断言字段缺失时返回 422，并且 detail 中有错误详情
    assert create_response.status_code == 422
    assert "detail" in create_res
    assert create_res["detail"]
    assert isinstance(create_res["detail"], list)
    assert len(create_res["detail"]) > 0

    # 断言错误类型为 missing，并校验缺失字段所在的 loc 路径
    assert create_res["detail"][0]["type"] == "missing"
    assert create_res["detail"][0]["loc"] == loc
    assert create_res["detail"][0]["msg"] == "Field required"

# 参数化非法 JSON 用例：请求头声明为 JSON，但请求体内容不是合法 JSON 格式
@pytest.mark.parametrize(
    "create_body, case_name",
    [
        (
            '''{
                "paperName": AAA,
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,20103,20104,20105]
            }''',
            "paperName不合法"
        ),
        (
            '''{
                "paperName": "创建第一张试卷",
                "subject": AAA,
                "grade": "七年级",
                "questionIds": [20101,20102,20103,20104,20105]
            }''',
            "subject不合法"
        ),
        (
            '''{
                "paperName": "创建第一张试卷",
                "subject": "数学",
                "grade": ABC,
                "questionIds": [20101,20102,20103,20104,20105]
            }''',
            "grade不合法"
        ),
        (
            '''{
                "paperName": "创建第一张试卷",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": ABC
            }''',
            "questionIds不合法"
        )
    ]
)

@allure.title("请求体内容不是合法JSON格式:{case_name}")
# 测试请求体不是合法 JSON 时，接口是否返回 json_invalid 错误
def test_create_not_legal_json(create_body, teacher01_token, case_name):
    
    # 使用 data 发送字符串形式的非法 JSON，同时声明 Content-Type 为 application/json
    create_response = requests.post(
        create_url,
        data = create_body,
        headers = {
            "Authorization": teacher01_token,
            "Content-Type": "application/json"
        }
    )

    create_res = create_response.json()

    # 断言非法 JSON 返回 422，并且 detail 中有错误详情
    assert create_response.status_code == 422
    assert "detail" in create_res
    assert isinstance(create_res["detail"], list)
    assert len(create_res["detail"]) > 0

    # 断言错误类型为 json_invalid，并确认错误位置在 body 中
    assert create_res["detail"][0]["type"] == "json_invalid"
    assert "body" in create_res["detail"][0]["loc"]
    assert create_res["detail"][0]["msg"]

# 参数化字段类型错误用例：字段存在，但字段类型不符合接口定义，预期返回 422
@pytest.mark.parametrize(
    "create_body, detail_type, loc, message, case_name",
    [
        (
            {
                "paperName": 123,
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,20103,20104,20105]
            },
            "string_type",
            ["body","paperName"],
            "Input should be a valid string",
            "paperName类型错误"
        ),
        (
            {
                "paperName": "创建第一张试卷",
                "subject": 123,
                "grade": "七年级",
                "questionIds": [20101,20102,20103,20104,20105]
            },
            "string_type",
            ["body","subject"],
            "Input should be a valid string",
            "subject类型错误"
        ),
        (
            {
                "paperName": "创建第一张试卷",
                "subject": "数学",
                "grade": 7,
                "questionIds": [20101,20102,20103,20104,20105]
            },
            "string_type",
            ["body","grade"],
            "Input should be a valid string",
            "grade类型错误"
        ),
        (
            {
                "paperName": "创建第一张试卷",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": 20105
            },
            "list_type",
            ["body","questionIds"],
            "Input should be a valid list",
            "questionIds类型错误"
        ),
        (
            {
                "paperName": "试卷01",
                "subject": "数学",
                "grade": "七年级",
                "questionIds": [20101,20102,"ABC"]
            },
            "int_parsing",
            ["body","questionIds", 2],
            "Input should be a valid integer, unable to parse string as an integer",
            "questionIds数组包含字符串"
        ),
    ]
)

@allure.title("测试创建接口body字段类型错误:{case_name}")
# 测试字段类型错误时，接口是否返回正确的错误类型、错误位置和错误提示
def test_create_Type_error(create_body, detail_type, loc, message, teacher01_token, case_name):

    # 发送字段类型错误的请求体，例如数字传给字符串字段、字符串传给整数字段等
    create_response = requests.post(
        create_url,
        json = create_body,
        headers = {
            "Authorization": teacher01_token,
        }
    )

    create_res = create_response.json()

    # 断言字段类型错误返回 422，并且 detail 中有错误详情
    assert create_response.status_code == 422
    assert "detail" in create_res
    assert isinstance(create_res["detail"], list)
    assert len(create_res["detail"]) > 0

    # 断言错误类型、错误位置和错误提示与参数化中的预期值一致
    assert create_res["detail"][0]["type"] == detail_type
    assert create_res["detail"][0]["loc"] == loc
    assert create_res["detail"][0]["msg"] == message