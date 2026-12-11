# AGENTS.md

ClusterPilot 开发契约：技术栈、前后端分工、联调方式、安全要求和进度跟踪约定。
所有开发者与 AI Agent 在修改本仓库前必须阅读本文件。

## 1. 项目定位

ClusterPilot 是面向大数据集群（Hadoop / MPP / Doris / StarRocks / Kerberos）的统一接入、纳管与监控运营平台。

**读写边界（硬约束）**

- 默认只读：对被管集群只做发现、读取、校验、连通性测试、监控采集。
- 唯一例外是“租户开通执行器”：在开通审批单范围内，可写入
  - Linux 组/用户（受控 Agent/SSH，最小 sudo）
  - HDFS 目录、属组、ACL、配额
  - Hive 数据库与授权
  - HBase namespace 与 ACL
  - Doris/StarRocks 用户、计算组、授权
  - Ranger policy / role
  - YARN 队列（分配已有队列，或创建队列所需的调度配置更新与 refresh）
- 仍然禁止：服务启停/重启、与租户无关的服务配置修改、hosts 下发、未出现在开通审批单中的任何写操作。
- 允许写：平台自身元数据（接入记录、凭据引用、主机与服务清单、租户、配额、权限、审批、审计）。
- 租户开通执行器必须在独立 worker 中运行，具备 dry-run、幂等键、回滚与审计，不在普通请求线程执行。

## 2. 语言与版本

| 层 | 语言 | 版本 | 工具 |
|---|---|---|---|
| 后端 | Python | 3.11+（ruff 目标 py311；uv.lock 要求 >=3.12） | FastAPI、SQLAlchemy 2、Alembic、Pydantic v2、uvicorn、pytest、ruff |
| 前端 | TypeScript | 5.6（strict） | React 18、Vite 5、Ant Design 5、TanStack Query 5、Zustand 5、React Router 6、ECharts 5、axios、ESLint 9 |
| 运行时 | Node.js | 20+，推荐 22 LTS | nvm |
| 数据库 | SQL / SQLite | 开发 SQLite；生产 PostgreSQL 16；可选 MySQL 8 | |
| 缓存 / 队列 | Redis | 7 | |
| 可观测 | Prometheus、OpenSearch | 可选 | |

**禁止**：新增语言或框架、升级主版本、引入新依赖，除非在 PR 中说明理由并获批准。

## 3. 仓库结构

项目按前后端拆分为三个仓库，本仓库为平台仓：

- `clusterpilot-platform`（本仓库）：AGENTS.md、docs、docker-compose、ops、页面原型、集成测试、进度台账。
- `clusterpilot-backend`：后端服务与 OpenAPI 契约。
- `clusterpilot-frontend`：前端应用，消费后端生成的 API 客户端。

本地目录（三个仓库嵌套在同一个工作目录）：

```text
ClusterPilot/                 # clusterpilot-platform
  AGENTS.md  docs/  docker-compose.yml  ops/  page/  icon/
  backend/                    # clusterpilot-backend（独立仓库）
  frontend/                   # clusterpilot-frontend（独立仓库）
```

后端结构：

```text
backend/app/
  api/v1/endpoints/           # HTTP 层：路由、参数、响应
  core/                       # 配置、安全、权限、错误、日志
  domains/<domain>/           # models / schemas / repository / service
  infrastructure/             # db / redis / prometheus / kerberos / hadoop / doris
  scripts/                    # seed 等一次性脚本
  workers/                    # 后台任务（规划中）
backend/alembic/versions/      # 唯一的 schema 变更来源
backend/tests/{unit,integration}
```

前端结构：

```text
frontend/src/
  app/                        # 入口、路由、主题、布局
  features/                   # 有行为的功能模块（auth、env-switcher…）
  pages/<page>/               # 页面：组件 + api.ts + types.ts
  shared/                     # 通用组件、API client、样式
```

约定：

