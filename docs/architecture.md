# ClusterPilot 前后端架构设计

本文基于 `page` 目录下的原型图设计，覆盖首页、集群列表、接入向导、Hosts 管理、服务配置、集群概览、服务监控、作业监控、日志中心等页面。

## 1. 产品边界

ClusterPilot 是面向 Hadoop、MPP/Doris/StarRocks 及 Kerberos Realm 的集群管理平台，核心能力分为四类：

- 集群接入与运维：集群登记、Kerberos 配置、服务自动发现、Hosts 上传与分发、连通性测试。
- 配置与变更：服务配置管理、版本历史、配置对比、灰度发布、发布校验。
- 监控与诊断：集群、主机、服务、作业、资源、告警、健康分布与趋势。
- 日志与审计：服务日志、作业日志、操作日志、审计日志、告警事件、关联分析。

## 2. 总体架构

```mermaid
flowchart LR
  User["Web Console"] --> FE["Frontend SPA"]
  FE --> Gateway["API Gateway / BFF"]
  Gateway --> Auth["Auth & RBAC"]
  Gateway --> Cluster["Cluster Service"]
  Gateway --> Config["Config Service"]
  Gateway --> Monitor["Monitor Service"]
  Gateway --> Job["Job Service"]
  Gateway --> Log["Log Service"]
  Gateway --> Audit["Audit Service"]

  Cluster --> DB[(PostgreSQL)]
  Config --> DB
  Auth --> DB
  Audit --> DB
  Monitor --> TSDB[(Prometheus / VictoriaMetrics)]
  Log --> Search[(OpenSearch / Elasticsearch)]
  Job --> DB

  Agent["ClusterPilot Agent"] --> Gateway
  Agent --> Hadoop["Hadoop / YARN / HDFS / Hive / HBase / ZK"]
  Agent --> Doris["Doris / StarRocks"]
  Gateway --> Queue["Redis / RabbitMQ / Kafka"]
  Worker["Python Workers"] --> Queue
  Worker --> Hadoop
  Worker --> Doris
  Worker --> TSDB
  Worker --> Search
```

建议采用“单体优先、模块化边界清晰”的 Python 后端。初期可用一个 FastAPI 应用承载多个业务模块，任务执行和采集逻辑独立为 Worker；当监控、日志、作业规模变大后，再将 Monitor、Log、Job 模块拆为独立服务。

## 3. 前端架构

### 技术选型

- 框架：React + TypeScript + Vite。
- UI：Ant Design 或 Arco Design，适合原型中的后台表格、筛选器、抽屉、步骤条、统计卡片。
- 状态管理：TanStack Query 管服务端状态，Zustand 管 UI 偏好、侧栏、环境选择等本地状态。
- 图表：ECharts，用于资源趋势、告警趋势、健康分布、作业趋势、拓扑图。
- 路由：React Router，按业务域懒加载。
- API：OpenAPI 自动生成 TypeScript Client，降低接口字段漂移风险。

### 页面与模块拆分

```text
src/
  app/                  # 应用入口、路由、权限守卫、全局布局
  shared/               # 通用组件、请求封装、权限指令、格式化工具
  entities/             # Cluster、Host、Service、Job、Alert、Log 等领域模型
  features/
    global-search/      # 顶部全局搜索
    env-switcher/       # 环境切换
    notification/       # 告警通知与消息
  pages/
    home/               # 首页
    clusters/           # 集群列表、集群概览
    onboarding/         # 接入向导
    hosts/              # Hosts 管理
    service-config/     # 服务配置、版本历史、配置对比
    monitoring/         # 资源、主机、服务、作业监控
    logs/               # 日志中心、告警事件、关联分析
    audit/              # 审计日志
    system/             # 系统设置、用户、角色、字典
```

### 关键前端交互

- 首页与集群概览：使用卡片、趋势图、拓扑图、表格组合，数据通过聚合接口一次性加载。
- 接入向导：用 Stepper 管理 6 步流程，本地保存草稿，后端保存接入任务状态，支持刷新后恢复。
- Hosts 管理：文件上传、差异预览、影响范围预览、分发任务记录，上传后使用任务轮询或 WebSocket 展示进度。
- 服务配置：配置项编辑、版本历史、配置对比、灰度发布流程，差异表格由后端返回结构化 diff。
- 作业监控：左侧列表加右侧详情抽屉，详情抽屉包含概览、DAG/Stage、执行器、日志。
- 日志中心：分页检索、TraceID 精确搜索、详情抽屉、关联告警和关联作业，适合 URL 保留筛选条件。

### 前端权限模型

