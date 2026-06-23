# 导入 requests，用来发送 HTTP 请求
import requests
# 从接口地址配置文件中导入创建试卷接口地址
from Project_Address import create_url

# 封装创建试卷接口，方便复用创建试卷的请求过程
def create_paper(paper_name, subject, grade, questionIds, token):

    # 组装创建试卷接口需要的请求体
    body = {
        "paperName": paper_name,
        "subject": subject,
        "grade": grade,
        "questionIds": questionIds
    }

    # 发送创建试卷请求，并在请求头中携带登录后获取到的 token
    response = requests.post(
        create_url,
        json = body,
        headers = {
            "Authorization": token
        }
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 返回创建试卷接口的完整响应结果
    return res