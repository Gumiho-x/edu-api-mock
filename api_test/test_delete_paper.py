import requests
import allure
from Project_Address import delete_paper_url, check_paper_details_url, check_paper_url
from create_paper import create_paper
from delete_paper import delete_paper

@allure.title("测试删除已有的试卷")
def test_delete_existing_paper_success(teacher01_token):

    paper_name = "测试删除已有试卷"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]

    response = delete_paper(paper_id, teacher01_token)

    res = response.json()

    assert response.status_code == 200
    assert res["code"] == 0
    assert res["message"] == "删除试卷成功"

    assert "data" in res
    assert isinstance(res["data"], dict)
    assert res["data"] == {}

@allure.title("测试删除不存在的试卷")
def test_delete_not_exist_paper(teacher01_token):

    paper_id = 9999

    response = delete_paper(paper_id, teacher01_token)
    res = response.json()

    assert response.status_code == 404
    assert res["code"] == 1004
    assert res["message"] == "试卷不存在"

    assert "data" in res
    assert res["data"] is None

@allure.title("测试删除重复试卷")
def test_repeat_delete_same_paper(teacher01_token):

    paper_name = "测试删除重复试卷"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]

    delete_paper(paper_id, teacher01_token)
    response = delete_paper(paper_id, teacher01_token)

    res = response.json()
    
    assert response.status_code == 404
    assert res["code"] == 1004
    assert res["message"] == "试卷不存在"

    assert "data" in res
    assert res["data"] is None

@allure.title("测试不携带token删除试卷")
def test_delete_paper_without_token(teacher01_token):

    paper_name = "测试不携带token删除试卷"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]

    try:
        response = requests.delete(
            delete_paper_url + str(paper_id),
        )

        res = response.json()
        
        assert response.status_code == 401
        assert res["code"] == 1002
        assert res["message"] == "缺少Authorization请求头"

        assert "data" in res
        assert res["data"] is None
    finally:
        delete_paper(paper_id, teacher01_token)

@allure.title("测试携带无效token删除试卷")
def test_delete_paper_invalid_token(teacher01_token):

    invalid_token = "Bearer 28128f59692242b2854ece961ea1dd35"

    paper_name = "测试携带无效token删除试卷"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]

    try:
        response = delete_paper(paper_id, invalid_token)

        res = response.json()

        assert response.status_code == 401
        assert res["code"] == 1002
        assert res["message"] == "token无效或过期"

        assert "data" in res
        assert res["data"] is None

    finally:
        delete_paper(paper_id, teacher01_token)

@allure.title("测试携带无权限token删除试卷")
def test_delete_paper_student_no_permission(teacher01_token, student01_token):

    paper_name = "测试携带无权限token删除试卷"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]

    try:
        response = delete_paper(paper_id, student01_token)
        res = response.json()

        assert response.status_code == 403
        assert res["code"] == 1003
        assert res["message"] == "当前用户无删除权限"

        assert "data" in res
        assert res["data"] is None

    finally:
        delete_paper(paper_id, teacher01_token)

@allure.title("测试老师无权删除其他老师的试卷")
def test_delete_other_teacher_paper_no_permission(teacher01_token, teacher02_token):

    paper_name = "测试老师无权删除其他老师的试卷"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]

    try:
        response = delete_paper(paper_id, teacher02_token)
        res = response.json()

        assert response.status_code == 403
        assert res["code"] == 1003
        assert res["message"] == "无权限删除该试卷"

        assert "data" in res
        assert res["data"] is None

    finally:
        delete_paper(paper_id, teacher01_token)

@allure.title("测试删除后查询试卷详情")
def test_query_deleted_paper_detail_not_found(teacher01_token):

    paper_name = "测试删除后查询试卷详情"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]
    
    del_response = delete_paper(paper_id, teacher01_token)
    del_res = del_response.json()

    assert del_response.status_code == 200
    assert del_res["code"] == 0
    assert del_res["message"] == "删除试卷成功"

    response = requests.get(
        check_paper_details_url + str(paper_id),
        headers = {
            "Authorization": teacher01_token
        }
    )

    res = response.json()
    
    assert response.status_code == 404
    assert res["code"] == 1004
    assert res["message"] == "试卷不存在"

    assert "data" in res
    assert res["data"] is None

@allure.title("测试删除后查询试卷列表")
def test_check_paper_list_after_delete_not_include(teacher01_token):

    paper_name = "测试删除后查询试卷列表"
    subject = "数学"
    grade = "七年级"
    questionIds = [20102, 20103, 20105]

    paper = create_paper(paper_name, subject, grade, questionIds, teacher01_token)
    paper_id = paper["data"]["paperId"]

    del_response = delete_paper(paper_id, teacher01_token)
    del_res = del_response.json()
    assert del_response.status_code == 200
    assert del_res["code"] == 0
    assert del_res["message"] == "删除试卷成功" 

    response = requests.get(
        check_paper_url,
        headers = {
            "Authorization": teacher01_token
        }
    )

    res = response.json()

    response_list = None
    for item in res["data"]["list"]:
        if item["paperId"] == paper_id:
            response_list = item
            break
    
    assert response_list is None