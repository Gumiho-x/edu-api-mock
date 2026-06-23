from fastapi import FastAPI, Header, HTTPException
from mock_server.response import success_response, error_response
from mock_server.constants import (
    SUCCESS,
    PARAM_ERROR,
    TOKEN_INVALID,
    NO_PERMISSION,
    DATA_NOT_FOUND,
    STATUS_NOT_ALLOWED,
    LOGIN_FAILED,
    PAPER_NAME_DUPLICATE,
    PAPER_QUESTION_EMPTY,
    PAPER_PUBLISHED_NOT_ALLOW_EDIT,
    PAPER_STATUS_DRAFT,
    PAPER_STATUS_PUBLISHED,
    PAPER_STATUS_ARCHIVED,
    PAPER_STATUS_DELETED
)
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional
import time
import re
import uuid


app = FastAPI(title="Edu Paper Mock API")


# =========================
# 模拟数据库(全局变量)
# =========================

USERS = {
    "teacher01": {
        "password": "123456",
        "role": "teacher",
        "user_id": 1,
        "username": "teacher01"
    },
    "teacher02": {
        "password": "654321",
        "role": "teacher",
        "user_id": 2,
        "username": "教师02"
    },
    "student01": {
        "password": "123456",
        "role": "student",
        "user_id": 3,
        "username": "student01"
    }
}

TOKENS = {}

PAPERS = {}

ALLOWED_SUBJECTS = ["语文", "数学", "英语", "物理", "化学", "生物", "历史", "地理", "政治"]

ALLOWED_GRADES = [
    "七年级", "八年级", "九年级",
    "高一", "高二", "高三"
]

PAPER_ID = 1000

PAPER_NAME_MAX_LENGTH = 50

PAPER_NAME_PATTERN = r"^[\u4e00-\u9fa5A-Za-z0-9（）()_\-]+$"

# 题目ID规则可查看 docs/question_id_rule.md

def build_questions():
    questions = {}

    for subject_index, subject in enumerate(ALLOWED_SUBJECTS, start=1):
        for grade_index, grade in enumerate(ALLOWED_GRADES, start=1):
            for question_no in range(1, 6):
                question_id = subject_index * 10000 + grade_index * 100 + question_no

                questions[question_id] = {
                    "questionId": question_id,
                    "subject": subject,
                    "grade": grade,
                    "content": f"{subject}{grade}第{question_no}道题",
                    "status": "enabled"
                }

    # 停用题目：用于测试“题目不可用”
    questions[900001] = {
        "questionId": 900001,
        "subject": "数学",
        "grade": "七年级",
        "content": "数学七年级已停用题目",
        "status": "disabled"
    }

    return questions


QUESTIONS = build_questions()

# =========================
# 请求体模型
# =========================

