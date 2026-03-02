# Evolution Backlog Template - 进化待办清单模板

## 概述

Evolution Backlog 是 review-skill v0.2 输出的可执行改进项清单，每项包含验收标准和回滚方案。

## 标准字段

每个 backlog 项必须包含以下字段：

| 字段 | 必填 | 说明 |
|------|------|------|
| `id` | 是 | 唯一标识，格式: `EV-{序号}` |
| `theme` | 是 | 主题分类 (security/ux/flow/maintainability/cost) |
| `title` | 是 | 简短标题 |
| `description` | 是 | 详细描述 |
| `scope` | 是 | 影响的文件/模块 |
| `priority` | 是 | P0/P1/P2/P3 |
| `risk` | 是 | low/medium/high |
| `effort` | 是 | S/M/L/XL (工时估算) |
| `status` | 是 | pending/in-progress/done/blocked |
| `acceptance` | 是 | 验收标准 (可测试) |
| `rollback` | 是 | 回滚方案 |
| `created_at` | 是 | 创建时间 |
| `target_version` | 是 | 目标版本 (MVP/v1/v2) |

## 示例结构

```markdown
## Evolution Backlog

### MVP Improvements (v0.1 -> v1)

| ID | Theme | Title | Priority | Risk | Effort |
|----|-------|-------|----------|------|--------|
| EV-001 | security | Add dangerous command detection | P0 | low | S |
| EV-002 | ux | Improve argument-hint clarity | P1 | low | S |

#### EV-001: Add dangerous command detection
- **Description**: Enhance static_checks.py to detect more dangerous command patterns
- **Scope**: scripts/static_checks.py
- **Acceptance**:
  - [ ] Detects rm -rf / patterns
  - [ ] Detects curl | sh patterns
  - [ ] Unit tests pass
- **Rollback**: Revert to previous version of static_checks.py

### v1 -> v2 Roadmap

| ID | Theme | Title | Priority | Risk | Effort |
|----|-------|-------|----------|------|--------|
| EV-010 | flow | Add Evolution Roundtable | P2 | medium | M |
```

## 优先级策略

### P0 - Critical
- 安全漏洞
- 数据丢失风险
- 完全无法使用

### P1 - High
- 重要功能缺失
- 严重可用性问题
- 影响大多数用户

### P2 - Medium
- 功能改进
- UX 优化
- 性能提升

### P3 - Low
- Nice to have
- 未来考虑
- 研究性质

## 版本规划

### MVP (当前)
- 基础扫描功能
- 静态检查
- 基础报告

### v1 (短期)
- 圆桌讨论
- Evolution Strategist
- 完整 backlog

### v2 (中期)
- 自动修复建议
- 趋势分析
- 多版本对比
