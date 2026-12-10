# ClusterPilot 开发文档与迭代计划

本文基于 [architecture.md](./architecture.md) 制定，目标是把原型图对应的系统拆成可执行的研发阶段，明确每一阶段做什么、依赖什么、交付什么，以及如何验收。

## 1. 迭代原则

- 先打通主链路，再补齐细节：优先完成“接入集群 -> 展示集群 -> 管理 Hosts -> 管理配置 -> 查看监控和日志”的闭环。
- 先做控制面，再做深度自动化：第一阶段可以用模拟采集或人工触发，后续再增强 Agent、定时采集、自动诊断。
- 先统一数据模型和 API，再做页面细节：避免前端页面之间字段不一致，后端先稳定核心领域模型。
- 先单体模块化，后服务拆分：初期使用一个 FastAPI 应用，Worker 独立；规模变大后再拆监控、日志、作业服务。
- 每个阶段必须可演示、可测试、可回滚：阶段结束后应有可运行环境、种子数据、接口文档和基础测试。

## 2. 总体阶段

```mermaid
gantt
  title ClusterPilot 开发迭代路线
  dateFormat  YYYY-MM-DD
  section Phase 0
  工程初始化与基础设施        :p0, 2026-05-02, 7d
  section Phase 1
  基础框架与权限              :p1, after p0, 10d
  section Phase 2
  集群接入与集群列表          :p2, after p1, 15d
  section Phase 3
  Hosts 管理与服务配置        :p3, after p2, 15d
  section Phase 4
  监控概览与告警              :p4, after p3, 15d
  section Phase 5
  作业监控与日志中心          :p5, after p4, 15d
  section Phase 6
  审计、系统设置与生产化      :p6, after p5, 15d
```

实际排期应结合团队人数调整。建议 2 周一个 Sprint，每个阶段可拆成 1 到 2 个 Sprint。

## 3. Phase 0：工程初始化与基础设施

### 目标

建立前后端工程骨架、开发环境、代码规范和本地依赖，使团队可以并行开发。

### 后端功能

- 初始化 `backend` 工程。
- 引入 FastAPI、SQLAlchemy、Alembic、Pydantic、Uvicorn。
- 建立配置系统：开发、测试、生产环境配置。
- 建立 PostgreSQL、Redis 的连接封装。
- 建立统一响应、错误码、异常处理、中间件。
- 建立日志格式，包含 request_id、user_id、path、耗时。
- 提供健康检查接口：
  - `GET /api/v1/health`
  - `GET /api/v1/ready`

### 前端功能

- 初始化 `frontend` 工程。
- 配置 React、TypeScript、Vite。
- 引入 UI 组件库、路由、请求客户端、TanStack Query。
- 实现基础布局：
  - 左侧导航。
  - 顶部搜索框。
  - 环境选择。
  - 用户菜单。
  - 通知入口。
- 建立页面路由占位：
  - 首页。
  - 集群列表。
  - 接入向导。
  - Hosts 管理。
  - 服务配置。
  - 集群概览。
  - 服务监控。
  - 作业监控。
  - 日志中心。

### 基础设施

- 提供 `docker-compose.yml`：
  - PostgreSQL。
  - Redis。
  - OpenSearch，可在后续阶段启用。
  - Prometheus 或 VictoriaMetrics，可在后续阶段启用。
- 建立 `.env.example`。
- 建立 Alembic migration 流程。
- 建立后端单元测试框架。
- 建立前端 lint、typecheck、build 命令。

### 验收标准

- 本地可以启动前端和后端。
- 前端可以访问后端健康检查接口。
- 后端可以连接 PostgreSQL 和 Redis。
- OpenAPI 文档可以正常打开。
- 基础布局和所有一级页面路由可访问。

## 4. Phase 1：基础框架、认证与权限

### 目标

完成系统基础能力，让后续所有业务接口都能复用用户、角色、权限、环境和审计框架。

### 后端功能

- 用户模型：
  - 用户。
  - 角色。
  - 权限。
  - 用户角色关系。
- 登录认证：
  - `POST /api/v1/auth/login`
  - `POST /api/v1/auth/refresh`
  - `POST /api/v1/auth/logout`
  - `GET /api/v1/auth/me`
- 权限控制：
  - 菜单权限。
  - 页面动作权限。
  - 环境级资源权限。
