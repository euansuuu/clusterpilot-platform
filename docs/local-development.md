# ClusterPilot 本地开发与运行文档

本文说明如何在本地启动 ClusterPilot 前后端项目，以及如何切换 SQLite、MySQL、PostgreSQL 数据库。

## 1. 环境要求

本地需要安装：

- Python 3.11+
- Node.js 22+
- npm 10+
- Docker Desktop，可选，仅在使用 MySQL、PostgreSQL、Redis、OpenSearch、Prometheus 时需要

当前项目默认使用 SQLite，本地首次运行不需要启动数据库容器。

## 2. 项目结构

```text
ClusterPilot/
  backend/               # Python FastAPI 后端
  frontend/              # React + Vite 前端
  docs/                  # 项目设计、开发和运行文档
  page/                  # 原型图
  docker-compose.yml     # 本地依赖服务
  .env.example           # 环境变量示例
```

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

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt

alembic upgrade head
python -m app.scripts.seed

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

后端地址：

- 健康检查：http://127.0.0.1:8000/api/v1/health
- 就绪检查：http://127.0.0.1:8000/api/v1/ready
- OpenAPI：http://127.0.0.1:8000/docs

## 5. 启动前端

另开一个 PowerShell：

```powershell
cd C:\Code\AICode\ClusterPilot\frontend

npm install
npm run dev
```

前端地址：

```text
http://127.0.0.1:6207
```

说明：本机 Windows 保留端口范围可能覆盖 Vite 常用端口 `5173`，所以项目默认使用 `6207`。

## 6. 默认账号

执行 seed 后会创建默认管理员：

```text
用户名：admin
密码：admin123
```

## 7. 使用 MySQL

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

## 8. 使用 PostgreSQL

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

## 9. 常用命令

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

## 10. 用户管理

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

## 11. 集群接入与集群列表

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

## 12. 常见问题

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
