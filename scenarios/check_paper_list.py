from locust import HttpUser, task, between
from common.locust_auth import login
from common.create_paper import create_paper

class CheckPaperList(HttpUser):

    wait_time = between(1,3)

    def on_start(self):
        
        self.token = login(self, "teacher02", "654321")

    @task
    def check_paper_list(self):
        
        headers = {
            "Authorization": f"Bearer {self.token}"
        }

        paper_id = create_paper(self, "查询试卷列表", "英语", "七年级", [30101,30102,30103], headers)

        with self.client.get(
            "/api/papers/",
            headers = headers,
            name = "查询试卷列表",
            catch_response = True
        ) as response:
            if response.status_code != 200:
                response.failure(f"查询试卷列表HTTP状态码错误:{response.status_code}")
                return None
            
            res = response.json()

            if res.get("code") != 0:
                response.failure(f"查询试卷列表code码错误:{res}")
                return None
            
            if res.get("data") is None:
                response.failure(f"查询试卷列表data返回错误:{res}")
                return None
            
            if res["data"].get("list") is None:
                response.failure(f"查询试卷列表list返回错误:{res}")
                return None

            if not isinstance(res["data"].get("list"), list):
                response.failure(f"list类型错误:{res}")
                return None

            if res["data"].get("list") == []:
                response.failure(f"list返回空值:{res}")
                return None

            response.success()
            
        with self.client.delete(
            f"/api/papers/{paper_id}",
            headers = headers,
            name = "删除试卷",
            catch_response = True
        ) as delete_response:
            if delete_response.status_code != 200:
                delete_response.failure(f"删除试卷HTTP状态码错误:{delete_response.status_code}")
                return
            
            delete_res = delete_response.json()

            if delete_res.get("code") != 0:
                delete_response.failure(f"删除试卷业务code码错误:{delete_res}")
                return
            
            if delete_res.get("data") != {}:
                delete_response.failure(f"删除试卷返回错误数据:{delete_res}")
                return
            
            else:
                delete_response.success()