- 环境模型：
  - 生产环境。
  - 测试环境。
  - 开发环境。
- 审计基础能力：
  - 写操作自动记录操作者、资源、动作、结果。
  - 提供审计写入工具函数，接口可在后续阶段补齐。

### 前端功能

- 登录页。
- 登录态保持和 Token 刷新。
- 路由权限守卫。
- 菜单按权限展示。
- 环境切换组件。
- 用户菜单。
- 403、404、500 页面。

### 数据库

需要完成以下表：

- `users`
- `roles`
- `permissions`
- `user_roles`
- `role_permissions`
- `environments`
- `audit_logs`

### 验收标准

- 用户可以登录并进入后台。
- 无权限用户不能访问受限路由。
- 前端菜单根据权限变化。
- 后端接口在无 Token、Token 过期、权限不足时返回明确错误。
- 关键写操作可以写入审计日志。

## 5. Phase 2：集群接入与集群列表

### 目标

打通 ClusterPilot 的第一条核心业务链路：创建接入任务、填写集群信息、验证 Kerberos、发现服务、确认入库，并在集群列表和概览页展示。

### 后端功能

- 集群模型：
  - 集群名称。
  - 集群类型：Hadoop、Doris、StarRocks、Mixed。
  - 环境。
  - 版本。
  - 状态。
  - 健康分。
  - Kerberos 关系。
- Kerberos Realm 模型：
  - Realm。
  - KDC 地址。
  - Principal。
  - Keytab 文件引用。
  - 验证状态。
- 接入任务模型：
  - 当前步骤。
  - 草稿内容。
  - 发现结果。
  - 连通性测试结果。
  - 任务状态。
- 接入向导接口：
  - `POST /api/v1/onboarding/tasks`
  - `GET /api/v1/onboarding/tasks/{task_id}`
  - `PATCH /api/v1/onboarding/tasks/{task_id}/basic-info`
  - `POST /api/v1/onboarding/tasks/{task_id}/kerberos/validate`
  - `POST /api/v1/onboarding/tasks/{task_id}/discover`
  - `POST /api/v1/onboarding/tasks/{task_id}/connectivity-check`
  - `POST /api/v1/onboarding/tasks/{task_id}/confirm`
- 集群接口：
  - `GET /api/v1/clusters`
  - `GET /api/v1/clusters/{cluster_id}`
  - `GET /api/v1/clusters/{cluster_id}/overview`
  - `GET /api/v1/clusters/{cluster_id}/topology`

### 前端功能

- 集群列表页：
  - 统计卡片。
  - 类型、状态、环境筛选。
  - 集群拓扑概要。
  - 集群表格。
  - 操作入口：概览、监控、配置、日志。
- 接入向导页：
  - 6 步 Stepper。
  - 基本信息与类型选择。
  - Kerberos 配置表单。
  - 服务信息获取方式选择。
  - 服务发现结果展示。
  - Hosts 上传结果预览。
  - 连通性测试结果。
  - 确认完成。
- 集群概览页：
  - 顶部统计。
  - 拓扑视图。
  - 资源概览。
  - 健康排行。
  - 近期告警。

### Worker 功能

- Kerberos 验证任务。
- 服务发现任务。
- 连通性测试任务。
- MVP 阶段允许先实现模拟适配器，返回符合原型的数据结构。

### 数据库

需要完成以下表：

- `clusters`
- `kerberos_realms`
- `onboarding_tasks`
- `discovered_services`
- `service_definitions`
- `service_instances`

### 验收标准

- 可以创建一个 Hadoop 集群接入任务。
- 可以保存接入草稿并刷新后恢复。
- 可以执行 Kerberos 验证、服务发现、连通性测试。
- 确认后可以在集群列表看到新集群。
- 集群概览可以展示该集群的基础信息和拓扑。

## 6. Phase 3：Hosts 管理与服务配置

### 目标

完成运维配置主链路：Hosts 文件上传、差异预览、分发任务，以及服务配置版本、对比、发布流程。

### 后端功能：Hosts 管理

- Hosts 文件上传：
  - `POST /api/v1/hosts/files`
- Hosts 文件差异：
  - `GET /api/v1/hosts/files/{version_id}/diff`
- Hosts 主机列表：
  - `GET /api/v1/hosts`
