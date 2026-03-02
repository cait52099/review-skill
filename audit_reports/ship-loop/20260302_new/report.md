# ship-loop Skill Audit Report

**Skill**: ship-loop
**Audit Date**: 2026-03-02
**Overall Score**: 7.5/10

---

## Summary

ship-loop 是一个结构化的交付工作流 skill，结合 Team-5 并行实现、UltraQA 修复循环和 Codex 只读复核门禁。技能设计清晰，输出结构规范。

**v0.33 升级验证**:
- ✅ disable-model-invocation 不再强制为 MEDIUM finding，改为 WARN + 要求边界声明
- ✅ 新增 Policy & Gates 检查（写入范围、apply gate、rollback）
- ✅ 技能类型识别: workflow (confidence: high)

---

## Scorecard

| Dimension | Score | Notes |
|-----------|-------|-------|
| **Documentation** | 8/10 | 完整的需求说明和步骤，但缺少使用示例 |
| **Security** | 7/10 | 新增策略门禁，建议添加写入边界声明 |
| **Code Quality** | 8/10 | 脚本结构良好，schema 验证完善 |
| **Compliance** | 8/10 | 符合 skill 规范结构 |
| **Risks** | 7/10 | 存在中等策略风险，需明确边界 |

---

## Findings

### High Severity
- None

### Medium Severity

| ID | Finding | Location | Details |
|----|---------|----------|---------|
| POLICY-1 | 缺少写入范围声明 | SKILL.md | Write/Edit 工具存在但无"写入范围"声明 |
| POLICY-2 | 缺少 Apply Gate | SKILL.md | 无"默认只读 + 用户确认"描述 |
| POLICY-3 | 缺少 Rollback 策略 | SKILL.md | 无回滚/备份策略文档 |

### Low Severity

| ID | Finding | Location | Details |
|----|---------|----------|---------|
| FM-3 | 工具数量过多 | SKILL.md | 13 个工具可精简 |

### Info/Warn

| ID | Finding | Location | Details |
|----|---------|----------|---------|
| FM-1-WF | 模型调用边界需声明 | SKILL.md | workflow 类 skill 可调用外部模型，需声明边界 |

---

## FixPlan

1. **[P1]** 添加"模型调用边界"声明，说明何时调用 Codex
2. **[P1]** 添加"写入范围"声明 (.gate/ 目录)
3. **[P1]** 添加"Apply Gate"描述（只读模式 + 用户确认）
4. **[P2]** 添加 Rollback/Backup 策略说明

---

## Risks

| Risk | Severity | Mitigation |
|------|----------|------------|
| 外部模型调用边界不清晰 | Medium | 在 SKILL.md 中添加"Model Call Boundaries"章节 |
| 写入范围未限制 | Medium | 明确输出目录和目标文件类型 |

---

## Policy & Gates

### Skill Type Classification

| Attribute | Value |
|-----------|-------|
| **Category** | workflow |
| **Confidence** | high |
| **Matched Keywords** | team, execute, loop |

### Model Invocation Boundaries

| Check | Status | Notes |
|-------|--------|-------|
| disable-model-invocation | Not Set | workflow 类 skill 可接受，需声明边界 |
| Model call boundaries documented | **Missing** | 需添加"Model Call Boundaries"章节 |

### Write/Edit Policy Gates

| Gate | Required | Present | Finding |
|------|----------|---------|---------|
| Write Scope Declaration | Yes | **No** | 需声明 .gate/ 输出目录 |
| Apply Gate (read-only default) | Yes | **No** | 需描述只读模式 + 确认流程 |
| Rollback Strategy | Yes | **No** | 需添加回滚策略说明 |

---

## Decisions (ADR-lite)

### Decision DEC-001: Workflow Skill 禁用模型调用策略调整

- **Status**: accepted
- **Context**: ship-loop 是工作流类 skill，需要调用 Codex 进行代码审查。传统 audit 类 skill 应禁用模型调用，但 workflow 类 skill 设计上需要外部模型调用。
- **Decision**: 对 workflow 类 skill，disable-model-invocation 不设为 MEDIUM finding，改为 WARN 并要求在文档中声明模型调用边界
- **Consequences**:
  - 旧版: 强制要求 disable-model-invocation=true
  - 新版: 接受模型调用，但要求声明边界

