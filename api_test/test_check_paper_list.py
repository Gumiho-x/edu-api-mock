# 导入 requests，用于发送 HTTP 请求
import requests
import pytest
import allure
# 导入查询试卷列表接口地址
from Project_Address import check_paper_url
# 导入获取 token 的封装方法
from auth import get_token
# 导入创建试卷方法，用于准备列表查询的测试数据
from create_paper import create_paper
# 导入删除试卷方法
from delete_paper import delete_paper
# 导入 pytest，用于参数化测试

@allure.title("无筛选值查询_无结果")
# 测试无筛选条件查询试卷列表，且当前账号没有试卷数据时返回空列表
def test_check_paper_list_no_filters_return_empty_list(teacher02_token):

    # 带筛选参数调用查询试卷列表接口
    response = requests.get(
        check_paper_url, 
        headers = {
            "Authorization": teacher02_token
        }
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 断言 HTTP 状态码和业务响应字段符合查询成功的预期
    assert response.status_code == 200
    assert res["code"] == 0
    assert res["message"] == "查询成功"

    # 断言响应中存在 data 字段，并且 data 是字典结构
    assert "data" in res
    assert isinstance(res["data"], dict)
    assert res["data"]

    # 断言没有匹配数据时 total 为 0，list 为空数组
    assert res["data"]["total"] == 0
    assert isinstance(res["data"]["list"], list)
    assert res["data"]["list"] == []

@allure.title("无筛选值查询_有结果")
# 测试无筛选条件查询试卷列表，当前账号有试卷数据时能查询到刚创建的试卷
def test_check_paper_list_have_data(teacher01_token):
    
    # 准备创建试卷所需的数据
    paperNAME = "查询试卷列表创建试卷01"
    subject = "数学"
    grade = "七年级"
    questionIDS = [20101,20103,20105]

    # 先创建一张试卷，确保列表查询中有可验证的数据
    paper = create_paper(
        paperNAME,
        subject,
        grade,
        questionIDS,
        teacher01_token
    )

    # 保存创建成功后返回的 paperId，用于从列表中定位目标试卷
    paperID = paper["data"]["paperId"]

    try:
        # 带筛选参数调用查询试卷列表接口
        response = requests.get(
            check_paper_url,
            headers = {
                "Authorization": teacher01_token
            } 
        )

        # 将接口返回的 JSON 响应转换成 Python 字典
        res = response.json()
        
        # 断言 HTTP 状态码和业务响应字段符合查询成功的预期
        assert response.status_code == 200
        assert res["code"] == 0
        assert res["message"] == "查询成功"

        # 断言响应中存在 data 字段，并且 data 是字典结构
        assert "data" in res
        
        # 初始化变量，用于保存列表中匹配到的目标试卷
        response_list = None
        # 遍历列表数据，查找刚才创建的试卷
        for item in res["data"]["list"]:
            if item["paperId"] == paperID:
                response_list = item
                break

        # 断言列表中能找到刚才创建的试卷
        assert response_list is not None

        # 断言列表中目标试卷的核心字段与创建时一致
        assert response_list["paperId"] == paperID
        assert response_list["paperName"] == paperNAME
        assert response_list["subject"] == subject
        assert response_list["grade"] == grade
        assert response_list["questionIds"] == questionIDS
        assert response_list["creatorName"] == "teacher01"
        assert response_list["status"] == 1

    finally:
        # 删除创建的试卷，防止污染数据
        delete_paper(paperID, teacher01_token)

# 使用 pytest 参数化，批量验证不同筛选条件下的列表查询结果
@pytest.mark.parametrize(
    "paperName, subJect, Grade, questionIds, filter, case_name", 
    [
        (
            "单筛选值查询(subject)",
            "数学",
            "七年级",
            [20101,20103,20105],
            {"subject": "数学"},
            "单筛选值查询(subject)"
        ),
        (
            "单筛选值查询(grade)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {"grade": "七年级"},
            "单筛选值查询(grade)"
        ),
        (
            "单筛选值查询(输入部分keyword)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {"keyword": "查询"},
            "单筛选值查询(输入部分keyword)"
        ),
        (
            "单筛选值查询(完整keyword)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {"keyword": "单筛选值查询(完整keyword)"},
            "单筛选值查询(完整keyword)"
        ),
        (
            "双筛选值查询(subject-grade)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {
                "subject": "数学",
                "grade": "七年级"
            },
            "双筛选值查询(subject-grade)"
        ),
        (
            "双筛选值查询(subject-keyword)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {
                "subject": "数学",
                "keyword": "查询"
            },
            "双筛选值查询(subject-keyword)"
        ),
        (
            "双筛选值查询(grade-keyword)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {
                "grade": "七年级",
                "keyword": "查询"
            },
            "双筛选值查询(grade-keyword)"
        ),
        (
            "三筛选值查询有结果(完整keyword)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {
                "subject": "数学",
                "grade": "七年级",
                "keyword": "三筛选值查询有结果(完整keyword)"
            },
            "三筛选值查询有结果(完整keyword)"
        ),
        (
            "三筛选值查询有结果(部分keyword)",
            "数学",
            "七年级",
            [20101,20103,20104],
            {
                "subject": "数学",
                "grade": "七年级",
                "keyword": "(部分keyword)"
            },
            "三筛选值查询有结果(部分keyword)"
        )
    ]
)

