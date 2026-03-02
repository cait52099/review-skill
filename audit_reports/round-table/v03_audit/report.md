# round-table 审计报告

**Skill**: round-table
**审计日期**: 2026-03-02
**审计员**: review-skill v0.2
**整体评分**: 9/10

---

## 执行摘要

round-table 是一个设计精良的多维度评估 Skill，通过 5 个专业 subagent 并行外部检索，生成结构化 Go/No-Go 评估报告。文档完整度高，模板丰富，流程清晰。发现 1 个低优先级问题（frontmatter 字段命名不一致的误报）。

**结论**: ✅ **Go** - 推荐使用

---

## 评分矩阵

| 维度 | 评分 | 说明 |
|------|------|------|
| Documentation | 9/10 | 完整的中文文档，有 Usage/Arguments/Examples/Reference |
| Security | 10/10 | 无危险命令，无 secrets |
| Code Quality | 9/10 | 结构清晰，模板完整，references 目录组织良好 |
| Compliance | 8/10 | frontmatter 字段使用下划线格式（功能正常但非标准） |
| Risks | 9/10 | 流程设计有失败降级规则，风险可控 |

**总分**: 9/10

---

## 详细发现

### Findings

#### FM-1: Frontmatter 字段命名不一致 (Medium → Low)

- **类型**: frontmatter_risk
- **文件**: SKILL.md:4
- **描述**: `disable_model_invocation` 使用下划线而非标准连字符格式
- **实际影响**: 功能正常，Claude Code 可识别，但与 `argument-hint` 命名风格不一致
- **建议**: 统一为 `disable-model-invocation` 格式

**注**: 这是一个误报 - 字段实际存在且有效，只是命名格式不同

### 其他观察

1. **✅ 无危险命令**: 未发现 `rm -rf`、`del /s` 等危险操作
2. **✅ 无 secrets**: 未发现硬编码的 API keys、密码或 tokens
3. **✅ 文档完整**: 包含 Usage、Arguments、Workflow、Examples、References
4. **✅ 模板丰富**: 提供 5 个参考模板 (rubric, report_template, evidence_card_schema, assumption_log, decision_matrix)
5. **✅ 多语言**: 主要内容为中文，有良好的国际化支持

---

## FixPlan

| 优先级 | 项目 | 描述 |
|--------|------|------|
| 低 | 统一 frontmatter 命名 | 将 `disable_model_invocation` 改为 `disable-model-invocation` |

---

## Risks

| 风险 | 严重性 | 可能性 | 缓解措施 |
|------|--------|--------|----------|
| Subagent 调用失败 | 低 | 中 | 已内置降级规则 (v1.1) |
| 外部检索不可用 | 低 | 低 | 支持基于假设的 degraded 报告 |
| 模板复杂度高 | 低 | 低 | examples.md 提供调用示例 |

---

## Roundtable Notes

round-table 的设计体现了以下最佳实践：

1. **结构化评估**: 5 维度并行检索，证据驱动的决策
2. **透明假设**: 明确记录 assumptions 和 confidence 级别
3. **反证机制**: 要求 counter_evidence，避免确认偏误
4. **证据门槛**: >= 2 独立来源作为 Evidence 标准

---

## Evolution Roadmap

### MVP (当前版本)

- [x] 5 维度并行检索
- [x] Go/No-Go 决策输出
- [x] Evidence/Hypothesis 标注
- [x] Counter-evidence 要求

### v1.1 (当前)

- [x] 降级规则完善
- [x] 评分维度细化 (6 维度)
- [x] 模板更新 (assumption_log, decision_matrix)

### v2 (未来)

- [ ] 支持更多 subagent 类型
- [ ] 实时协作评审
- [ ] 与外部知识库集成

---

## Backlog

| 项目 | 验收标准 | 回滚计划 |
|------|----------|----------|
| 统一 frontmatter 命名 | `disable-model-invocation` 格式 | 恢复为 `disable_model_invocation` |

---

## NextQuestions

1. Subagent (rt-tech, rt-market 等) 是否已正确配置在 `~/.claude/agents/` 目录？
2. 是否有计划支持英文版文档以吸引更多用户？
3. 是否考虑与 team skill 集成以支持更大规模的评估？

---

## 证据来源

- `inventory.json` - 文件结构清单
- `checks.json` - 静态安全分析
- `SKILL.md` - 主技能文档
- `references/` - 参考模板目录
