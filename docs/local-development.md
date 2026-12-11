# ClusterPilot 本地开发与运行文档

本文说明如何在本地启动 ClusterPilot 前后端项目、配置环境变量与 CORS、切换 SQLite / MySQL / PostgreSQL 数据库，以及常见联调问题的排查。

## 1. 环境要求

本地需要安装：

- Python 3.11+
- Node.js 22+
- npm 10+
- Docker Desktop，可选，仅在使用 MySQL、PostgreSQL、Redis、OpenSearch、Prometheus 时需要

当前项目默认使用 SQLite，本地首次运行不需要启动数据库容器。

### Windows 开发机环境

当前开发机（Windows）的约定：

- Python：`C:\Environment\Python3.11\python.exe`（3.11+）。仓库内的 `backend/.venv` 若是 Linux venv，Windows 下不可用，直接使用上面的解释器或自行重建 venv。
- Node：使用 nvm 切换到 22，默认的 Node 16 无法运行 Vite 5：

  ```powershell
  nvm use 22.23.4
  ```

- Docker Desktop：可选。启动 Redis 时注意容器端口映射为 `16379`（本机 6379 被系统保留）：

  ```powershell
  cd C:\Code\AICode\ClusterPilot
  $env:REDIS_PORT="16379"; docker compose up -d redis
  ```

## 2. 项目结构

```text
ClusterPilot/            # clusterpilot-platform（本仓库：文档、脚本、compose、进度台账）
  backend/               # clusterpilot-backend（独立仓库）：Python FastAPI 后端
  frontend/              # clusterpilot-frontend（独立仓库）：React + Vite 前端
  docs/                  # 项目设计、开发和运行文档
  page/                  # 原型图
  scripts/               # 进度校验与看板生成脚本
  docker-compose.yml     # 本地依赖服务
  .env.example           # 环境变量示例
```

`backend/` 与 `frontend/` 是嵌套在工作目录中的独立 git 仓库，启动后端 / 前端时命令必须在对应目录下执行。

## 3. 默认数据库

项目默认使用 SQLite：

```env
DATABASE_URL=sqlite:///./clusterpilot.db
```

SQLite 数据库文件会生成在 `backend/clusterpilot.db`，该文件已加入 `.gitignore`。

项目也支持 MySQL 和 PostgreSQL：

```env
# MySQL
DATABASE_URL=mysql+pymysql://clusterpilot:clusterpilot@localhost:3306/clusterpilot

# PostgreSQL
DATABASE_URL=postgresql+psycopg://clusterpilot:clusterpilot@localhost:5432/clusterpilot
```

## 4. 启动后端

打开 PowerShell：

```powershell
cd C:\Code\AICode\ClusterPilot\backend

# Windows 开发机使用已安装的 Python 3.11
C:\Environment\Python3.11\python.exe -m pip install -r requirements.txt

# Redis 容器映射在 16379；未启动也可开发（登录不依赖 Redis）
$env:REDIS_URL="redis://127.0.0.1:16379/0"

C:\Environment\Python3.11\python.exe -m alembic upgrade head
C:\Environment\Python3.11\python.exe -m app.scripts.seed

C:\Environment\Python3.11\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

后端通过 pydantic-settings 读取工作目录下的 `.env`（`env_file=".env"`），因此在 `backend/` 启动时配置文件是 `backend/.env`；环境变量优先级高于 `.env`，修改后需重启进程。

后端地址：

- 健康检查：http://127.0.0.1:8000/api/v1/health
- 就绪检查：http://127.0.0.1:8000/api/v1/ready
- OpenAPI：http://127.0.0.1:8000/docs

## 5. 启动前端

另开一个 PowerShell：

```powershell
cd C:\Code\AICode\ClusterPilot\frontend

