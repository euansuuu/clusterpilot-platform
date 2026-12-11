# ClusterPilot 开发进度看板

> 由 [`docs/PROGRESS.md`](PROGRESS.md) 自动生成，请勿手改，运行 `scripts/render_progress.py` 重新生成。
> 最近更新：2026-12-11 · 校验：`python scripts/check_progress.py`

## 总览

**总进度** `█░░░░░░░░░ 11%` · 6 / 54 完成

| 指标 | 数值 |
|---|---|
| 总任务 | 54 |
| DONE | 6 |
| DOING | 0 |
| REVIEW | 0 |
| BLOCKED | 0 |
| TODO | 48 |

| 波次 | 任务数 | 完成 | 进度 |
|---|---|---|---|
| Wave 0 · 基座 | 12 | 6 | `█████░░░░░ 50%` |
| Wave 1 · 接入与纳管闭环 | 13 | 0 | `░░░░░░░░░░ 0%` |
| Wave 2 · 可观测性 | 9 | 0 | `░░░░░░░░░░ 0%` |
| Wave 3 · 租户运营与权限 | 12 | 0 | `░░░░░░░░░░ 0%` |
| Wave 4 · 治理与支持 | 8 | 0 | `░░░░░░░░░░ 0%` |
| **合计** | **54** | **6** | **`█░░░░░░░░░ 11%`** |

### 状态分布

```mermaid
pie showData
    title 任务状态分布
    "TODO" : 48
    "DONE" : 6
```

## Wave 0 · 基座

**进度** `█████░░░░░ 50%` · 6/12 完成

| 任务 ID | 标题 | 类型 | 仓库 | 依赖 | 状态 | 负责人 | PR |
|---|---|---|---|---|---|---|---|
| CP-W0-01 | Alembic 收敛，ensure_runtime_schema 退场 | BE | backend | - | DONE | euansu | #1 |
| CP-W0-02 | 集群-租户归属与隔离模型决策 | ARCH | platform | - | DONE | euansu | ADR-0001 |
| CP-W0-03 | 安全基线：SECRET_KEY、默认口令、凭据脱敏、keytab 权限 | BE | backend | - | DONE | euansu | #2-#6 |
| CP-W0-04 | 统一任务模型、队列与 GET /tasks/{id} | BE | backend | W0-01 | DONE | euansu | #8-#9 |
| CP-W0-05 | OpenAPI 契约与前端类型生成 | BE+FE | backend, frontend | - | TODO | - | - |
| CP-W0-06 | 测试基座：conftest、storage 隔离、401/403 | QA | backend | W0-03 | DONE | euansu | #7 |
| CP-W0-07 | CI：lint / typecheck / test / audit / build | INFRA | platform | W0-05, W0-06 | TODO | - | - |
| CP-W0-08 | 本地联调环境与 .env 约定 | INFRA | platform | - | DONE | euansu | local-development.md |
| CP-W0-09 | refresh token 轮换（前后端配套） | BE+FE | backend, frontend | W0-03 | TODO | - | - |
| CP-W0-10 | 凭据引用不透明化：keytab / krb5 / opaque ID | BE | backend | W0-03 | TODO | - | - |
| CP-W0-11 | 凭据存储加密：Prometheus 口令、onboarding draft | BE | backend | W0-03 | TODO | - | - |
| CP-W0-12 | SSRF 覆盖扩展与 DNS rebinding 防护 | BE | backend | W0-03 | TODO | - | - |

## Wave 1 · 接入与纳管闭环

**进度** `░░░░░░░░░░ 0%` · 0/13 完成

| 任务 ID | 标题 | 类型 | 仓库 | 依赖 | 状态 | 负责人 | PR |
|---|---|---|---|---|---|---|---|
| CP-W1-01 | 接入任务列表 API 与页面 | BE+FE | backend, frontend | W0-04, W0-05 | TODO | - | - |
| CP-W1-02 | 接入向导步骤门禁与状态机 | BE | backend | W0-04 | TODO | - | - |
| CP-W1-03 | 接入向导前端 6 步交互 | FE | frontend | W0-05, W1-02 | TODO | - | - |
| CP-W1-04 | Kerberos 凭据上传、校验与加固 | BE | backend | W0-03 | TODO | - | - |
| CP-W1-05 | 服务发现适配器与 Hosts 解析 | BE | backend | W0-04 | TODO | - | - |
| CP-W1-06 | 连通性测试异步化 | BE | backend | W0-04 | TODO | - | - |
| CP-W1-07 | 认证与授权加固：限流、refresh 吊销、动作级权限 | BE | backend | W0-04 | TODO | - | - |
| CP-W1-08 | 集群列表/详情纳管状态与筛选 | BE+FE | backend, frontend | W1-01 | TODO | - | - |
| CP-W1-09 | 纳管操作：重新发现、同步主机、校验凭据、纳入监控 | BE+FE | backend, frontend | W1-02, W1-04, W1-05, W1-06 | TODO | - | - |
| CP-W1-10 | 集群主机与集群服务资产接口/页面 | BE+FE | backend, frontend | W1-05 | TODO | - | - |
| CP-W1-11 | 集成状态连接器健康 | BE+FE | backend, frontend | W0-04 | TODO | - | - |
| CP-W1-12 | 拆分 onboarding/service.py，service_config 只读化 | BE | backend | W1-02, W1-04, W1-05, W1-06 | TODO | - | - |
| CP-W1-13 | 接入闭环端到端冒烟 | QA | platform | W1-01 ~ W1-12 | TODO | - | - |

