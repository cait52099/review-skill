# round-table 审计报告

**Skill**: round-table
**审计日期**: 2026-03-02
**审计版本**: review-skill v0.3
**整体评分**: 9/10

---

## 执行摘要

round-table 是一个设计精良的多维度评估 Skill，通过 5 个专业 subagent 并行外部检索，生成结构化 Go/No-Go 评估报告。文档完整度高，模板丰富，流程清晰。

**结论**: ✅ **Go** - 推荐使用

---

## 评分矩阵

| 维度 | 评分 | 说明 |
|------|------|------|
| Documentation | 9/10 | 完整的中文文档，有 Usage/Arguments/Examples/Reference |
| Security | 10/10 | 无危险命令，无 secrets |
| Code Quality | 9/10 | 结构清晰，模板完整，references 目录组织良好 |
| Compliance | 8/10 | frontmatter 使用下划线格式 (disable_model_invocation) 而非标准连字符 |
| Risks | 9/10 | 流程设计有失败降级规则，风险可控 |

---

## 静态检查结果

| 检查项 | 结果 |
|--------|------|
| 危险命令 | 0 |
| 疑似 secrets | 0 |
| Frontmatter 风险 | 1 |

### Findings

#### FM-1: Frontmatter 字段命名格式 (Medium → Low)

- **类型**: frontmatter_risk
- **文件**: SKILL.md:4
- **描述**: `disable_model_invocation` 使用下划线而非标准连字符格式 `disable-model-invocation`
- **实际影响**: 功能正常，Claude Code 可识别，但与 `argument-hint` 命名风格不一致
- **状态**: 误报 - 字段实际存在且有效

---

## 文件结构

```
round-table/
├── SKILL.md (7.3 KB)
├── examples.md (2.7 KB)
└── references/
    ├── assumption_log_template.md
    ├── decision_matrix_template.md
    ├── evidence_card_schema.json
    ├── report_template.md
    └── rubric.md
```

---

## 优点

1. ✅ 完整的中文文档
2. ✅ 5 个参考模板 (rubric, report_template, evidence_card_schema, assumption_log, decision_matrix)
3. ✅ 内置失败降级规则
4. ✅ 无危险命令或 secrets
5. ✅ 证据门槛设计 (>= 2 独立来源)
6. ✅ 反证机制 (counter-evidence)
7. ✅ 6 维度评分体系

---

## FixPlan

| 优先级 | 项目 | 描述 |
|--------|------|------|
| 低 | 统一 frontmatter 命名 | 将 `disable_model_invocation` 改为 `disable-model-invocation` |

---

## Risks

| 风险 | 严重性 | 可能性 | 缓解措施 |
|------|--------|--------|----------|
| Subagent 调用失败 | 低 | 中 | 已内置降级规则 |
| 外部检索不可用 | 低 | 低 | 支持 degraded 报告 |

---

## NextQuestions

1. Subagent (rt-tech, rt-market 等) 是否已正确配置在 `~/.claude/agents/`？
2. 是否计划支持英文版文档？
3. 是否考虑与 team skill 集成？

---

## 证据来源

- `inventory.json` - 7 files, 24,217 bytes
- `checks.json` - 1 finding (frontmatter误报)
- `context.md` - 证据摘要
