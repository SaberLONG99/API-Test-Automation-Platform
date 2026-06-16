# 自动化接口测试平台

一个前后端分离的自动化接口测试平台，用于管理测试项目、接口、测试用例、流程化测试步骤，并执行用例生成 Allure 报告。

## 技术栈

- 前端：Vue 3、Vite、Vue Router、Axios
- 后端：Flask、Flask-SQLAlchemy、Pydantic、PyMySQL、Redis
- 测试执行：pytest、allure-pytest、requests、jsonpath-ng
- 数据库：MySQL

## 主要功能

- 用户登录和 Token 鉴权
- 项目管理
- 接口管理
- 测试用例管理
- 流程图方式编辑测试步骤
- 请求参数、公共参数提取和断言配置
- 测试步骤连线和执行顺序编排
- 用例执行记录查看
- Allure 测试报告查看

## 目录结构

```text
.
├── backend
│   ├── app
│   │   ├── models       # 数据模型
│   │   ├── routes       # 接口路由
│   │   ├── schemas      # 请求参数校验
│   │   ├── services     # 业务逻辑
│   │   └── utils        # 通用工具
│   ├── runner           # pytest 执行入口
│   ├── requirements.txt
│   └── run.py
├── frontend
│   ├── src
│   │   ├── api          # 前端接口封装
│   │   ├── layouts      # 后台布局
│   │   ├── router       # 路由配置
│   │   ├── utils        # Axios 封装
│   │   └── views        # 页面
│   └── package.json
└── README.md
```

## 后端启动

进入后端目录：

```bash
cd backend
```

创建并激活虚拟环境：

```bash
python -m venv venv
source venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

创建 `.env` 文件，并配置 MySQL、Redis 等信息：

```env
SECRET_KEY=dev-secret-key

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=automation_test

REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_DB=0
```

启动服务：

```bash
python run.py
```

默认地址：

```text
http://127.0.0.1:5000
```

## 前端启动

进入前端目录：

```bash
cd frontend
```

安装依赖：

```bash
npm install
```

启动开发服务：

```bash
npm run dev
```

默认地址：

```text
http://localhost:5173
```

## 用例执行说明

平台通过后端接口启动测试用例执行，后端会创建执行记录并异步调用 pytest：

```text
POST /api/run/run-test-case
```

执行完成后，会生成 Allure 结果目录和 HTML 报告目录。报告文件通过后端报告路由访问：

```text
/report/get-report/...
```

## 开发说明

- 后端配置文件 `.env` 不提交到仓库，请根据本地环境自行创建。
- `backend/reports/` 为测试报告输出目录，不提交到仓库。
- `frontend/node_modules/` 和 `frontend/dist/` 不提交到仓库。
- 首次启动后端时会自动创建数据库表。

## 当前状态

这是项目初版，已完成核心流程闭环：

```text
登录 -> 项目管理 -> 接口管理 -> 测试用例 -> 流程步骤编排 -> 运行用例 -> 查看执行记录/报告
```

后续可继续完善：

- 执行记录筛选和分页
- 报告详情展示优化
- 步骤流程图交互优化
- 更完善的接口调试能力
- 用户和权限管理