nvm use 22.23.4
npm install
npm run dev
```

前端地址：

```text
http://127.0.0.1:6207
```

说明：本机 Windows 保留端口范围可能覆盖 Vite 常用端口 `5173`，所以项目默认使用 `6207`。

前端通过 `frontend/.env.local` 指定后端地址（不提交）：

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

缺失该变量时前端会退回源码内的默认地址，可能连到错误的后端，请务必配置。

## 6. 环境变量与 .env 约定

根目录的 `.env.example` 是可提交的模板；真实配置写入 `.env` / `.env.local`，均不提交（见 `.gitignore`）。

| 位置 | 文件 | 是否提交 | 用途 |
|---|---|---|---|
| 根目录 | `.env.example` | 是 | 变量示例与本地默认值 |
| 根目录 | `.env` | 否 | docker compose 与本地脚本读取 |
| backend/ | `.env` | 否 | 后端运行时配置（在该目录启动时读取） |
| frontend/ | `.env.local` | 否 | 前端 Vite 变量 |

约定：

- 前端只使用 `VITE_*` 前缀变量，通过 `frontend/.env.local` 注入，例如 `VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1`。其他前缀不会暴露给浏览器；`VITE_*` 变量会打包进前端产物，禁止放密钥。
- 后端通过环境变量或 `backend/.env` 配置（pydantic-settings，环境变量优先）。常用项：`DATABASE_URL`、`REDIS_URL`、`BACKEND_CORS_ORIGINS`、`SECRET_KEY`、`ADMIN_INITIAL_PASSWORD`。
- 本地默认使用 SQLite：`DATABASE_URL=sqlite:///./clusterpilot.db`。
- 使用 Redis 容器时设置 `REDIS_URL=redis://127.0.0.1:16379/0`；根 `.env.example` 中的 `redis://localhost:6379/0` 对应容器映射 6379 的情况，本机映射是 16379。
- 本地开发允许使用默认 `SECRET_KEY`；生产环境必须注入至少 32 字符的强随机 `SECRET_KEY`，否则后端拒绝启动。可用 `python -c "import secrets; print(secrets.token_urlsafe(48))"` 生成。
- 生产环境必须设置 `ADMIN_INITIAL_PASSWORD` 并修改默认账号，`admin/admin123` 只限本地。
- 修改 `.env` 或环境变量后需要重启后端进程才会生效。

## 7. CORS 配置

前端（`http://127.0.0.1:6207`）访问后端（`http://127.0.0.1:8000`）属于跨域，后端必须放行前端来源。默认配置已包含：

```env
BACKEND_CORS_ORIGINS=http://localhost:6207,http://127.0.0.1:6207
```

- 多个来源用逗号分隔。
- 修改后重启后端生效。
- 更换前端端口时必须同步修改，否则浏览器控制台会报 CORS 错误。

## 8. 默认账号

执行 seed 后会创建默认管理员：

```text
用户名：admin
密码：admin123
```

## 9. 使用 MySQL

启动 MySQL 和 Redis：

```powershell
cd C:\Code\AICode\ClusterPilot
docker compose --profile mysql up -d mysql redis
```

设置数据库连接：

```powershell
$env:DATABASE_URL="mysql+pymysql://clusterpilot:clusterpilot@localhost:3306/clusterpilot"
```

初始化数据库：

```powershell
cd C:\Code\AICode\ClusterPilot\backend
alembic upgrade head
python -m app.scripts.seed
```

然后按正常方式启动后端。

## 10. 使用 PostgreSQL

启动 PostgreSQL 和 Redis：

```powershell
cd C:\Code\AICode\ClusterPilot
docker compose up -d postgres redis
```

设置数据库连接：

```powershell
$env:DATABASE_URL="postgresql+psycopg://clusterpilot:clusterpilot@localhost:5432/clusterpilot"
```

初始化数据库：

```powershell
cd C:\Code\AICode\ClusterPilot\backend
alembic upgrade head
python -m app.scripts.seed
```

然后按正常方式启动后端。

## 11. 常用命令

后端测试：

```powershell
cd C:\Code\AICode\ClusterPilot\backend
pytest
```

后端编译检查：

```powershell
cd C:\Code\AICode\ClusterPilot\backend
python -m compileall app tests
```

前端 lint：

```powershell
cd C:\Code\AICode\ClusterPilot\frontend
npm run lint
```

前端构建：

```powershell
cd C:\Code\AICode\ClusterPilot\frontend
npm run build
```

## 12. 用户管理

登录后进入：

```text
系统设置 -> 用户管理
```

当前页面支持：

- 查看用户列表。
- 按用户名、显示名称、邮箱搜索。
- 新增用户。
- 编辑显示名称、邮箱、角色、启停状态。
- 重置用户密码。
- 启用或停用账号。

用户管理能力依赖 `menu:system` 权限。默认 `admin` 账号拥有系统管理员权限，可以管理所有用户。

对应后端接口：

```text
GET   /api/v1/users
POST  /api/v1/users
PATCH /api/v1/users/{user_id}
PATCH /api/v1/users/{user_id}/password
PATCH /api/v1/users/{user_id}/status
GET   /api/v1/roles
```

## 13. 集群接入与集群列表

登录后进入：

```text
集群接入与运维 -> 接入向导
```

当前 Phase 2 支持一条可演示的接入链路：