- 一个页面一个目录；禁止 `A.tsx` 只做 `export { A } from "../B"` 的重复壳文件。
- 路由、菜单、页面目录三者必须一一对应，不允许“有页面无入口”或“有入口无页面”。
- 跨仓库的接口变化必须成对提交：后端 Schema + 前端类型/页面，在同一个任务 ID 下跟踪。
- 各仓库的简短 AGENTS.md 只列本仓库约束；完整契约以本文件为准。

## 4. 前后端分工（必须分发）

**后端负责**

- API 契约：路径、请求/响应 Schema、错误码、分页。
- 鉴权与授权：认证、RBAC、资源级归属校验。
- 业务规则：状态机、幂等、事务、审计。
- 持久化：模型、迁移、查询。
- 外部集成：Ambari、Kerberos、Prometheus、YARN、OpenSearch、Doris/StarRocks。

**前端负责**

- 展示与交互：布局、表格、图表、向导、加载/空/错误态。
- 体验层校验：必填、格式、即时反馈；不替代后端校验。
- 状态管理：TanStack Query 管服务端状态，Zustand 只放 UI 状态。
- 错误呈现：将后端错误码映射为可读提示。

**共同负责**

- OpenAPI 契约同步；字段变化必须同一 PR 内前后端一起改。
- 关键路径的联调用例与截图。

前端永远不是安全边界：菜单权限只控制显示，后端必须做最终鉴权。

## 5. 接口契约与联调

- OpenAPI 是唯一契约：后端 `http://127.0.0.1:8000/openapi.json`，文档 `/docs`。
- 前端类型应从 OpenAPI 生成（如 `openapi-typescript` 输出到 `frontend/src/shared/api/generated/`）。生成器接入前，手写类型必须与后端 Schema 逐字段一致。
- 统一错误结构：`{ "code": "...", "message": "...", "details": {}, "request_id": "..." }`。
- 统一分页：`{ "items": [], "total": 0, "page": 1, "page_size": 20 }`。
- 字段命名：后端 snake_case，前端保持 snake_case 或由生成器统一转换，禁止页面内混用。
- Mock 仅在后端未就绪时使用（MSW），合入前删除；禁止 mock 覆盖已存在的真实接口。

## 6. 本地开发与联调

### 6.1 环境（Windows）

- Python：`C:\Environment\Python3.11\python.exe`。仓库内 `backend/.venv` 是 Linux venv，Windows 下不可用。
- Node：`nvm use 22.23.4`（默认 Node 16 无法运行 Vite 5）。
- Redis：`docker compose up -d redis`。本机 6379 被系统保留，容器映射 `REDIS_PORT=16379`，后端需 `REDIS_URL=redis://127.0.0.1:16379/0`。
- 数据库：默认 SQLite `sqlite:///./clusterpilot.db`；PostgreSQL / MySQL 通过 `DATABASE_URL` 切换。

### 6.2 启动

```powershell
# Redis（可选，登录不依赖）
$env:REDIS_PORT="16379"; docker compose up -d redis

# 后端
cd backend
$env:REDIS_URL="redis://127.0.0.1:16379/0"
C:\Environment\Python3.11\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# 前端
cd frontend
nvm use 22.23.4
npm run dev          # http://127.0.0.1:6207
```

### 6.3 前端连接后端

`frontend/.env.local`（不提交）：

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

- 禁止在源码中硬编码服务器 IP；缺失 `VITE_API_BASE_URL` 时应显式报错或使用同源默认值。
- 后端 CORS 必须包含 `http://127.0.0.1:6207` 与 `http://localhost:6207`。
- 本地种子账号 `admin / admin123` 只用于开发，生产禁止。

### 6.4 联调顺序

