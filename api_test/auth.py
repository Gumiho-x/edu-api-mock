# 导入 requests，用来发送 HTTP 请求
import requests
# 从接口地址配置文件中导入登录接口地址
from Project_Address import login_url

# 封装登录接口，传入账号和密码后返回接口响应结果
def login(username, password):

    # 组装登录接口需要的请求体
    body = {
        "username": username,
        "password": password
    }

    # 使用 POST 方法请求登录接口，json 参数会自动按 JSON 格式发送数据
    response = requests.post(
        login_url,
        json = body
    )

    # 将接口返回的 JSON 响应转换成 Python 字典
    res = response.json()

    # 返回完整响应结果，方便继续断言或提取字段
    return res

# 获取登录后的 token，并拼接成接口请求头需要的 Bearer 格式
def get_token(username, password):

    # 先调用登录方法，拿到登录接口的响应结果
    res = login(username, password)

    # 从响应 data 中取出 token 字段
    token = res["data"]["token"]

    # 返回 Authorization 请求头中需要使用的完整 token 字符串
    return f"Bearer {token}"