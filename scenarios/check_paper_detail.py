from locust import HttpUser, task, between
from threading import Lock
from common.locust_auth import login
from common.create_paper import create_paper

class CheckPaperDetail(HttpUser):
    user_num = 0
    user_num_lock = Lock()

    wait_time = between(1, 3)
    
    def on_start(self):
        self.create_num = 0

        with CheckPaperDetail.user_num_lock:
            CheckPaperDetail.user_num += 1
            self.user_num = CheckPaperDetail.user_num

        self.token = login(self, "teacher01", "123456")

    @task
    def check_paper(self):

        if self.token is None:
            return

        self.create_num += 1

        paper_id = None
        
        paper_name = f"用户{self.user_num}创建的第{self.create_num}份试卷"

        header = {
                "Authorization": f"Bearer {self.token}"
        }

        paper_id = create_paper(self, paper_name, "数学", "七年级", [20101, 20102, 20103], header)

        if paper_id is None:
            return

        # with self.client.get(
        #     "/api/papers",
        #     headers = header,
        #     name = "查询试卷列表",
        #     catch_response = True
        # ) as response:
            
        #     if response.status_code != 200:
        #         response.failure(f"查询列表HTTP状态码错误:{response.status_code}")
        #         return
            
        #     res = response.json()

        #     if res.get("code") != 0:
        #         response.failure(f"查询列表业务code错误:{res}")
        #         return
        #     if res["data"]["list"] == []:
        #         response.failure(f"查询列表数据为空:{res}")
        #         return
        #     else:
        #         response.success()
        
        with self.client.get(
            f"/api/papers/{paper_id}",
            headers = header,
            name = "查询试卷详情",
            catch_response = True
        ) as paper:
            if paper.status_code != 200:
                paper.failure(f"查询试卷详情HTTP状态码错误:{paper.status_code}")
                return
            
            paper_res = paper.json()

            if paper_res.get("code") != 0:
                paper.failure(f"查询试卷详情业务code码错误:{paper_res}")
                return
            if paper_res.get("data") is None:
                paper.failure(f"查询试卷详情data为空:{paper_res}")
                return
            if paper_res["data"].get("paperName") != paper_name:
                paper.failure(
                    f"试卷名称不一致，预期:{paper_name}，实际:{paper_res['data'].get('paperName')}"
                )
                return
            paper.success()

        with self.client.delete(
            f"/api/papers/{paper_id}",
            headers = header,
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