- 分发任务：
  - `POST /api/v1/hosts/distribution-tasks`
  - `GET /api/v1/hosts/distribution-tasks`
  - `GET /api/v1/hosts/distribution-tasks/{task_id}`
- 差异类型：
  - 新增。
  - 修改。
  - 删除。
  - 无变化。

### 后端功能：服务配置

- 服务配置查询：
  - `GET /api/v1/services`
  - `GET /api/v1/services/{service_id}/configs`
- 配置版本：
  - `POST /api/v1/services/{service_id}/config-versions`
  - `GET /api/v1/config-versions/{version_id}`
- 配置对比：
  - `GET /api/v1/config-versions/{base_id}/diff/{target_id}`
- 配置发布：
  - `POST /api/v1/config-releases`
  - `GET /api/v1/config-releases/{release_id}`
  - `POST /api/v1/config-releases/{release_id}/rollback`

### 前端功能

- Hosts 管理页：
  - 顶部统计。
  - 文件上传区域。
  - 内容预览和差异对比。
  - 分发策略表单。
  - 主机列表。
  - 分发任务记录。
- 服务配置页：
  - 配置服务卡片。
  - 配置版本历史。
  - 配置对比表。
  - 配置发布流程。
  - 新建变更入口。
  - 发布状态展示。

### Worker 功能

- Hosts 文件解析。
- Hosts diff 计算。
- Hosts 分发任务执行。
- 配置校验任务。
- 配置发布任务。
- 配置回滚任务。

### 数据库

需要完成以下表：

- `hosts`
- `hosts_file_versions`
- `hosts_distribution_tasks`
- `config_versions`
- `config_items`
- `config_releases`

### 验收标准

- 上传 hosts 文件后可以生成新版本。
- 可以看到新增、修改、删除、无变化的差异。
- 可以选择目标集群并创建分发任务。
- 分发任务可以展示成功、失败、部分成功状态。
- 可以创建服务配置草稿版本。
- 可以查看配置历史和配置 diff。
- 可以创建配置发布任务并查看流程状态。

## 7. Phase 4：监控概览与告警

### 目标

完成首页、资源监控、服务监控和告警看板，让平台具备可观测性基础能力。

### 后端功能

- 首页聚合接口：
  - `GET /api/v1/dashboard/summary`
  - `GET /api/v1/dashboard/topology`
  - `GET /api/v1/dashboard/alerts/recent`
  - `GET /api/v1/dashboard/activities`
- 资源监控：
  - `GET /api/v1/monitoring/resources/timeseries`
- 服务监控：
  - `GET /api/v1/monitoring/services/summary`
  - `GET /api/v1/monitoring/service-instances`
- 主机监控：
  - `GET /api/v1/monitoring/hosts`
- 告警：
  - `GET /api/v1/alerts`
  - `GET /api/v1/alerts/{alert_id}`
  - `PATCH /api/v1/alerts/{alert_id}`

### 前端功能

- 首页：
  - 平台统计卡片。
  - 集群接入关系拓扑。
  - 资源概览。
  - 健康分布。
  - 告警趋势。
  - 近期告警。
  - 平台动态。
- 服务监控页：
  - 服务健康统计。
  - 资源趋势。
  - 服务健康分布。
  - 服务卡片。
  - 主机与服务实例列表。
  - 告警事件流。
- 告警看板：
  - 告警列表。
  - 等级、状态、集群、服务筛选。
  - 告警确认、关闭、分派。

### 采集与存储

- 指标进入 Prometheus 或 VictoriaMetrics。
- 当前状态写入 PostgreSQL。
- 告警事件写入 PostgreSQL。
- 短期聚合结果可进入 Redis 缓存。

### Worker 功能

- 定时拉取集群、主机、服务指标。
- 计算健康分。
- 生成告警事件。
- 写入平台动态。

### 验收标准

- 首页可以展示真实或模拟的聚合指标。
- 服务监控页可以按集群、服务、状态筛选。
- 资源趋势图可以按时间范围查询。
- 告警可以被确认、关闭。
- 告警数量能反映到顶部通知和首页卡片。

## 8. Phase 5：作业监控与日志中心

### 目标

补齐诊断闭环：用户可以从作业或日志进入详情，查看运行状态、原始日志、结构化字段和关联告警。