#### Acceptance Criteria

- [x] 识别 skill 类型（audit vs workflow）
- [x] workflow 类 skill 不再强制要求 disable-model-invocation=true
- [x] 添加"模型调用边界声明"建议

#### Rollback Plan

- Step 1: 恢复 check_frontmatter_risks 旧逻辑
- Step 2: 对所有 skill 恢复 MEDIUM severity

---

## 改进建议 (Opportunities)

| # | Category | Title | Description | Priority |
|---|----------|-------|-------------|----------|
| 1 | Policy | 添加模型调用边界声明 | 在 SKILL.md 中添加 Model Call Boundaries 章节 | High |
| 2 | Policy | 添加写入范围声明 | 明确 .gate/ 目录为输出目标 | High |
| 3 | Policy | 添加 Apply Gate 描述 | 描述只读模式和用户确认流程 | High |
| 4 | Policy | 添加 Rollback 策略 | 描述备份和回滚机制 | Medium |
| 5 | Documentation | 添加使用示例 | 添加 2+ 实际使用示例 | Medium |
| 6 | Feature | 支持自定义 Codex 模型 | 添加 --model 参数 | Low |
| 7 | Robustness | 增强错误处理 | 添加超时和失败处理说明 | Low |
| 8 | Feature | 可配置并行度 | Team-5 数量可配置 | Low |

---

## 演进路线 (Evolution Roadmap)

### MVP (当前版本)
- Team-5 并行实现
- UltraQA 修复循环
- Codex 只读复核
- 基础输出结构

### v1.0 (短期)
- 添加模型调用边界声明支持
- 添加 Policy & Gates 检查
- 完善 schema 验证

### v2.0 (中期)
- 可配置并行度
- 超时机制
- 增强监控和日志

---

## Backlog

| ID | Theme | Title | Priority | Risk | Effort |
|----|-------|-------|----------|------|--------|
| EV-001 | policy | 添加模型调用边界声明 | P0 | low | S |
| EV-002 | policy | 添加写入范围声明 | P0 | low | S |
| EV-003 | policy | 添加 Apply Gate 描述 | P1 | low | S |
| EV-004 | policy | 添加 Rollback 策略 | P1 | low | S |
| EV-005 | documentation | 添加使用示例 | P1 | low | S |
| EV-006 | feature | 支持自定义 Codex 模型 | P2 | low | M |

#### EV-001: 添加模型调用边界声明
- **Description**: 在 SKILL.md 中添加 Model Call Boundaries 章节
- **Scope**: SKILL.md
- **Acceptance**:
  - [ ] 章节存在且描述 Codex 调用时机
  - [ ] 说明调用使用默认模型还是指定模型
- **Rollback**: 移除该章节

#### EV-002: 添加写入范围声明
- **Description**: 明确写入目标为 .gate/ 目录
- **Scope**: SKILL.md
- **Acceptance**:
  - [ ] 添加 Write Scope 章节
  - [ ] 明确输出目录
- **Rollback**: 移除该章节

#### EV-003: 添加 Apply Gate 描述
- **Description**: 描述只读模式和用户确认流程
- **Scope**: SKILL.md
- **Acceptance**:
  - [ ] 添加 Apply Gate 章节
  - [ ] 描述确认机制
- **Rollback**: 移除该章节

---

## NextQuestions

1. Codex recheck 的 sandbox 环境具体要求是什么？
2. 是否需要支持自定义 UltraQA 命令？
3. Team-5 并行任务的数量设计依据是什么？

---

## Schema Verification

✅ PASS - 改进建议: 8 items (>= 5 required)
✅ PASS - 演进路线: 3 phases (>= 1 required)
✅ PASS - Backlog: 6 items (>= 5 required with acceptance + rollback)

---

## 对比: 旧版 vs v0.33

| 项目 | 旧版 | v0.33 |
|------|------|-------|
| disable-model-invocation | MEDIUM (强制) | WARN (要求声明边界) |
| 技能类型识别 | 无 | workflow (high confidence) |
| Write/Edit 检查 | 仅工具枚举 | Policy Gates (范围+门禁+回滚) |
| 报告模板 | 无 Policy & Gates | 新增 Policy & Gates + Decisions |

---

*Generated by review-skill v0.33*
