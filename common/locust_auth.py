def login(user, username, password):
    with user.client.post(
        "/api/login",
        json = {
            "username": username,
            "password": password
        },
        name = "登录接口",
        catch_response = True
    ) as response:
        
        if response.status_code != 200:
            response.failure(f"登录HTTP状态码错误:{response.status_code}")
            return None
        
        res = response.json()

        if res.get("code") != 0:
            response.failure(f"登录接口业务code码错误:{res}")
            return None
        
        if res.get("data") is None:
            response.failure(f"登录接口data返回错误:{res}")
            return None
        
        if res["data"].get("token") is None:
            response.failure(f"登录接口token返回错误:{res}")
            return None

        if not isinstance(res["data"].get("token"), str):
            response.failure(f"token类型错误:{res}")
            return None

        if res["data"].get("token").strip() == "":
            response.failure(f"token返回空值:{res}")
            return None

        response.success()

        return res["data"].get("token")