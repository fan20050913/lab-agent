# 智能实验室预约系统（lab-agent）

面向高校实验室的预约平台：学生在线预约实验室与设备，管理员审核与维护；内置 AI 助手，用 LangGraph 编排工具调用，可查库、查规则，并在用户确认后真正落库创建预约。

## 功能

**学生端**

- 实验室列表：名称/位置搜索、分页、查看实验室设备
- 预约：选日期与时段提交，系统校验开放时间与时段冲突
- 我的预约：查看状态、取消待审核的预约

**管理端**

- 实验室管理、设备管理（增删改查、分页搜索）
- 用户管理（角色、状态、重置信息）
- 预约审核：通过 / 拒绝
- 后台任务：每分钟扫描一次，把已过期的待审核预约自动置为已取消

**AI 助手**

- 基于 LangGraph 的 Agent：`agent` 节点负责决策，`ToolNode` 执行工具，`tools_condition` 决定继续调工具还是结束
- 工具集：`search_lab_docs`（知识库检索）、`list_open_labs`、`list_lab_equipments`、`create_lab_reservation`、`get_today`
- SSE 流式返回：`status` / `tool_start` / `tool_end` / `token` / `done` / `error`，前端实时展示“正在查设备…”这类过程
- RAG：本地 `bge-small-zh-v1.5` 做中文向量化，Chroma 持久化，按相似度阈值取 top2 拼进 prompt
- 安全约束写在 system prompt 里：必须复述实验室/设备/时段并得到用户确认后才允许落库

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.13、FastAPI、SQLAlchemy 2.0、MySQL、PyMySQL、JWT、bcrypt |
| 前端 | Vue 3、Vite、Element Plus、Vue Router、axios、marked + DOMPurify |
| Agent | LangGraph、langchain-openai、DeepSeek（OpenAI 兼容接口） |
| RAG | Chroma、sentence-transformers、bge-small-zh-v1.5（本地推理，CPU） |
| 部署 | Docker、docker-compose、uvicorn |

## 目录结构

```
backend/
  app/
    api/          # 路由层：auth / user / lab / equipment / reservation / file / ai
    service/      # 业务层：含 agent_service、agent_tools、kb_service
    schemas/      # Pydantic 模型
    model/        # SQLAlchemy ORM
    common/       # 统一响应、异常处理
    dependencies/ # JWT 鉴权
    utils/        # 密码、JWT
    config.py     # 配置（从 .env 读取）
    main.py       # 应用入口、CORS、静态文件、后台任务
  data/kb/        # 知识库源文件（Markdown）
  models/         # 本地向量模型（不入库，见该目录 README）
  Dockerfile
frontend/
  src/
    views/        # 页面
    api/          # 接口封装
    router/       # 路由与登录守卫
    utils/        # axios 封装、token 存储
docker-compose.yml
```

## 快速开始

### 1. 后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt

# 配置环境变量：复制 .env.example 为 .env 并填写
copy .env.example .env

# 建库（表结构由 SQLAlchemy 自动创建）
mysql -uroot -p -e "CREATE DATABASE lab_agent DEFAULT CHARACTER SET utf8mb4;"

uvicorn app.main:app --reload --port 8000
```

接口文档：<http://localhost:8000/docs>

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

默认 <http://localhost:5173>，`/api` 与 `/uploads` 已代理到 `http://localhost:8000`。

### 3. 向量模型

RAG 需要本地模型，约 180MB，不随仓库分发。下载 `BAAI/bge-small-zh-v1.5` 放到
`backend/models/bge-small-zh-v1.5/`，详见 `backend/models/README.md`。

模型缺失时服务仍可启动，只是知识库检索不可用；`backend/data/chroma/` 会自动重建。

## 环境变量

见 `backend/.env.example`：

| 变量 | 说明 |
|---|---|
| `DATABASE_URL` | MySQL 连接串 |
| `JWT_SECRET_KEY` | JWT 签名密钥，建议 `python -c "import secrets;print(secrets.token_hex(32))"` |
| `JWT_EXPIRE_HOURS` / `JWT_ALGORITHM` | 过期时间与算法 |
| `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` | OpenAI 兼容接口（示例用 DeepSeek） |

`.env` 已在 `.gitignore` 中，不会进入版本库。

## 说明与后续计划

- 预约冲突目前靠“先查后插”，高并发下存在双写风险，计划用数据库唯一约束 + Redis 分布式锁加固
- 对话历史由前端整段回传，计划改为 Redis 存会话、服务端做上下文裁剪
- 知识库检索结果、用户鉴权信息可加 Redis 缓存以降低 MySQL 与 embedding 的压力
- 目前没有自动化测试，计划补 pytest + GitHub Actions

## License

未声明，如需开源协议可自行补充（MIT / Apache-2.0）。
