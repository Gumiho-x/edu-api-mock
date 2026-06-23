# EDU API Mock 接口自动化测试项目

## 一、项目简介

本项目是一个基于 FastAPI Mock 服务搭建的接口测试练习项目，围绕教育业务中的“试卷管理”场景，模拟登录鉴权、创建试卷、查询试卷详情、查询试卷列表、删除试卷等核心接口，用于练习接口测试设计、自动化脚本编写和性能测试。

项目使用 requests + pytest 实现接口自动化测试，覆盖正常流程、参数校验、鉴权校验、权限校验、业务规则校验以及创建后查询、删除后回查等接口链路场景，并通过 Allure 生成测试报告，便于查看测试执行结果和失败原因。

在接口自动化测试基础上，项目进一步引入 Locust 进行基础性能测试实践，针对登录、创建试卷、查询试卷详情、删除试卷等核心接口，以及“登录 → 创建试卷 → 查询详情 → 删除试卷”的完整业务链路进行并发请求模拟，观察接口在不同虚拟用户数下的响应时间、请求成功率、失败率和吞吐量表现。

本项目重点用于展示接口测试用例设计、pytest 自动化实现、接口链路校验、测试报告生成，以及 Locust 基础性能测试能力。

---

## 二、项目目录说明

```text
EDU_API_MOCK/
├── api_test/                  # 接口自动化测试代码
│   ├── test_login.py          # 登录接口测试
│   ├── test_create_paper.py   # 创建试卷接口测试
│   ├── test_check_paper_details.py # 查询试卷详情接口测试
│   ├── test_check_paper_list.py    # 查询试卷列表接口测试
│   ├── auth.py                # 登录与 token 获取辅助函数
│   ├── create_paper.py        # 创建试卷辅助函数
│   └── Project_Address.py     # 接口地址配置
│
├── mock_server/               # FastAPI Mock 服务
│   ├── app.py                 # 接口主程序
│   ├── constants.py           # 业务状态码、枚举值等常量
│   └── response.py            # 统一响应格式
│
├── docs/                      # 项目文档
│   ├── test_cases.xlsx                  # 接口测试用例设计
│   ├── api_response_standard.md       # 接口响应格式与业务 code 说明
│   └── question_id_rule.md            # 题目 ID 规则说明
├── requirements.txt           # 项目依赖
├── pytest.ini                 # pytest 配置
├── .gitignore                 # Git 忽略文件配置
└── README.md                  # 项目说明文档
```

---

## 三、接口列表

| 接口名称     | 请求方法 | 接口地址                     | 说明                |
| -------- | ---- | ------------------------ | ----------------- |
| 登录接口     | POST | `/api/login`             | 用户登录，返回 token     |
| 创建试卷接口   | POST | `/api/papers`            | 教师创建试卷            |
| 查询试卷详情接口 | GET  | `/api/papers/{paper_id}` | 根据 paperId 查询试卷详情 |
| 查询试卷列表接口 | GET  | `/api/papers`            | 查询当前用户的试卷列表，支持筛选  |
| 删除试卷接口 | DELETE | `/api/papers/{paper_id}` | 教师删除自己创建的试卷 |

---

## 四、安装依赖

进入项目根目录后执行：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

或使用本机 Python：

```powershell
python -m pip install -r requirements.txt
```

---

## 五、启动 Mock 服务

在项目根目录执行：

```powershell
.\.venv\Scripts\python.exe -m uvicorn mock_server.app:app --reload
```

启动成功后，服务地址为：

```text
http://127.0.0.1:8000
```

---

## 六、执行自动化测试

另开一个终端，在项目根目录执行：

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

执行指定测试文件：

```powershell
.\.venv\Scripts\python.exe -m pytest api_test\test_login.py -v
```

执行全部测试并简化输出：

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
---

## 七、生成 Allure 测试报告

1. 执行 pytest，并生成 Allure 原始结果

.\.venv\Scripts\python.exe -m pytest --alluredir=allure-results

说明：

allure-results 是 Allure 的原始测试结果目录。
pytest 执行完成后，会把测试结果写入该目录。

2. 生成固定 Allure 报告目录

allure generate allure-results -o allure-report --clean

说明：

allure-report 是最终生成的固定 HTML 报告目录。
--clean 表示生成前先清理旧报告，避免旧结果残留。

3. 打开 Allure 报告

allure open allure-report

执行后会在浏览器中打开 Allure 测试报告

目录说明
allure-results/   # Allure 原始测试结果目录
allure-report/    # Allure 固定 HTML 报告目录
---

## 八、注意事项

1. 运行测试前需要先启动 FastAPI 服务。
2. 如果修改接口地址，需要同步检查 api_test/Project_Address.py 中的地址配置。

启动locust

.\.venv\Scripts\activate

python -m locust -f locustfile.py --host=http://127.0.0.1:8000

python -m locust -f locustfile.py `
  --host=http://127.0.0.1:8000 `
  --headless `
  --users 10 `
  --spawn-rate 2 `
  --run-time 30s

在edu_api_mock目录下创建文件夹 reports\login_10u_30s_20260614
mkdir reports\login_10u_30s_20260614

只在测试结束时输出最终汇报结果
--only-summary

执行 CSV 导出命令
--csv reports\locust_10u_30s

python -m locust -f locustfile.py `
  --host=http://127.0.0.1:8000 `
  --headless `
  --users 10 `
  --spawn-rate 2 `
  --run-time 30s `
  --only-summary `
  --csv reports\locust_10u_30s\locust_10u_30s