- 创建接入任务。
- 保存集群基础信息。
- 上传 Hosts 文件，系统会解析主机名列表并同步写入 `HOSTS_SYNC_PATH` 指定的 hosts 文件。
- 上传 Keytab 文件。
- 上传 `krb5.conf` 文件。
- 填写 Principal。
- 后端确认该 Principal 存在于 Keytab 文件中，并使用上传的 `krb5.conf` 执行 `kinit -kt` 真实验证。
- 模拟服务自动发现。
- 模拟连通性测试。
- 确认接入并生成集群。
- 自动跳转到集群概览页。

接入完成后可以在：

```text
集群接入与运维 -> 集群列表
```

查看新集群，并进入集群概览。

对应后端接口：

```text
POST  /api/v1/onboarding/tasks
GET   /api/v1/onboarding/tasks/{task_id}
PATCH /api/v1/onboarding/tasks/{task_id}/basic-info
POST  /api/v1/onboarding/tasks/{task_id}/hosts
POST  /api/v1/onboarding/tasks/{task_id}/kerberos/keytab
POST  /api/v1/onboarding/tasks/{task_id}/kerberos/krb5-conf
POST  /api/v1/onboarding/tasks/{task_id}/kerberos/validate
POST  /api/v1/onboarding/tasks/{task_id}/discover
POST  /api/v1/onboarding/tasks/{task_id}/connectivity-check
POST  /api/v1/onboarding/tasks/{task_id}/confirm

GET   /api/v1/clusters
GET   /api/v1/clusters/{cluster_id}
GET   /api/v1/clusters/{cluster_id}/overview
GET   /api/v1/clusters/{cluster_id}/topology
```

Kerberos 验证要求本机可执行 `kinit` 命令。Windows 可使用 JDK 自带的 `kinit.exe`，Linux/macOS 通常来自 Kerberos 客户端包。

验证过程会：

- 先上传 hosts 文件，解析出 IP 与主机名映射，并同步写入 `HOSTS_SYNC_PATH`。
- 保存上传的 Keytab 文件到 `backend/storage/keytabs`。
- 保存上传的 `krb5.conf` 到 `backend/storage/krb5`。
- 使用 `klist -kte <keytab>` 读取 Keytab 中的 Principal 列表。
- 校验页面填写的 Principal 是否存在于 Keytab 中。
- 使用上传的 `krb5.conf`。
- 调用 `kinit -kt <keytab> <principal>`。
- 使用临时票据缓存，验证完成后自动清理。

默认 hosts 同步路径：

```env
HOSTS_SYNC_PATH=storage/hosts/hosts
```

如需同步到操作系统 hosts 文件，可改为系统路径，并确保后端进程有写权限：

```env
# Windows
HOSTS_SYNC_PATH=C:\Windows\System32\drivers\etc\hosts

# Linux/macOS
HOSTS_SYNC_PATH=/etc/hosts
```

如果本机没有 `klist`，接口会返回 `KLIST_NOT_FOUND`。如果本机没有 `kinit`，接口会返回 `KINIT_NOT_FOUND`。如果 KDC、Principal 或 Keytab 不匹配，接口会返回 `KERBEROS_AUTH_FAILED` 并带上 `kinit` 的错误信息。

## 14. 常见问题与联调排查

### 联调排查表

| 现象 | 检查 |
|---|---|
| 前端请求 404 | `VITE_API_BASE_URL` 是否带 `/api/v1` |
| CORS 错误 | `BACKEND_CORS_ORIGINS` 是否包含前端来源（`http://127.0.0.1:6207`、`http://localhost:6207`） |
| 401 循环 | refresh token 是否有效、拦截器是否重复刷新；清除本地登录态后重新登录 |
| 登录成功但菜单为空 | 用户角色是否绑定权限、seed 是否执行 |
| 数据库不一致 | `DATABASE_URL` 是否指向预期的 SQLite 文件 / PostgreSQL / MySQL |
| Redis 就绪失败 | `REDIS_URL` 端口是否为容器映射端口 `16379` |

### 前端端口无法启动

如果看到类似错误：

```text
Error: listen EACCES: permission denied 127.0.0.1:5173
```

说明该端口可能被 Windows 系统保留。项目已改用 `6207`，直接运行：

```powershell
npm run dev
```

### `/ready` 返回 degraded

`/api/v1/ready` 会检查数据库和 Redis。

- 默认 SQLite 下，如果 Redis 未启动，可能显示 Redis 异常。
- Phase 1 的登录认证不依赖 Redis，可以继续开发。
- 后续阶段涉及任务队列、缓存和实时状态时，应启动 Redis。

### 切换数据库后登录失败

切换数据库后需要重新执行：

```powershell
alembic upgrade head
python -m app.scripts.seed
```

否则新数据库里没有用户、角色、权限和环境基础数据。