@allure.title("单条件和多条件筛选查询_有结果:{case_name}")
# 测试 subject、grade、keyword 单条件和多条件筛选查询
def test_check_paper_list_filter(paperName, subJect, Grade, questionIds, filter, case_name):

    # 准备教师账号，用于创建试卷并查询列表
    username = "teacher01"
    password = "123456"

    # 获取教师 token，用于后续创建和查询接口鉴权
    token = get_token(username, password)

    # 接收参数化传入的试卷数据，便于后续创建和断言
    paperNAME = paperName
    subject = subJect
    grade = Grade
    questionIDS = questionIds

    # 先创建一张试卷，确保列表查询中有可验证的数据
    paper = create_paper(
        paperNAME,
        subject,
        grade,
        questionIDS,
        token
    )

    # 保存创建成功后返回的 paperId，用于从列表中定位目标试卷
    paperID = paper["data"]["paperId"]

    try:
        # 带筛选参数调用查询试卷列表接口
        response = requests.get(
            check_paper_url,
            params = filter,
            headers = {
                "Authorization": token
            } 
        )

        # 将接口返回的 JSON 响应转换成 Python 字典
        res = response.json()

        # 断言 HTTP 状态码和业务响应字段符合查询成功的预期
        assert response.status_code == 200
        assert res["code"] == 0
        assert res["message"] == "查询成功"

        # 断言响应中存在 data 字段，并且 data 是字典结构
        assert "data" in res

        # 初始化变量，用于保存筛选结果中匹配到的目标试卷
        data_list = None
        # 遍历列表数据，查找刚才创建的试卷
        for item in res["data"]["list"]:
            if item["paperId"] == paperID:
                data_list = item
                break
        
        # 断言筛选结果中能找到刚才创建的试卷
        assert data_list is not None

        assert data_list["paperId"] == paperID
        assert data_list["paperName"] == paperNAME
        assert data_list["subject"] == subject
        assert data_list["grade"] == grade
        assert data_list["questionIds"] == questionIDS
        assert data_list["creatorName"] == username
        assert data_list["status"] == 1

    finally:
        # 删除创建的试卷，防止污染数据
        delete_paper(paperID, token)

# 使用 pytest 参数化，批量验证不同筛选条件下的列表查询结果
@pytest.mark.parametrize(
    "filter, case_name",
    [
        (
            {"subject": "历史"},
            "单筛选值查询(subject)"
        ),
        (
            {"grade": "高一"},
            "单筛选值查询(grade)"
        ),
        (
            {"keyword": "考试"},
            "单筛选值查询(keyword)"
        ),
        (
            {"keyword": "考试<script>"},
            "单筛选值查询_包含特殊符号(keyword)"
        ),
        (
            {
                "subject": "物理",
                "grade": "八年级"
            },
            "双筛选值查询(subject-grade)"
        ),
        (
            {
                "subject": "物理",
                "keyword": "试卷"
            },
            "双筛选值查询(subject-keyword)"
        ),
        (
            {
                "grade": "高三",
                "keyword": "试卷"
            },
            "双筛选值查询(grade-keyword)"
        ),
        (
            {
                "subject": "物理",
                "grade": "八年级",
                "keyword": "试卷"
            },
            "三筛选值查询"
        ),
    ]
)