### 后端功能：作业监控

- 作业统计：
  - `GET /api/v1/monitoring/jobs/summary`
- 作业列表：
  - `GET /api/v1/monitoring/jobs`
- 作业详情：
  - `GET /api/v1/monitoring/jobs/{job_id}`
- 作业日志：
  - `GET /api/v1/monitoring/jobs/{job_id}/logs`
- 支持作业类型：
  - Spark。
  - Hive SQL。
  - Flink。
  - MapReduce。
  - Doris Query。

### 后端功能：日志中心

- 日志检索：
  - `GET /api/v1/logs`
- 日志详情：
  - `GET /api/v1/logs/{log_id}`
- 日志导出：
  - `POST /api/v1/logs/export`
- 日志关联：
  - `GET /api/v1/logs/{log_id}/correlations`

### 前端功能

- 作业监控页：
  - 筛选条件。
  - 统计卡片。
  - 作业趋势图。
  - 队列资源使用。
  - 作业列表。
  - 右侧详情抽屉。
  - 详情 Tab：概览、DAG/Stage、执行器、日志。
- 日志中心页：
  - 服务日志、作业日志、操作日志、审计日志、告警事件 Tab。
  - 时间范围、集群、服务、级别、TraceID 筛选。
  - 日志列表。
  - 日志详情抽屉。
  - 原始日志展示。
  - 结构化字段。
  - 关联告警。
  - 关联作业。

### 存储

- 日志主存储使用 OpenSearch。
- 日志导出任务结果存对象存储或本地文件存储。
- 作业元数据存 PostgreSQL。
- 作业运行指标可以存时序库。

### Worker 功能

- 从 YARN、Spark History Server、Flink API、Doris FE 拉取作业信息。
- 拉取或接收日志。
- 日志解析、字段提取、TraceID 建索引。
- 日志导出异步任务。
- 日志和告警关联分析。

### 验收标准

- 可以按条件查询作业列表。
- 点击作业可以打开详情抽屉。
- 可以查询日志并打开日志详情。
- 可以通过 TraceID 精确检索。
- 日志详情可以展示关联告警和关联作业。
- 日志导出任务可以创建并下载结果。

## 9. Phase 6：审计、系统设置与生产化

### 目标

完成平台管理能力和生产部署要求，使系统具备上线条件。

### 后端功能

- 审计日志：
  - `GET /api/v1/audit-logs`
  - 支持用户、动作、资源、时间范围筛选。
- 用户管理：
  - `GET /api/v1/users`
  - `POST /api/v1/users`
  - `PATCH /api/v1/users/{user_id}`
  - `DELETE /api/v1/users/{user_id}`
- 角色管理：
  - `GET /api/v1/roles`
  - `POST /api/v1/roles`
  - `PATCH /api/v1/roles/{role_id}`
  - `DELETE /api/v1/roles/{role_id}`
- 系统设置：
  - 环境管理。
  - 通知渠道。
  - 告警规则。
  - Agent 管理。
- 生产能力：
  - API 限流。
  - 请求追踪。
  - 慢查询日志。
  - 数据库连接池配置。
  - 后台任务重试和死信处理。

### 前端功能

- 审计日志页。
- 用户管理页。
- 角色权限页。
- 系统设置页。
- Agent 管理页。
- 告警规则配置页。
- 通知渠道配置页。

### 运维与部署

- Dockerfile：
  - frontend。
  - backend api。
  - backend worker。
  - scheduler。
- Kubernetes manifests 或 Helm Chart：
  - Deployment。
  - Service。
  - Ingress。
  - ConfigMap。
  - Secret。
  - HPA。
- 数据库迁移发布流程。
- 备份恢复方案。
- 监控自身服务：
  - API QPS。
  - API 延迟。
  - Worker 队列积压。
  - 任务失败率。
  - 数据库连接数。

### 验收标准

- 审计日志覆盖所有关键写操作。
- 管理员可以维护用户、角色和权限。
- 系统配置可通过页面管理。
- 可以通过容器方式部署。
- 后端服务、Worker 和依赖组件有健康检查。
- 生产环境配置不依赖开发默认值。

## 10. 跨阶段技术任务

以下任务不适合放到单一阶段，需要持续推进。

### API 契约

