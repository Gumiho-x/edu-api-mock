# 导入 requests，用于发送 HTTP 请求
import requests
# 导入 pytest，用于参数化测试
import pytest
import allure
# 导入查询试卷详情接口地址
from Project_Address import check_paper_details_url
# 导入登录方法和获取 token 的封装方法
from auth import login, get_token
# 导入创建试卷方法，用于先准备测试数据
from create_paper import create_paper
# 导入删除试卷方法
from delete_paper import delete_paper

@allure.title("查询存在的试卷")
# 测试查询存在的试卷详情，验证接口返回的试卷信息与创建时一致
def test_check_paper_details():

    # 准备教师账号，用于登录并获取查询权限
    username = "teacher01"
    password = "123456"
    # 调用登录接口，拿到登录响应中的 token 和用户信息
    login_res = login(username, password)
    # 按接口要求拼接 Authorization 请求头使用的 Bearer token
    token = f"Bearer {login_res['data']['token']}"

    # 准备创建试卷需要的基础数据，后面会用这些值和详情接口返回值做对比
    paper_name = "查询存在的试卷"
    subject = "数学"
    grade = "七年级"
    question_ids = [20102, 20104, 20105]

    # 先创建一张试卷，确保后续详情查询有明确的测试数据
    paper = create_paper(paper_name, subject, grade, question_ids, token)
    # 从创建试卷响应中取出 paperId，用于拼接详情接口地址
    paper_id = paper["data"]["paperId"]
    
    try:
        # 调用查询试卷详情接口
        response = requests.get(
            check_paper_details_url + str(paper_id),
            headers = {
                "Authorization": token
            }
        )

        # 将接口返回的 JSON 响应转换成 Python 字典，方便后续断言
        check_paper_res = response.json()

        # 断言 HTTP 状态码和业务响应字段符合查询成功的预期
        assert response.status_code == 200
        assert check_paper_res["code"] == 0
        assert check_paper_res["message"] == "查询成功"

        # 断言响应中存在 data 字段，并且 data 是字典结构
        assert "data" in check_paper_res
        assert isinstance(check_paper_res["data"], dict)

        # 断言详情接口返回的核心字段与创建试卷时的数据一致
        assert check_paper_res["data"]["paperId"] == paper_id
        assert check_paper_res["data"]["paperName"] == paper_name
        assert check_paper_res["data"]["subject"] == subject
        assert check_paper_res["data"]["grade"] == grade
        assert check_paper_res["data"]["questionIds"] == question_ids

        # 断言创建人、试卷状态和创建时间字段符合预期
        assert check_paper_res["data"]["creatorName"] == login_res["data"]["username"]
        assert check_paper_res["data"]["status"] == 1
        assert isinstance(check_paper_res["data"]["createTime"], int)

    finally:
        # 删除创建的试卷，防止污染数据
        delete_paper(paper_id, token)

@allure.title("不带token进行查询")
# 测试查询试卷详情时不传 Authorization，请求应被拒绝
def test_check_paper_details_no_token():

    # 准备一个试卷 ID，用于发起详情查询请求
    paper_id = 1001
    
    # 调用查询试卷详情接口
    response = requests.get(
        check_paper_details_url + str(paper_id),
    )

    # 将接口响应转换成字典后进行断言
    res = response.json()

    # 断言未携带 token 时返回 401，并返回缺少请求头的业务错误
    assert response.status_code == 401
    assert res["code"] == 1002
    assert res["message"] == "缺少Authorization请求头"

    assert res["data"] is None

@allure.title("传入无效token")
# 测试查询试卷详情时传入无效 token，请求应被拒绝
def test_check_paper_details_token_error():

    # 准备一个试卷 ID，用于发起详情查询请求
    paper_id = 1001

    # 准备一个无效 token，用于验证 token 校验逻辑
    token = "28128f59692242b2854ece961ea1dd35"

    # 调用查询试卷详情接口
    response = requests.get(
        check_paper_details_url + str(paper_id),
        headers = {
            "Authorization": f"Bearer {token}"
        }
    )

    # 将接口响应转换成字典后进行断言
    res = response.json()

    # 断言未携带 token 时返回 401，并返回缺少请求头的业务错误
    assert response.status_code == 401
    assert res["code"] == 1002
    assert res["message"] == "token无效或过期"

    assert res["data"] is None

