# EDU API Mock 接口自动化与基础性能测试项目

## 一、项目简介

本项目基于 FastAPI 搭建教育业务 Mock 服务，模拟试卷管理场景中的登录鉴权、创建试卷、查询试卷详情、查询试卷列表、删除试卷等接口。

项目使用 `requests + pytest` 实现接口自动化测试，覆盖接口正常流程、参数校验、鉴权校验、权限校验、业务规则校验及接口链路回查。

在接口自动化基础上，项目引入 `Locust` 进行基础性能测试，针对核心接口和业务链路进行并发请求模拟，用于观察响应时间、请求成功率、失败率和吞吐量表现。

---

## 二、技术栈

| 类型      | 技术 / 工具          |
| ------- | ---------------- |
| 编程语言    | Python 3.12      |
| Mock 服务 | FastAPI、Uvicorn  |
| 接口请求    | requests         |
| 自动化测试   | pytest           |
| 测试报告    | Allure           |
| 性能测试    | Locust           |
| 依赖管理    | requirements.txt |

---

## 三、项目目录说明

```text
EDU_API_MOCK/
├── api_test/                         # pytest 接口自动化测试代码
│   ├── Project_Address.py            # 接口地址配置
│   ├── auth.py                       # 登录与 token 获取辅助函数
│   ├── conftest.py                   # pytest 公共 fixture 配置
│   ├── create_paper.py               # 创建试卷辅助函数
│   ├── delete_paper.py               # 删除试卷辅助函数
│   ├── test_login.py                 # 登录接口测试
│   ├── test_create_paper.py          # 创建试卷接口测试
│   ├── test_check_paper_details.py   # 查询试卷详情接口测试
│   ├── test_check_paper_list.py      # 查询试卷列表接口测试
│   └── test_delete_paper.py          # 删除试卷接口测试
│
├── common/                           # Locust 公共方法封装
│   ├── __init__.py
│   ├── locust_auth.py                # Locust 登录方法
│   └── create_paper.py               # Locust 创建试卷方法
│
├── docs/                             # 项目文档
│   ├── api_response_standard.md      # 接口响应格式与业务 code 说明
│   ├── question_id_rule.md           # 题目 ID 规则说明
│   └── test_cases.xlsx               # 接口测试用例设计
│
├── mock_server/                      # FastAPI Mock 服务
│   ├── __init__.py
│   ├── app.py                        # Mock 服务主程序
│   ├── constants.py                  # 业务 code、试卷状态等常量
│   └── response.py                   # 统一响应格式封装
│
├── scenarios/                        # Locust 性能测试场景
│   ├── __init__.py
│   ├── check_paper_detail.py         # 创建试卷 → 查询详情 → 删除试卷链路
│   └── check_paper_list.py           # 创建试卷 → 查询列表 → 删除试卷链路
│
├── .gitignore                        # Git 忽略文件配置
├── README.md                         # 项目说明文档
├── locustfile.py                     # Locust 入口文件
├── pytest.ini                        # pytest 配置文件
├── requirements.txt                  # 项目依赖文件
└── run_allure.bat                    # Allure 报告快捷运行脚本
```

---

## 四、接口列表

| 接口名称     | 请求方法   | 接口地址                     |
| -------- | ------ | ------------------------ |
| 登录接口     | POST   | `/api/login`             |
| 创建试卷接口   | POST   | `/api/papers`            |
| 查询试卷详情接口 | GET    | `/api/papers/{paper_id}` |
| 查询试卷列表接口 | GET    | `/api/papers`            |
| 删除试卷接口   | DELETE | `/api/papers/{paper_id}` |

---

## 五、登录账号

| 角色 | 账号 | 密码 |
|---|---|---|
| 教师 | teacher01 | 123456 |
| 教师 | teacher02 | 123456 |
| 学生 | student01 | 123456 |

---

## 六、安装依赖

进入项目根目录后，创建并激活虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

安装项目依赖：

```powershell
python -m pip install -r requirements.txt
```

---

## 七、启动 Mock 服务

在项目根目录执行：

```powershell
python -m uvicorn mock_server.app:app --reload
```

启动成功后，服务地址为：

```text
http://127.0.0.1:8000
```

接口文档地址：

```text
http://127.0.0.1:8000/docs
```

---

## 八、执行接口自动化测试

执行全部测试：

```powershell
python -m pytest -q
```

执行指定测试文件：

```powershell
python -m pytest api_test\test_login.py -v
```

---

## 九、生成 Allure 测试报告

生成 Allure 原始结果：

```powershell
python -m pytest --alluredir=allure-results
```

生成 HTML 报告：

```powershell
allure generate allure-results -o allure-report --clean
```

打开报告：

```powershell
allure open allure-report
```

说明：

* `allure-results/`：Allure 原始测试结果目录
* `allure-report/`：Allure HTML 报告目录

---

## 十、Locust 基础性能测试

启动 Locust Web UI：

```powershell
python -m locust -f locustfile.py --host=http://127.0.0.1:8000
```

启动后访问：

```text
http://localhost:8089
```

命令行模式执行性能测试：

```powershell
python -m locust -f locustfile.py --host=http://127.0.0.1:8000 --headless --users 10 --spawn-rate 2 --run-time 30s --only-summary
```

导出 CSV 结果：

```powershell
python -m locust -f locustfile.py --host=http://127.0.0.1:8000 --headless --users 10 --spawn-rate 2 --run-time 30s --only-summary --csv reports\locust_10u_30s
```

---

## 十一、测试覆盖范围

| 模块       | 覆盖内容                          |
| -------- | ----------------------------- |
| 登录接口     | 登录成功、参数校验、登录失败                |
| 创建试卷接口   | 创建成功、参数校验、鉴权校验、权限校验、业务规则校验    |
| 查询试卷详情接口 | 查询成功、鉴权校验、权限校验、数据不存在校验        |
| 查询试卷列表接口 | 查询成功、筛选查询、空数据查询、权限校验          |
| 删除试卷接口   | 删除成功、鉴权校验、权限校验、数据不存在校验、重复删除校验 |
| 性能测试     | 核心接口及试卷业务链路的基础并发测试            |

---

## 十二、项目特点

* 使用 FastAPI 搭建 Mock 服务，独立模拟接口业务规则
* 使用 pytest 对接口正常、异常、权限、鉴权场景进行自动化校验
* 封装登录、创建试卷等公共方法，减少重复代码
* 覆盖创建后查询、删除后回查等接口链路校验
* 使用 Allure 生成测试报告
* 使用 Locust 对核心接口和业务链路进行基础性能测试

---

## 十三、相关文档

| 文档                              | 说明                |
| ------------------------------- | ----------------- |
| `docs/api_response_standard.md` | 接口响应格式与业务 code 说明 |
| `docs/question_id_rule.md`      | 题目 ID 规则说明        |
| `docs/test_cases.xlsx`          | 接口测试用例设计          |

---

## 十四、注意事项

* 执行接口自动化测试前，需要先启动 FastAPI Mock 服务
* 修改接口地址后，需要同步检查 `api_test/Project_Address.py`
* 查看 Allure 报告前，需要本地已安装 Allure 命令行工具
* Locust 性能测试会产生测试数据，脚本执行过程中会进行创建和删除操作
