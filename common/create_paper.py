
def create_paper(user, paper_name, subject, grade, question_id, headers):

    with user.client.post(
        "/api/papers",
        json = {
            "paperName": paper_name,
            "subject": subject,
            "grade": grade,
            "questionIds": question_id
        },
        headers = headers,
        name = "创建试卷",
        catch_response = True
    ) as response:
        if response.status_code != 201:
            response.failure(f"创建试卷状态码错误:{response.status_code}")
            return None
            
        res = response.json()

        if res.get("code") != 0:
            response.failure(f"创建试卷业务code码错误:{res}")
            return None
        
        if res.get("data") is None:
            response.failure(f"创建试卷没有返回数据:{res}")
            return None
        
        if res["data"].get("paperId") is None:
            response.failure(f"创建试卷没有返回试卷ID:{res}")
            return None

        paper_id = res["data"]["paperId"]
        response.success()
        return paper_id