1. 后端先写 Schema + 路由 + 测试，保证 `/docs` 可验证。
2. 检查 `GET /api/v1/health`、`GET /api/v1/ready`。
3. `POST /api/v1/auth/login` 获取 access / refresh token。
4. 前端 axios 注入 `Authorization: Bearer <access>`。
5. 401 → 刷新一次 → 重试 → 仍失败则登出；403 → 显示无权限。
6. 用 `/docs` 或 `curl` 对照实际响应，确认前端类型。
7. 字段变化：改后端 Schema → 重新生成类型 → 改 UI → 改测试，同一个 PR 完成。

### 6.5 联调排查

| 现象 | 检查 |
|---|---|
| 前端请求 404 | `VITE_API_BASE_URL` 是否带 `/api/v1` |
| CORS 错误 | `BACKEND_CORS_ORIGINS` 是否含前端来源 |
| 401 循环 | refresh token 是否有效、拦截器是否重复刷新 |
| 登录成功但菜单为空 | 用户角色权限是否为空 |
| 数据库不一致 | 是否连错 `DATABASE_URL`（SQLite 文件 vs PostgreSQL） |
| Redis 就绪失败 | `REDIS_URL` 端口是否为 16379 |

## 7. 安全要求

### 7.1 强制规则

- **密钥**：不得提交任何真实密钥、口令、token、keytab。只允许 `.env.local` 或密钥管理。`SECRET_KEY` 必须为强随机值；生产环境使用默认值时必须拒绝启动。
- **默认凭据**：`admin/admin123` 只限本地；生产必须改密并强制首次修改。
- **敏感数据**：API 不得回显 password、token、keytab 绝对路径、连接口令；只返回 `has_password`、不透明引用 ID。
- **认证**：所有业务路由默认需要认证；白名单仅 health、login、refresh。
- **授权**：动作级权限码（read / write / delete / approve），资源级归属校验；菜单权限不等于授权。
- **输入校验**：边界处校验类型、长度、格式、范围；文件上传校验大小、扩展名、魔数；Excel 解压限制条目与总量。
- **SSRF**：出站只允许 http/https，禁止私网、回环、链路本地与云元数据地址；只允许预注册资源地址。
- **Kerberos**：不得把用户上传的 `krb5.conf` 直接交给 `kinit`；由后端模板生成或严格白名单解析。principal 必须正则校验并以 `--` 与选项分隔。
- **文件**：keytab 目录 `0700`、文件 `0600`；临时 ccache 用后即删；删除集群时级联清理。
- **命令**：禁止 `shell=True`；使用 argv 数组与固定可执行路径。
- **SQL**：只允许 ORM/参数化查询；禁止拼接用户输入。
- **Token**：短期 access；refresh 可轮换与吊销；不得写入 URL 或日志。
- **前端**：默认转义；禁止对不可信内容使用 `dangerouslySetInnerHTML`；配置 CSP；不把 token 放进 URL。
- **审计**：所有写操作记录操作人、资源、动作、结果、request_id、IP。
- **依赖**：合并前执行 `pip-audit` / `npm audit`；高危必须处理或书面接受。

### 7.2 已知高风险项（修复前不得对外提供服务）

1. 默认 `SECRET_KEY` 与种子 `admin/admin123`。
2. `metadata_json` / topology 回传 SSH 口令；Prometheus 口令明文存储并回显。
3. onboarding 任务缺少归属校验（IDOR）。
4. 登录无限流、refresh 不可吊销。
5. 上传文件无大小/类型限制；用户 krb5.conf 直接进 kinit。
6. 任意 URL 出站（SSRF）。
7. `ensure_runtime_schema` 启动时改表（含 DROP）。

## 8. 编码规范

**后端**

- 分层：endpoint（HTTP）→ service（业务）→ repository（数据）。endpoint 不写复杂业务与 SQL。
- 每个 domain 包含 `models.py`、`schemas.py`、`repository.py`、`service.py`。
- 单文件目标 ≤ 500 行，超过必须拆分（例外需说明）。
- 全量类型标注；Pydantic v2；错误抛 `AppError`，禁止裸 `except`。
- 外部调用必须有超时；async 路由中禁止同步阻塞（子进程、socket、urllib、长 HTTP），应放入线程池或 worker。
- Alembic 是唯一 schema 来源；禁止运行时 DDL；每个 PR 一个迁移，含 upgrade/downgrade。