@allure.title("老师账号无权查询其他老师的试卷")
# 测试老师账号不能查询其他老师创建的试卷
def test_check_paper_details_Permission_denied_other_teacher(teacher01_token, teacher02_token):

    paper_name = "老师账号无权查询其他老师的试卷"
    subject = "数学"
    grade = "七年级"
    question_ids = [20102, 20104, 20105]

    # 使用teacher01账号创建试卷
    paper = create_paper(paper_name, subject, grade, question_ids, teacher01_token)
    # 从创建试卷响应中取出 paperId，用于拼接详情接口地址
    paper_id = paper["data"]["paperId"]

    try:
        # 调用查询试卷详情接口
        response = requests.get(
            check_paper_details_url + str(paper_id),
            headers = {
                "Authorization": teacher02_token
            }
        )

        # 将接口响应转换成字典后进行断言
        res = response.json()
        
        # 断言无权限访问时返回 403 和对应业务错误码
        assert response.status_code == 403
        assert res["code"] == 1003
        assert res["message"] == "无权限查看该试卷"

        assert res["data"] is None

    finally:
        # 删除创建的试卷，防止污染数据
        delete_paper(paper_id, teacher01_token)

@allure.title("学生账号无权限查询试卷详情")
# 测试学生账号不能查询试卷详情
def test_check_paper_details_Permission_denied_student(teacher01_token, student01_token):

    paper_name = "学生账号无权限查询试卷详情"
    subject = "数学"
    grade = "七年级"
    question_ids = [20102, 20104, 20105]

    # 使用教师账号创建试卷
    paper = create_paper(paper_name, subject, grade, question_ids, teacher01_token)
    # 从创建试卷响应中取出 paperId，用于拼接详情接口地址
    paper_id = paper["data"]["paperId"]

    try:
        # 调用查询试卷详情接口
        response = requests.get(
            check_paper_details_url + str(paper_id),
            headers = {
                "Authorization": student01_token
            }
        )

        # 将接口响应转换成字典后进行断言
        res = response.json()
        
        # 断言无权限访问时返回 403 和对应业务错误码
        assert response.status_code == 403
        assert res["code"] == 1003
        assert res["message"] == "无权限查看该试卷"

        assert res["data"] is None

    finally:
        # 删除创建的试卷，防止污染数据
        delete_paper(paper_id, teacher01_token)

# 使用 pytest 参数化，批量验证不存在或非法范围的 paperId
@pytest.mark.parametrize(
    "paperID",
    [
        (999999),
        (0),
        (-1)
    ],
    ids = [
        "不存在的试卷",
        "paperId为0",
        "paperId为-1"
    ]
)

# 测试查询不存在的试卷 ID，应返回试卷不存在
def test_check_paper_details_Requested_paper_not_found(paperID, teacher01_token, request):

    case_name = request.node.callspec.id
    allure.dynamic.title(f"查询不存在或非法的试卷:{case_name}")

    # 接收参数化传入的 paperId
    paper_id = paperID

    # 调用查询试卷详情接口
    response = requests.get(
        check_paper_details_url + str(paper_id),
        headers = {
            "Authorization": teacher01_token
        }
    )

    # 将接口响应转换成字典后进行断言
    res = response.json()
    
    # 断言试卷不存在时返回 404 和对应业务错误
    assert response.status_code == 404
    assert res["code"] == 1004
    assert res["message"] == "试卷不存在"

    assert res["data"] is None

@allure.title("paperId类型错误")
# 测试路径参数 paperId 不是整数时，接口应返回参数类型错误
def test_check_paper_details_PaperId_TypeError(teacher01_token):

    # 准备非整数类型的路径参数，触发 FastAPI 的路径参数校验
    paper_id = "abc"

    # 调用查询试卷详情接口
    response = requests.get(
        check_paper_details_url + paper_id,
        headers = {
            "Authorization": teacher01_token
        }
    )

    # 将接口响应转换成字典后进行断言
    res = response.json()
    
    # 断言路径参数类型错误时返回 422，并校验 detail 结构
    assert response.status_code == 422
    assert "detail" in res
    assert isinstance(res["detail"], list)
    assert len(res["detail"]) > 0

    # 断言具体错误类型、错误位置和错误提示符合预期
    assert res["detail"][0]["type"] == "int_parsing"
    assert res["detail"][0]["loc"] == ["path", "paper_id"]
    assert res["detail"][0]["msg"] == "Input should be a valid integer, unable to parse string as an integer"