权限粒度建议按菜单、页面动作、资源范围三层控制：

- 菜单权限：是否显示集群接入、服务配置、日志中心等入口。
- 动作权限：接入集群、上传 Hosts、发布配置、回滚配置、导出日志。
- 数据权限：按环境、集群、租户或业务线限制可见资源。

前端只做体验层控制，后端必须进行最终鉴权。

## 4. Python 后端架构

### 技术选型

- Web 框架：FastAPI。
- ORM：SQLAlchemy 2.x + Alembic。
- 数据校验：Pydantic v2。
- 异步任务：Celery 或 Dramatiq，Redis/RabbitMQ 作为 Broker；如果已有 Kafka，可用于采集事件流。
- 定时调度：APScheduler 或 Celery Beat。
- 监控数据：Prometheus/VictoriaMetrics 存时序指标。
- 日志检索：OpenSearch/Elasticsearch。
- 业务库：PostgreSQL。
- 缓存：Redis，存会话、权限缓存、短期聚合结果、任务进度。

### 后端目录结构

```text
backend/
  app/
    main.py
    core/
      config.py          # 环境配置
      security.py        # JWT、密码、Token
      permissions.py     # RBAC 和资源权限
      errors.py          # 统一异常
      logging.py
    api/
      v1/
        router.py
        endpoints/
          auth.py
          dashboard.py
          clusters.py
          onboarding.py
          hosts.py
          services.py
          configs.py
          monitoring.py
          jobs.py
          logs.py
          alerts.py
          audit.py
          system.py
    domains/
      cluster/
      onboarding/
      host/
      service/
      config/
      monitor/
      job/
      log/
      alert/
      audit/
      user/
    infrastructure/
      db/
      redis/
      prometheus/
      opensearch/
      kerberos/
      hadoop/
      doris/
      file_storage/
    workers/
      tasks/
      collectors/
      schedulers/
    tests/
```

每个 `domains/*` 模块建议包含：

```text
models.py       # SQLAlchemy 模型
schemas.py      # Pydantic 请求/响应
repository.py   # 数据访问
service.py      # 业务编排
permissions.py  # 资源权限判断
```

## 5. 核心业务域设计

### 集群接入域

用于支撑“接入向导”页面。

核心对象：

- `Cluster`：集群名称、类型、版本、环境、状态、健康分、Kerberos Realm。
- `KerberosRealm`：Realm、KDC、Principal、Keytab 密文引用、验证状态。
- `OnboardingTask`：接入任务、当前步骤、草稿、发现结果、连通性结果、状态。
- `DiscoveredService`：自动发现的 HDFS、YARN、Zookeeper、Hive、HBase、Doris 服务和组件实例。
- `ConnectivityCheck`：服务连通测试结果、耗时、错误信息。

关键流程：

1. 保存基础信息与集群类型。
2. 验证 Kerberos 或跳过独立 MPP 集群。
3. 通过配置文件、管理接口或 Agent 发现服务。
4. 上传或生成 Hosts。
5. 运行连通性测试。
6. 确认入库并创建采集任务。

### Hosts 管理域

核心对象：

- `Host`：主机名、IP、角色、操作系统、在线状态、同步状态。
- `HostsFileVersion`：上传文件版本、内容摘要、上传人、上传时间。
- `HostsDiff`：新增、修改、删除、无变化。
- `HostsDistributionTask`：分发目标、模式、状态、成功数、失败数。

设计要点：

- 文件上传后先生成版本和 diff，不直接覆盖线上内容。
- 分发任务异步执行，支持按目标集群和集群类型筛选。
- Worker 通过 SSH、Agent 或配置管理工具分发到目标主机。

### 服务配置域

核心对象：

- `ServiceDefinition`：HDFS、YARN、Zookeeper、Hive、HBase、Doris 等服务定义。
- `ServiceInstance`：服务实例和角色，如 NameNode、ResourceManager、FE、BE。
- `ConfigVersion`：配置版本、变更说明、提交人、状态。
- `ConfigItem`：配置项 key、value、类型、是否敏感、来源。
- `ConfigRelease`：发布流程、灰度范围、校验状态、回滚版本。

设计要点：

- 配置版本不可变，编辑产生新草稿版本。
- 配置对比由后端返回结构化结果：新增、删除、修改、无变化。
- 发布走异步任务，流程包括校验、灰度、验证、完成。
- 敏感配置脱敏展示，明文只在执行时由密钥服务解密。

### 监控域

监控数据建议分为业务快照和时序指标：

- PostgreSQL 存集群、主机、服务、告警当前状态。
- Prometheus/VictoriaMetrics 存 CPU、内存、磁盘、网络、队列、服务实例等时序指标。