**前端**

- 目录职责：`app` 装配、`features` 行为、`pages` 页面组合、`shared` 通用。
- 服务端状态只用 TanStack Query；禁止把服务端数据复制进 Zustand。
- `strict` TypeScript；禁止 `any`；非空断言必须能证明。
- 组件不直接调用 axios；API 放在页面/功能目录的 `api.ts`。
- 每个数据页面必须处理 loading / empty / error。
- 可访问性：表单 label、键盘可达、对比度、图表附文字摘要。

## 9. 测试与质量门禁

- 后端：`pytest`。每个新接口至少覆盖成功、401、403、404/422；domain 逻辑有单测；外部依赖用 mock/fixture。
- 测试隔离：统一 `conftest.py`；storage 指向 `tmp_path`；不使用真实生产地址。
- 覆盖率目标：总体 80%，核心业务文件 70%+。
- 前端：`vitest` + Testing Library + MSW（待引入）。优先覆盖登录态、路由守卫、表单校验、接入向导、清单导入。
- 合并前必须通过：

```powershell
cd backend; C:\Environment\Python3.11\python.exe -m pytest -q; C:\Environment\Python3.11\python.exe -m ruff check .
cd frontend; npm run lint; npm run build
```

## 10. Git 与评审

- Conventional Commits：`feat|fix|refactor|test|docs|chore|ci|perf|build(scope): summary`。
- 分支：`feature/<topic>`、`fix/<topic>`、`chore/<topic>`。
- 小 PR、单一目的；必须关联任务 ID（见第 12 节）。
- 不提交：密钥、`.env*`（`.env.example` 除外）、`node_modules`、`dist`、数据库文件、日志。
- 不做与任务无关的重格式化。
- PR 必须包含：变更说明、测试证据、迁移说明（如有）、安全影响、UI 截图（前端）。

## 11. Definition of Done

- [ ] 代码完成并通过 lint / typecheck
- [ ] 单元/集成测试通过，覆盖正常与失败路径
- [ ] 401/403 与资源归属有测试
- [ ] 无密钥、无明文凭据输出
- [ ] 迁移可 upgrade/downgrade（如有）
- [ ] OpenAPI 与前端类型同步
- [ ] 文档/手册章节更新
- [ ] 审计事件已接入（写操作）
- [ ] Reviewer 通过

## 12. 任务与进度跟踪

- 任务 ID：`CP-W<波次>-<序号>`，例如 `CP-W1-03`。
- 唯一事实来源：仓库内 `docs/PROGRESS.md`（任务、状态、负责人、PR、日期）。
- 状态：`TODO` → `DOING` → `BLOCKED` / `REVIEW` → `DONE`。
- 每个 PR 标题或正文必须引用任务 ID，并在合并前更新状态。
- AI Agent 的会话上下文使用 `~/.fd-plan/<slug>/`（STATE.md、checkpoint.json、plan.md），它只用于会话连续性，不作为团队进度来源。
- 看板 `docs/progress.html` 与 `docs/DASHBOARD.md` 由脚本生成，不手工编辑。

## 13. AI Agent 规则

1. 修改前先读本文件和任务相关的 `docs/`。
2. 只改与任务相关的代码；不顺手重构无关模块。
3. 不臆造 API：以 OpenAPI 和现有代码为准。
4. 不写真实密钥、凭据、内网地址。
5. 不执行破坏性数据库操作；schema 变更只通过 Alembic。
6. 任务完成时更新 `docs/PROGRESS.md` 和相关文档。
7. 被阻塞时报告确切错误与已尝试的方案，不猜测。
8. 前端任务交给前端实现，后端任务交给后端实现，测试由测试角色编写；不要让 Agent 越界写无关文件。