## Wave 2 · 可观测性

**进度** `░░░░░░░░░░ 0%` · 0/9 完成

| 任务 ID | 标题 | 类型 | 仓库 | 依赖 | 状态 | 负责人 | PR |
|---|---|---|---|---|---|---|---|
| CP-W2-01 | 集群概览聚合 | BE+FE | backend, frontend | W1-10 | TODO | - | - |
| CP-W2-02 | 资源监控 | BE+FE | backend, frontend | W2-01 | TODO | - | - |
| CP-W2-03 | 主机监控 | BE+FE | backend, frontend | W2-02 | TODO | - | - |
| CP-W2-04 | 服务监控 | BE+FE | backend, frontend | W2-02 | TODO | - | - |
| CP-W2-05 | 告警事件模型与告警中心 | BE+FE | backend, frontend | W2-02 | TODO | - | - |
| CP-W2-06 | 指标看板 | BE+FE | backend, frontend | W2-02 | TODO | - | - |
| CP-W2-07 | 作业监控（YARN RM / Spark History） | BE+FE | backend, frontend | W2-02 | TODO | - | - |
| CP-W2-08 | 运维总览聚合 | BE+FE | backend, frontend | W2-03 ~ W2-07 | TODO | - | - |
| CP-W2-09 | 日志中心与 OpenSearch | BE+FE+INFRA | backend, frontend, platform | W2-05 | TODO | - | - |

## Wave 3 · 租户运营与权限

**进度** `░░░░░░░░░░ 0%` · 0/12 完成

| 任务 ID | 标题 | 类型 | 仓库 | 依赖 | 状态 | 负责人 | PR |
|---|---|---|---|---|---|---|---|
| CP-W3-01 | 租户模型与租户管理 | BE+FE | backend, frontend | W0-02, W1-08 | TODO | - | - |
| CP-W3-02 | 资源池与配额 | BE+FE | backend, frontend | W3-01, W2-02 | TODO | - | - |
| CP-W3-03 | 权限模型：RBAC + 数据范围 | BE+FE | backend, frontend | W3-01, W1-07 | TODO | - | - |
| CP-W3-04 | 租户开通向导 | BE+FE | backend, frontend | W3-01, W3-02, W3-03 | TODO | - | - |
| CP-W3-05 | 审批中心 | BE+FE | backend, frontend | W3-02, W3-03, W3-04 | TODO | - | - |
| CP-W3-06 | 运营总览聚合 | BE+FE | backend, frontend | W3-01 ~ W3-05 | TODO | - | - |
| CP-W3-07 | Ranger 集成（只读）：策略、角色、审计 | BE+FE | backend, frontend | W3-03 | TODO | - | - |
| CP-W3-08 | Ranger 写入：策略与角色（经审批） | BE | backend | W3-07, W3-09 | TODO | - | - |
| CP-W3-09 | 租户开通执行器：审批→任务→适配器→回滚 | BE | backend | W3-04, W3-05 | TODO | - | - |
| CP-W3-10 | 集群侧租户适配器：HDFS/Hive/HBase/Doris/Linux | BE | backend | W3-09 | TODO | - | - |
| CP-W3-11 | YARN 队列分配与创建（兼容两种模式） | BE | backend | W3-09 | TODO | - | - |
| CP-W3-12 | 租户开通执行通道：Agent/SSH、最小权限与审计 | INFRA | backend, platform | W3-09 | TODO | - | - |

## Wave 4 · 治理与支持

**进度** `░░░░░░░░░░ 0%` · 0/8 完成

| 任务 ID | 标题 | 类型 | 仓库 | 依赖 | 状态 | 负责人 | PR |
|---|---|---|---|---|---|---|---|
| CP-W4-01 | 审计日志查询与页面 | BE+FE | backend, frontend | W1-07 | TODO | - | - |
| CP-W4-02 | 系统设置：用户、角色、环境 | BE+FE | backend, frontend | W3-03 | TODO | - | - |
| CP-W4-03 | 治理：数据目录 | BE+FE | backend, frontend | W3-01, W2-07 | TODO | - | - |
| CP-W4-04 | 治理：质量规则 | BE+FE | backend, frontend | W4-03 | TODO | - | - |
| CP-W4-05 | 治理：数据血缘 | BE+FE | backend, frontend | W4-03, W2-07 | TODO | - | - |
| CP-W4-06 | 治理：成本治理 | BE+FE | backend, frontend | W3-02, W2-02 | TODO | - | - |
| CP-W4-07 | 操作手册内容与帮助入口 | DOC+FE | platform, frontend | W4-01 ~ W4-06 | TODO | - | - |
| CP-W4-08 | 生产化收尾：备份、自身监控、压测 | INFRA | platform | W4-01 ~ W4-07 | TODO | - | - |

---

数据来源 `docs/PROGRESS.md`（最近更新 2026-12-11） · 由 `scripts/render_progress.py` 生成，请勿手改。
