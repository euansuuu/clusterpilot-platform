# ClusterPilot

ClusterPilot is a cluster management platform prototype for Hadoop, MPP/Doris/StarRocks, Kerberos, monitoring, jobs, logs, and audit workflows.

## Phase 0 Local Setup

1. Copy `.env.example` to `.env`.
2. SQLite is the default database and needs no database container:

```env
DATABASE_URL=sqlite:///./clusterpilot.db
```

For PostgreSQL:

```powershell
docker compose up -d postgres redis
```

Then set:

```powershell
$env:DATABASE_URL="postgresql+psycopg://clusterpilot:clusterpilot@localhost:5432/clusterpilot"
```

For MySQL instead of PostgreSQL:

```powershell
docker compose --profile mysql up -d mysql redis
```

Then set:

```powershell
$env:DATABASE_URL="mysql+pymysql://clusterpilot:clusterpilot@localhost:3306/clusterpilot"
```

Redis is still recommended for later phases, but Phase 1 authentication can run without it.

3. Start the backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python -m app.scripts.seed
uvicorn app.main:app --reload
```

4. Start the frontend:

```powershell
cd frontend
npm install
npm run dev
```

Useful URLs:

- Frontend: http://localhost:6207
- Backend health: http://localhost:8000/api/v1/health
- Backend readiness: http://localhost:8000/api/v1/ready
- OpenAPI: http://localhost:8000/docs

Default development account:

- Username: `admin`
- Password: `admin123`

## 仓库结构

本项目拆分为三个 GitHub 仓库：

- `clusterpilot-platform`：文档、AGENTS.md、部署与集成测试（本仓库）
- `clusterpilot-backend`：FastAPI 后端
- `clusterpilot-frontend`：React 前端

本地三个仓库嵌套在同一个工作目录中，`frontend/` 与 `backend/` 在平台仓中被忽略。