采集来源：

- ClusterPilot Agent。
- Prometheus Exporter。
- Hadoop/YARN/HDFS/Hive/HBase/JMX API。
- Doris/StarRocks FE API。

页面对应接口：

- 首页：平台级聚合统计、健康分布、告警趋势、近期告警、平台动态。
- 集群概览：集群级拓扑、资源概览、健康排行、集群列表。
- 服务监控：服务实例健康分布、服务卡片、实例列表、告警事件流。
- 作业监控：作业趋势、队列资源、作业列表、作业详情抽屉。

### 日志与告警域

核心对象：

- `LogRecord`：时间、来源集群、来源对象、级别、摘要、TraceID、原始日志、结构化字段。
- `AlertEvent`：告警等级、规则、根因、影响对象、状态、处理人、开始/恢复时间。
- `AlertRule`：指标规则、日志规则、静默策略、通知策略。
- `IncidentGraph`：日志、告警、主机、服务、作业的关联关系。

设计要点：

- 日志写入 OpenSearch，业务库只保存必要索引和审计记录。
- 告警事件由规则引擎生成，支持从日志和指标双来源触发。
- 日志详情页的“关联告警/关联作业”通过 TraceID、主机、服务实例、时间窗口进行关联。

## 6. 数据模型概要

```mermaid
erDiagram
  ENVIRONMENT ||--o{ CLUSTER : contains
  CLUSTER ||--o{ HOST : owns
  CLUSTER ||--o{ SERVICE_INSTANCE : runs
  CLUSTER }o--|| KERBEROS_REALM : authenticates
  CLUSTER ||--o{ ONBOARDING_TASK : created_by
  HOST ||--o{ SERVICE_INSTANCE : hosts
  SERVICE_DEFINITION ||--o{ SERVICE_INSTANCE : defines
  SERVICE_DEFINITION ||--o{ CONFIG_VERSION : has
  CONFIG_VERSION ||--o{ CONFIG_ITEM : contains
  CONFIG_VERSION ||--o{ CONFIG_RELEASE : releases
  CLUSTER ||--o{ JOB_RUN : executes
  CLUSTER ||--o{ ALERT_EVENT : raises
  HOST ||--o{ ALERT_EVENT : affects
  SERVICE_INSTANCE ||--o{ ALERT_EVENT : affects
  USER ||--o{ AUDIT_LOG : creates
```

关键表建议：

- `environments`
- `clusters`
- `kerberos_realms`
- `onboarding_tasks`
- `discovered_services`
- `hosts`
- `hosts_file_versions`
- `hosts_distribution_tasks`
- `service_definitions`
- `service_instances`
- `config_versions`
- `config_items`
- `config_releases`
- `job_runs`
- `alert_rules`
- `alert_events`
- `audit_logs`
- `users`
- `roles`
- `permissions`

## 7. API 设计

### Dashboard

- `GET /api/v1/dashboard/summary`
- `GET /api/v1/dashboard/topology`
- `GET /api/v1/dashboard/alerts/recent`
- `GET /api/v1/dashboard/activities`

### 集群

- `GET /api/v1/clusters`
- `POST /api/v1/clusters`
- `GET /api/v1/clusters/{cluster_id}`
- `GET /api/v1/clusters/{cluster_id}/overview`
- `GET /api/v1/clusters/{cluster_id}/topology`
- `GET /api/v1/clusters/{cluster_id}/health`

### 接入向导

- `POST /api/v1/onboarding/tasks`
- `GET /api/v1/onboarding/tasks/{task_id}`
- `PATCH /api/v1/onboarding/tasks/{task_id}/basic-info`
- `POST /api/v1/onboarding/tasks/{task_id}/kerberos/validate`
- `POST /api/v1/onboarding/tasks/{task_id}/discover`
- `POST /api/v1/onboarding/tasks/{task_id}/hosts`
- `POST /api/v1/onboarding/tasks/{task_id}/connectivity-check`
- `POST /api/v1/onboarding/tasks/{task_id}/confirm`

### Hosts

- `GET /api/v1/hosts`
- `POST /api/v1/hosts/files`
- `GET /api/v1/hosts/files/{version_id}/diff`
- `POST /api/v1/hosts/distribution-tasks`
- `GET /api/v1/hosts/distribution-tasks`
- `GET /api/v1/hosts/distribution-tasks/{task_id}`

### 服务配置

