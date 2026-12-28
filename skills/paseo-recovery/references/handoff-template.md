# Handoff 模板与取证记录

准备受控 handoff 或外部快照时读取本文件。以下为恢复记录建议格式，读取 `.paseo/checkpoint.json` 时遵循项目真实 schema。路径在使用时解析为接替 Agent 可访问的绝对路径。

## 材料目录

在授权恢复目录下按任务和事件保存材料，运行时按需生成以下文件，文件名可沿用项目规范。

```text
<authorized-recovery-dir>/<taskId>/<incidentId>/
  snapshot.md            外部观察、身份、时间线和证据范围
  errors.redacted.log    脱敏错误摘录和原始材料的受控来源
  workspace-status.txt   Git 状态、diff 统计与采集时间
  checkpoint.json        最近检查点的只读快照，来源与时间见 snapshot
  recovery.json          计数、幂等键、恢复所有权和动作结果
  handoff.md             有界交接包
```

检查点缺失或损坏时在 `snapshot.md` 说明并保留源文件证据。缺失信息标明 `unknown`，禁止伪造检查点。验证进度和 Agent 自述须注明各自来源。读取日志采用限定时间段或行数，完整材料留在原有受控位置。检查点副本须检查敏感字段，脱敏后注明修改位置和校验限制，完整验证由获授权者读取受控原件。

## 外部快照模板

```markdown
# Recovery snapshot

## Identity

- taskId / incidentId / agentId / workspaceId
- Workspace absolute path / branch
- Parent agent ID or confirmed none or unknown, with evidence source
- Collector / collectedAt UTC / observedAt UTC
- Provider / model / Profile name, with credentials redacted

## Last verified progress

- Completed artifact or command result, evidence path and timestamp
- Unverified claims and missing progress
- Current operation and possible partial writes

## Failure evidence

- Failure class / stable fingerprint / firstSeen / lastSeen
- Consecutive failures / rolling five-minute failures / last effective success
- Redacted raw error excerpt, source and timestamp
- Agent lifecycle / active turn / pending permissions
- Recent timeline file and exact covered time range

## Workspace evidence

- git status --short output file and exit code
- git diff --stat output file and exit code
- Staged changes / untracked paths / relevant limitations
- Original agent stop confirmation / remaining write processes

## Checkpoint

- Original path / preserved copy path / capturedAt
- Schema version / task and workspace identity / writtenAt
- Validated completed steps / unresolved state / baseline commands

## Recovery ownership

- Parent or external coordinator identity
- Task lock or lease owner and authoritative source
- Attempt count and remaining budget / global circuit state
- Idempotency key / action / dispatch status / replacement agentId
- Missing evidence and escalation decision
```

原始错误摘录保留准确错误码和消息结构。用 `[REDACTED]` 替换敏感值，保留来源的访问控制。故障指纹使用稳定非敏感字段，例如错误类别、Provider 名与工具名，排除凭据、用户输入全文和个人信息。

## 有界交接包模板

正文同时满足 2,000 tokens 和 8,000 字符上限。无法精确计数 tokens 时，使用 2,000 UTF-8 字节的保守长度上限。长材料写入文件，通过路径按需读取。下列字段填入简短实际值。

```markdown
# Recovery handoff

## Task and authority

- Task goal and acceptance criteria
- taskId / incidentId / workspaceId / workspace absolute path
- Parent or external coordinator / recovery owner
- Authorized write paths and permitted operations
- Current agent stop confirmation and single-writer ownership reference

## Read these files

- Task brief and constraints, absolute path
- External snapshot, absolute path
- Checkpoint original and preserved copy, absolute paths or missing status
- Redacted error evidence and workspace state, absolute paths
- Recovery ledger with attempt count and idempotency key, absolute path

## Failure and attempts

- Redacted failure summary, last verified progress, evidence gaps
- Tried action / observed result / reason to stop, at most five short entries
- Recovery action number and remaining budget

## Next verified step

- First read and validate referenced state and checkpoint
- Baseline command or file containing commands and expected observations
- One concrete next step and its observable acceptance condition
- Stop or escalation conditions and recipient
```

将交接包作为接替者初始 prompt。创建前核验 Profile、预授权、预算、全局熔断和任务锁。成功后记录 Agent ID、parent 关系、工作区与幂等键。文件跨环境不可访问时先解决授权范围内的传递，再启动接替。

## 恢复记录字段

保留已有持久化记录的兼容性，按需补充以下信息。动作前预留预算和幂等键，动作后更新结果，使用项目已有原子写入或事务机制。

| 字段组 | 必需信息 |
| --- | --- |
| 身份 | taskId、incidentId、agentId、workspaceId、parent、coordinator |
| 故障窗口 | 故障域、事件 ID、首次和最后错误时间、连续计数、5 分钟内去重事件、最后有效成功证据 |
| 工具降级 | 候选顺序、已尝试候选、失败原因、下一候选、成功返回证据路径 |
| 预算 | 最大动作数、已预留和消耗次数、动作编号、冷却结束时间、Retry-After 最早允许时间 |
| 去重与所有权 | 幂等键、动作状态、锁或租约来源和持有者、停止确认、接替 Agent ID |
| 路由 | 已核实 parent、Agent 健康证据、预授权 Profile 来源、全局熔断状态与依据 |
| 验收 | 快照和检查点路径、基线命令及结果、首个进展证据、完成或升级时间 |

## 派发前与接管后核验

- [ ] 分类依据足够，确定性错误的同配置重试已停止。
- [ ] parent 已核实，顶层 Agent 自身故障由外部协调者处理。
- [ ] 取证与检查点文件可访问且已脱敏，关键进度可核实。
- [ ] 原 turn 和遗留写操作停止，同 taskId 无其他运行写者。
- [ ] 持有可靠任务锁或原子租约，已检查全局熔断。
- [ ] 预算已原子预留，同幂等键未派发，超时结果已核实。
- [ ] Profile 已发现且预授权覆盖本次切换，交接包满足长度上限。
- [ ] 接替者确认身份、范围、工作区状态和检查点，执行基线命令。
- [ ] 首个可验证进展已记录，parent 或用户已收到恢复结果。