- 所有接口必须有 Pydantic Schema。
- OpenAPI 文档需要包含请求示例和响应示例。
- 前端通过 OpenAPI 生成 TypeScript 类型。
- 字段命名统一使用 `snake_case` 或通过生成器转换为 `camelCase`，项目内保持一致。

### 测试

- 后端：
  - domain service 单元测试。
  - repository 测试。
  - API 集成测试。
  - Worker 任务测试。
- 前端：
  - 组件基础测试。
  - 关键页面渲染测试。
  - 表单校验测试。
  - API mock 测试。
- 端到端：
  - 登录。
  - 创建接入任务。
  - 上传 Hosts。
  - 创建配置发布。
  - 查询日志。

### 数据种子

需要提供演示数据：

- 8 到 12 个集群。
- Hadoop、Doris、StarRocks 多类型集群。
- 100+ 主机。
- 多种服务实例。
- 多条配置版本。
- 多条告警。
- 多类作业。
- 多类日志。

### 可观测性

- 后端日志必须带 request_id。
- Worker 日志必须带 task_id。
- API 响应时间需要打点。
- 后台任务成功率和失败率需要打点。
- 关键业务事件需要写平台动态。

### 安全

- 所有敏感字段脱敏。
- Keytab、密码、Token 不落明文日志。
- 写操作必须鉴权。
- 导出类接口必须审计。
- 上传文件需要大小限制、格式校验、内容校验。

## 11. 推荐 Sprint 拆分

### Sprint 1

- 完成 Phase 0。
- 完成基础布局。
- 完成后端健康检查、数据库迁移、Redis 连接。

### Sprint 2

- 完成登录、用户、角色、权限。
- 完成环境切换。
- 完成菜单权限。

### Sprint 3

- 完成集群模型、集群列表、集群详情。
- 完成接入任务基础信息和 Kerberos 配置。

### Sprint 4

- 完成服务发现、Hosts 上传、连通性测试、确认接入。
- 完成集群概览。

### Sprint 5

- 完成 Hosts 管理。
- 完成 Hosts diff 和分发任务。

### Sprint 6

- 完成服务配置版本、配置对比、配置发布。

### Sprint 7

- 完成首页聚合数据。
- 完成服务监控、资源趋势、告警列表。

### Sprint 8

- 完成作业监控和作业详情抽屉。

### Sprint 9

- 完成日志中心、日志详情、日志关联分析。

### Sprint 10

- 完成审计、系统设置、容器化部署和上线验收。

## 12. MVP 范围建议

如果需要压缩第一版范围，建议 MVP 保留：

- 登录与基础权限。
- 集群列表。
- 接入向导。
- Hosts 管理。
- 服务配置。
- 首页。
- 服务监控。
- 日志中心。

MVP 暂缓：

- 深度作业 DAG。
- 自动根因分析。
- 完整告警规则编辑器。
- 多租户复杂隔离。
- Agent 自动升级。
- 智能容量预测。

## 13. 风险与应对

### 大数据组件适配复杂

风险：不同 Hadoop、Doris、StarRocks 版本 API 差异较大。

应对：抽象 `Adapter` 接口，每种组件和版本独立实现适配器；MVP 先支持最常用版本。

### 接入任务链路长

风险：接入过程包含 Kerberos、服务发现、Hosts、连通性测试，任何一步失败都会影响体验。

应对：接入任务必须支持草稿、重试、跳步、错误详情和任务恢复。

### 日志和监控数据量大

风险：日志、指标查询拖慢业务库。

应对：业务库只存元数据和状态，日志进入 OpenSearch，指标进入时序库。

### 配置发布风险高

风险：错误配置可能影响生产集群。

应对：配置版本不可变，发布前校验，发布中记录每一步，支持回滚和审计。

### 权限边界复杂

风险：同一用户可能只允许访问部分环境或集群。

应对：后端统一做资源权限过滤，前端只做显示控制。

## 14. 交付物清单

每个阶段结束至少应交付：

- 可运行代码。
- 数据库 migration。
- API 文档。
- 前端页面。
- 种子数据或 mock 数据。
- 基础测试。
- 阶段验收说明。

最终上线前应补齐：

- 部署文档。
- 运维手册。
- 故障排查手册。
- 数据备份恢复方案。
- 权限初始化脚本。
- 演示环境初始化脚本。