class LoginRequest(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None


class CreatePaperRequest(BaseModel):
    paperName: str
    subject: str
    grade: str
    questionIds: List[int]


# =========================
# 工具函数
# =========================

def get_current_user(authorization: Optional[str]):
    """
    从 Authorization 请求头中解析 token
    格式要求：Authorization: Bearer teacher-token-001
    """

    if not authorization:
        return None, JSONResponse(
            status_code = 401,
            content = error_response(
                code = TOKEN_INVALID,
                message = "缺少Authorization请求头"
            )
        )

    if not authorization.startswith("Bearer "):
        return None, JSONResponse(
            status_code = 401,
            content = error_response(
                code = TOKEN_INVALID,
                message = "Authorization格式错误"
            )
        )

    token = authorization.replace("Bearer ", "")

    user = TOKENS.get(token)

    if not user:
        return None, JSONResponse(
            status_code = 401,
            content = error_response(
                code = TOKEN_INVALID,
                message = "token无效或过期"
            )
        )

    return user, None


# =========================
# 接口 1：登录
# =========================

@app.post("/api/login")
def login(data: LoginRequest):
    # 1. 字段缺失校验
    if data.username is None:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "username字段缺失"
            )
        )
    
    if data.password is None:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "password字段缺失"
            )
        )
    
    username = data.username
    password = data.password

    # 为空校验
    if not username:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "账号不能为空"
            )
        )
    
    if not password:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "密码不能为空"
            )
        )
    
    # 长度校验
    if len(username) < 4 or len(username) > 20:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "账号长度必须在4到20位之间"
            )
        )
    
    if len(password) < 6 or len(password) > 20:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "密码长度必须在6到20位之间"
            )
        )
    
    # 格式校验
    if not re.fullmatch(r"^[A-Za-z0-9_]+$", username):
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "账号只允许英文、数字、下划线，不允许中文、特殊字符或空格"
            )
        )

    if not re.fullmatch(r"^[A-Za-z0-9_]+$", password):
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "密码只允许英文、数字、下划线，不允许中文、特殊字符或空格"
            )
        )

    # 账号密码校验
    user = USERS.get(username)

    if not user:
        return JSONResponse(
            status_code = 401,
            content = error_response(
                code = LOGIN_FAILED,
                message = "账号或密码错误"
            )
        )
    
    if user["password"] != password:
        return JSONResponse(
            status_code = 401,
            content = error_response(
                code = LOGIN_FAILED,
                message = "账号或密码错误"
            )
        )
    
    # 6.登录成功后动态生成token
    token = uuid.uuid4().hex
    
    TOKENS[token] = {
        "user_id": user["user_id"],
        "username": user["username"],
        "role": user["role"],
        "login_time": int(time.time())
    }

    return success_response(
        message = "登录成功",
        data = {
            "token": token,
            "userId": user["user_id"],
            "username": user["username"],
            "role": user["role"]
        }
    )

# =========================
# 接口 2：创建试卷
# =========================

@app.post("/api/papers", status_code=201)
def create_paper(data: CreatePaperRequest, authorization: Optional[str] = Header(None)):
    global PAPER_ID

    current_user, error_resp = get_current_user(authorization)

    paper_name = data.paperName

    if error_resp is not None:
        return error_resp
    
    if current_user["role"] != "teacher":
        return JSONResponse(
            status_code = 403,
            content = error_response(
                code = NO_PERMISSION,
                message = "当前用户无创建权限"
            )
        )

    if paper_name == "":
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "paperName不能为空"
            )
        )     

    # if paper_name != paper_name.strip():
    #     return JSONResponse(
    #         status_code = 400,
    #         content = error_response(
    #             code = PARAM_ERROR,
    #             message = "paperName前后不允许有空格"
    #         )
    #     )

    if len(data.paperName.strip()) > PAPER_NAME_MAX_LENGTH:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = f"paperName长度不能超过{PAPER_NAME_MAX_LENGTH}个字符"
            )
        )
    
    # paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线
    # 不允许点号、间隔号、空格、引号、尖括号、斜杠、分号、&、#、= 等特殊字符

    if not re.fullmatch(PAPER_NAME_PATTERN, paper_name):
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "paperName只允许中文、英文、数字、中文括号、英文括号、中划线、下划线"
            )
        )

    if not data.subject.strip():
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "subject不能为空"
            )
        )

    if not data.grade.strip():
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "grade不能为空"
            )
        )

    if data.subject not in ALLOWED_SUBJECTS:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "subject不在允许范围内"
            )
        )

    if data.grade not in ALLOWED_GRADES:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "grade不在允许范围内"
            )
        )

    if len(data.questionIds) == 0:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PAPER_QUESTION_EMPTY,
                message = "questionIds不能为空"
            )
        )

    if len(data.questionIds) != len(set(data.questionIds)):
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "questionIds不允许重复"
            )
        )

    for question_id in data.questionIds:
        question = QUESTIONS.get(question_id)

        if question is None:
            return JSONResponse(
                status_code=400,
                content=error_response(
                    code=PARAM_ERROR,
                    message=f"题目ID不存在：{question_id}"
                )
            )

        if question["subject"] != data.subject:
            return JSONResponse(
                status_code=400,
                content=error_response(
                    code=PARAM_ERROR,
                    message=f"题目ID {question_id} 的学科与试卷学科不一致"
                )
            )

        if question["grade"] != data.grade:
            return JSONResponse(
                status_code=400,
                content=error_response(
                    code=PARAM_ERROR,
                    message=f"题目ID {question_id} 的年级与试卷年级不一致"
                )
            )

        if question["status"] != "enabled":
            return JSONResponse(
                status_code=400,
                content=error_response(
                    code=PARAM_ERROR,
                    message=f"题目ID {question_id} 当前不可用"
                )
            )

    PAPER_ID += 1

    paper = {
        "paperId": PAPER_ID,
        "paperName": paper_name,
        "subject": data.subject,
        "grade": data.grade,
        "questionIds": data.questionIds,
        "creatorId": current_user["user_id"],
        "creatorName": current_user["username"],
        "status": 1,
        "createTime": int(time.time())
    }

    PAPERS[PAPER_ID] = paper

    return success_response(
        message = "创建试卷成功",
        data = {
            "paperId": PAPER_ID
        }
    )