- `GET /api/v1/services`
- `GET /api/v1/services/{service_id}/configs`
- `POST /api/v1/services/{service_id}/config-versions`
- `GET /api/v1/config-versions/{version_id}`
- `GET /api/v1/config-versions/{base_id}/diff/{target_id}`
- `POST /api/v1/config-releases`
- `GET /api/v1/config-releases/{release_id}`
- `POST /api/v1/config-releases/{release_id}/rollback`

### 监控

- `GET /api/v1/monitoring/resources/timeseries`
- `GET /api/v1/monitoring/services/summary`
- `GET /api/v1/monitoring/service-instances`
- `GET /api/v1/monitoring/hosts`
- `GET /api/v1/monitoring/jobs/summary`
- `GET /api/v1/monitoring/jobs`
- `GET /api/v1/monitoring/jobs/{job_id}`

### 日志与告警

- `GET /api/v1/logs`
- `GET /api/v1/logs/{log_id}`
- `POST /api/v1/logs/export`
- `GET /api/v1/alerts`
- `GET /api/v1/alerts/{alert_id}`
- `PATCH /api/v1/alerts/{alert_id}`
- `GET /api/v1/alerts/{alert_id}/correlations`

### 审计与系统

- `GET /api/v1/audit-logs`
- `GET /api/v1/users`
- `GET /api/v1/roles`
- `GET /api/v1/permissions`

## 8. 异步任务与实时更新

适合异步执行的任务：

- 服务自动发现。
- Kerberos 验证。
- Hosts 文件解析、差异计算、分发。
- 配置校验、发布、回滚。
- 连通性测试。
- 指标采集与健康分计算。
- 日志导出。

实时更新方式：

- 短任务：前端轮询 `GET /tasks/{task_id}`。
- 长任务和监控详情：WebSocket 或 Server-Sent Events。
- 告警通知：WebSocket 推送加浏览器通知。

任务状态建议统一：

```text
PENDING -> RUNNING -> SUCCESS
                  -> PARTIAL_SUCCESS
                  -> FAILED
                  -> CANCELED
```

## 9. 安全设计

- 登录认证：JWT Access Token + Refresh Token，企业环境可对接 LDAP/OIDC。
- 权限：RBAC + 资源范围，所有写操作进行后端鉴权。
- 密钥：Keytab、Principal 密码、SSH 凭据存入 Vault 或 KMS，业务库只保存密文引用。
- 审计：所有配置变更、Hosts 分发、发布、回滚、导出日志必须记录审计。
- 操作幂等：配置发布、Hosts 分发使用 `idempotency_key` 防止重复提交。
- 数据脱敏：敏感配置、Keytab、Token、日志中的密钥片段在返回前脱敏。

## 10. 部署架构

### 开发环境

```text
frontend: Vite dev server
backend: FastAPI + Uvicorn
postgres: Docker
redis: Docker
opensearch: Docker
prometheus: Docker
```

### 生产环境

```mermaid
flowchart TB
  LB["Load Balancer"] --> Web["Nginx Static Frontend"]
  LB --> API["FastAPI API Pods"]
  API --> PG[(PostgreSQL HA)]
  API --> Redis[(Redis Cluster)]
  API --> OS[(OpenSearch)]
  API --> VM[(VictoriaMetrics)]
  API --> MQ[(RabbitMQ / Kafka)]
  Worker["Python Worker Pods"] --> MQ
  Worker --> PG
  Worker --> OS
  Worker --> VM
  Agent["ClusterPilot Agents"] --> API
```

建议容器化部署到 Kubernetes：

- `frontend`：静态资源由 Nginx 提供。
- `api`：FastAPI 多副本，无状态。
- `worker`：按任务类型拆队列和副本数。
- `scheduler`：单副本或主备锁，负责周期任务。
- `agent`：部署在被管集群或管理节点，负责本地探测、采集和执行受控动作。

## 11. 迭代路线

### MVP

- 登录、环境切换、基础 RBAC。
- 集群列表、首页、集群概览。
- 接入向导基础流程：基础信息、Kerberos 验证、服务发现、Hosts 上传、连通性测试。
- Hosts 管理：上传、diff、分发任务。
- 服务配置：版本历史、配置对比、发布任务。
- 监控：资源趋势、服务实例列表、告警列表。
- 日志中心：检索、详情、导出。

### 第二阶段

- 作业监控详情抽屉、DAG/Stage、执行器日志。
- 告警规则、静默、通知渠道。
- 日志与告警的关联分析。
- 配置灰度发布、发布验证、自动回滚。
- Agent 管理与健康检查。

### 第三阶段

- 多租户与业务线隔离。
- 智能根因分析。
- 容量预测与成本报表。
- 插件化服务适配器，支持更多大数据组件。