@allure.title("单条件和多条件筛选查询_无结果:{case_name}")
# 测试筛选条件合法但没有匹配数据时，列表应返回空数组
def test_check_paper_list_filter_return_none(filter,teacher01_token, case_name):

    # 带筛选参数调用查询试卷列表接口
    response = requests.get(
        check_paper_url,
        params = filter,
        headers = {
            "Authorization": teacher01_token
        } 
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 断言 HTTP 状态码和业务响应字段符合查询成功的预期
    assert response.status_code == 200
    assert res["code"] == 0
    assert res["message"] == "查询成功"
 
    assert "total" in res["data"]
    assert "list" in res["data"]

    # 断言没有匹配数据时 total 为 0，list 为空数组
    assert res["data"]["total"] == 0
    assert isinstance(res["data"]["list"], list)
    assert res["data"]["list"] == []

# 使用 pytest 参数化，批量验证不同筛选条件下的列表查询结果
@pytest.mark.parametrize(
    "filter, message, case_name",
    [
        (
            {"subject": "ABC"},
            "subject不在允许范围内",
            "subject输入字母"
        ),
        (
            {"subject": 123},
            "subject不在允许范围内",
            "subject输入数字"
        ),
        (
            {"subject": "数学<script>"},
            "subject不在允许范围内",
            "subject输入特殊字符"
        ),
        (
            {"grade": 7},
            "grade不在允许范围内",
            "grade输入数字"
        ),
        (
            {"grade": "七"},
            "grade不在允许范围内",
            "grade输入中文"
        ),
        (
            {"grade": "七年级<script>"},
            "grade不在允许范围内",
            "grade输入特殊字符"
        )
    ]
)

@allure.title("字段输入枚举值外的值进行查询:{case_name}")
# 测试筛选条件不在允许范围内时，接口应返回参数错误
def test_check_paper_list_invalid_subject(filter, message, teacher01_token, case_name):

    # 带筛选参数调用查询试卷列表接口
    response = requests.get(
        check_paper_url,
        params = filter,
        headers = {
            "Authorization": teacher01_token
        } 
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 断言非法筛选值返回 400 和对应业务错误信息
    assert response.status_code == 400
    assert res["code"] == 1001

    assert res["message"] == message
    assert res["data"] is None

@allure.title("查询试卷列表时不传Authorization")
# 测试查询试卷列表时不传 Authorization，请求应被拒绝
def test_check_paper_list_not_authorization():

    # 带筛选参数调用查询试卷列表接口
    response = requests.get(
        check_paper_url
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 断言未携带 token 时返回 401，并返回缺少请求头的业务错误
    assert response.status_code == 401
    assert res["code"] == 1002

    assert res["message"] == "缺少Authorization请求头"
    assert res["data"] is None

@allure.title("查询试卷列表时传入无效token")
# 测试查询试卷列表时传入无效 token，请求应被拒绝
def test_check_paper_list_wrong_token():

    # 准备一个无效 token，用于验证 token 校验逻辑
    token = "28128f59692242b2854ece961ea1dd35"

    # 带筛选参数调用查询试卷列表接口
    response = requests.get(
        check_paper_url,
        headers = {
            "Authorization": f"Bearer {token}"
        }
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 断言未携带 token 时返回 401，并返回缺少请求头的业务错误
    assert response.status_code == 401
    assert res["code"] == 1002

    assert res["message"] == "token无效或过期"
    assert res["data"] is None

@allure.title("学生账号无权限查询试卷列表")
# 测试学生账号无权限查询试卷列表
def test_check_paper_list_no_permission(student01_token):

    # 带筛选参数调用查询试卷列表接口
    response = requests.get(
        check_paper_url,
        headers = {
            "Authorization": student01_token
        }
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 断言学生账号访问列表接口时返回 403 和对应业务错误
    assert response.status_code == 403
    assert res["code"] == 1003

    assert res["message"] == "当前用户无查询试卷列表权限"
    assert res["data"] is None