# =========================
# 接口 3：查询试卷详情
# =========================

@app.get("/api/papers/{paper_id}")
def get_paper_detail(paper_id: int, authorization: Optional[str] = Header(None)):
    current_user, error_resp = get_current_user(authorization)
    if error_resp is not None:
        return error_resp

    paper = PAPERS.get(paper_id)

    if not paper or paper["status"] == PAPER_STATUS_DELETED:
        return JSONResponse(
            status_code = 404,
            content = error_response(
               code = DATA_NOT_FOUND,
               message = "试卷不存在"
            )
        )

    if paper["creatorId"] != current_user["user_id"]:
        return JSONResponse(
            status_code = 403,
            content = error_response(
                code = NO_PERMISSION,
                message = "无权限查看该试卷"
            )
        )

    return success_response(
        message = "查询成功",
        data = paper
    )

# =========================
# 接口 4：删除试卷
# =========================

@app.delete("/api/papers/{paper_id}")
def delete_paper(paper_id: int, authorization: Optional[str] = Header(None)):
    current_user, error_resp = get_current_user(authorization)
    if error_resp is not None:
        return error_resp

    if current_user["role"] != "teacher":
        return JSONResponse(
            status_code = 403,
            content = error_response(
                code = NO_PERMISSION,
                message = "当前用户无删除权限"
            )
        )

    paper = PAPERS.get(paper_id)

    if not paper or paper["status"] == PAPER_STATUS_DELETED:
        return JSONResponse(
            status_code = 404,
            content = error_response(
               code = DATA_NOT_FOUND,
               message = "试卷不存在"
            )
        )

    if paper["creatorId"] != current_user["user_id"]:
        return JSONResponse(
            status_code = 403,
            content = error_response(
                code = NO_PERMISSION,
                message = "无权限删除该试卷"
            )
        )

    paper["status"] = PAPER_STATUS_DELETED
    paper["deleteTime"] = int(time.time())

    return success_response(
        message = "删除试卷成功",
        data = None
    )

# =========================
# 接口 5：查询试卷列表
# =========================

@app.get("/api/papers")
def list_papers(
    subject: Optional[str] = None,
    grade: Optional[str] = None,
    keyword: Optional[str] = None,
    authorization: Optional[str] = Header(None)
):
    current_user, error_resp = get_current_user(authorization)
    if error_resp is not None:
        return error_resp

    if current_user["role"] != "teacher":
        return JSONResponse(
            status_code = 403,
            content = error_response(
                code = NO_PERMISSION,
                message = "当前用户无查询试卷列表权限"
            )
        )

    if subject and subject not in ALLOWED_SUBJECTS:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "subject不在允许范围内"
            )
        )

    if grade and grade not in ALLOWED_GRADES:
        return JSONResponse(
            status_code = 400,
            content = error_response(
                code = PARAM_ERROR,
                message = "grade不在允许范围内"
            )
        )

    result = []

    for paper in PAPERS.values():
        if paper["status"] == PAPER_STATUS_DELETED:
            continue

        if paper["creatorId"] != current_user["user_id"]:
            continue

        if subject and paper["subject"] != subject:
            continue

        if grade and paper["grade"] != grade:
            continue

        if keyword and keyword not in paper["paperName"]:
            continue

        result.append(paper)

    return success_response(
        message = "查询成功",
        data = {
            "total": len(result),
            "list": result
        }
    )


# =========================
# 健康检查接口
# =========================

@app.get("/")
def health_check():
    return {
        "message": "Edu Paper Mock API is running"
    }