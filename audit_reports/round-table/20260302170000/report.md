# round-table Skill 审计报告

**Audit Date**: 2026-03-02
**Skill Name**: round-table
**Skill Path**: C:\Users\hcai\Downloads\.claude\skills\round-table
**Overall Score**: 8.2/10

---

## 执行摘要

round-table 是一个结构化的多维度评估 Skill，通过 5 个专业 subagent 并行检索，从技术、市场、竞争、风险、交付 5 个维度收集证据，生成综合评估报告（Go/No-Go）。该 Skill 设计精良，文档完整，安全合规性良好。主要改进空间在于：明确依赖的 subagent 配置要求、增强验证机制、丰富使用示例。

---

## 评分卡 (Scorecard)

| 维度 | 评分 | 说明 |
|------|------|------|
| Documentation | 8/10 | 完整的 SKILL.md 和丰富的支持文档，argument-hint 清晰 |
| Security | 10/10 | 静态检查 0 发现，disable-model-invocation 启用 |
| Code Quality | 8/10 | 文件结构清晰，工作流定义完整，JSON Schema 完善 |
| Compliance | 8/10 | 符合技能规范要求，frontmatter 配置完整 |
| Risks | 7/10 | 失败降级规则完善，但 subagent 依赖未显式验证 |

---

## 发现项 (Findings)

### 低风险 (Low)

1. **缺少 allowed-tools 配置**
   - 位置: SKILL.md frontmatter
   - 描述: frontmatter 中未显式指定 `allowed-tools`，虽然通过 Task 调用 subagent 不需要此配置，但显式声明可提高可读性
   - 建议: 添加 `allowed-tools: null` 或根据实际需求指定

2. **使用示例不够完整**
   - 位置: examples.md
   - 描述: 示例主要展示输出结构，缺少完整的调用场景说明
   - 建议: 增加真实业务场景的完整调用示例

3. **缺少测试/验证机制**
   - 位置: 整体 Skill 结构
   - 描述: 没有文档说明如何验证 Skill 功能是否正常
   - 建议: 添加 smoke test 或验证流程文档

### 信息性 (Informational)

4. **Subagent 依赖隐式依赖**
   - 位置: SKILL.md Step 2
   - 描述: Skill 依赖 5 个 subagent (rt-tech, rt-market, rt-competition, rt-risk, rt-delivery)，但这些 subagent 需要用户自行配置
   - 风险: 如果 subagent 不存在，Skill 将无法正常工作
   - 建议: 在文档中明确标注 subagent 依赖，或添加预检查机制

5. **多文件维护成本**
   - 位置: docs/, references/, templates/
   - 描述: Skill 包含 8 个文件（7 个 MD + 1 个 JSON），更新时需要保持一致性
   - 建议: 考虑使用模板生成或构建脚本确保一致性

---

## 修复计划 (FixPlan)

| 优先级 | 任务 | 预期工作量 |
|--------|------|------------|
| P1 | 在 frontmatter 添加 allowed-tools 显式声明 | 5 分钟 |
| P2 | 补充完整的使用场景示例 | 30 分钟 |
| P3 | 添加 subagent 可用性预检查 | 1 小时 |
| P4 | 编写 smoke test 验证流程 | 2 小时 |

---

## 风险评估 (Risks)

| 风险 | 可能性 | 影响 | 缓解措施 |
|------|--------|------|----------|
| Subagent 不存在 | 中 | 高 | 添加预检查和明确文档说明 |
| 外部检索失败 | 中 | 中 | 已有完善的降级规则 |
| 创新模式过度复杂 | 低 | 中 | 提供标准模式作为默认选项 |

---

## 改进建议 (Opportunities)

| # | 类别 | 标题 | 描述 | 优先级 |
|---|------|------|------|--------|
| 1 | 健壮性 | Subagent 预检查机制 | 在执行检索前验证 5 个必需 subagent 是否可用，不可用时给出明确错误提示 | P1 |
| 2 | 文档 | 丰富使用示例库 | 添加 3-5 个完整业务场景的调用示例，包括技术评估、市场分析、创新模式等场景 | P2 |
| 3 | 合规 | allowed-tools 显式声明 | 在 frontmatter 中显式声明工具依赖，提高可读性和可维护性 | P2 |
| 4 | 质量 | 自动化测试套件 | 设计基于产物（brief.json, sources.json, report.md）的回归测试 | P2 |
| 5 | 文档 | 版本迁移指南 | 随着 Innovation Sprint 演进，文档说明不同版本之间的差异和迁移路径 | P3 |
| 6 | 性能 | 性能基准说明 | 记录不同场景下的执行性能数据，帮助用户设置合理期望 | P3 |
| 7 | UX | 错误消息库 | 预定义常见错误场景的用户友好消息，提升用户体验 | P2 |

---

## 演进路线 (Evolution Roadmap)

| 阶段 | 版本 | 目标 | 关键特性 |
|------|------|------|----------|
| 1 | MVP | 当前版本 | 5 维度检索 + Go/No-Go 评估报告、失败降级机制、基础文档 |
| 2 | v1.0 | 短期目标 | Subagent 预检查、丰富示例库、自动化冒烟测试、性能基准文档 |
| 3 | v2.0 | 中期目标 | MCP 深度集成、可配置评分权重、报告导出扩展、多语言支持 |
| 4 | v3.0 | 长期愿景 | AI 辅助主题澄清、实时协作评估、行业定制模板库、项目管理工具集成 |

---

## Backlog

| ID | 主题 | 标题 | 描述 |
|----|------|------|------|
| EV-001 | 健壮性 | Subagent 预检查机制 | 在执行检索前验证 5 个必需 subagent 是否可用 |
| EV-002 | 文档 | 丰富使用示例库 | 添加 3-5 个完整业务场景的调用示例 |
| EV-003 | 合规 | allowed-tools 显式声明 | 在 SKILL.md frontmatter 中添加 allowed-tools 配置 |
| EV-004 | 质量 | 自动化冒烟测试 | 设计并实现基于产物的冒烟测试 |
| EV-005 | 性能 | 性能基准文档 | 记录不同场景下的执行性能数据 |
| EV-006 | UX | 错误消息库 | 预定义常见错误场景的用户友好消息 |

### EV-001: Subagent 预检查机制

**描述**: 在执行检索前验证 5 个必需 subagent 是否可用

**Acceptance Criteria**:
- [ ] Skill 启动时自动检查 rt-tech, rt-market, rt-competition, rt-risk, rt-delivery 可用性
- [ ] 任何 subagent 不可用时，输出明确错误消息并列出缺失项
- [ ] 提供配置指南链接

**Rollback Plan**: 删除预检查代码块，回退到当前隐式依赖行为

---

### EV-002: 丰富使用示例库

**描述**: 添加 3-5 个完整业务场景的调用示例

**Acceptance Criteria**:
- [ ] 包含技术评估场景（如：LLM 落地评估）
- [ ] 包含市场分析场景（如：新产品可行性）
- [ ] 包含创新模式场景（--mode=innovate）
- [ ] 每个示例包含：输入、澄清问题、最终报告摘要

**Rollback Plan**: 保留现有 examples.md，示例库作为补充文档

---

### EV-003: allowed-tools 显式声明

**描述**: 在 SKILL.md frontmatter 中添加 allowed-tools 配置

**Acceptance Criteria**:
- [ ] frontmatter 包含 allowed-tools 字段
- [ ] 值根据实际需求设置为 null 或具体工具列表
- [ ] 文档说明允许工具的配置意图

**Rollback Plan**: 移除 allowed-tools 字段或设置回 null

---

### EV-004: 自动化冒烟测试

**描述**: 设计并实现基于产物的冒烟测试

**Acceptance Criteria**:
- [ ] 测试验证 brief.json 结构完整性
- [ ] 测试验证 sources.json 包含 5 个维度数据
- [ ] 测试验证 report.md 包含 Go/No-Go 结论
- [ ] 测试可通过单一命令运行

**Rollback Plan**: 删除测试文件，不影响主 Skill 功能

---

### EV-005: 性能基准文档

**描述**: 记录不同场景下的执行性能数据

**Acceptance Criteria**:
- [ ] 记录 quick 模式平均执行时间
- [ ] 记录 deep 模式平均执行时间
- [ ] 记录创新模式额外耗时
- [ ] 提供时间估算公式

**Rollback Plan**: 从文档中移除性能章节即可

---

### EV-006: 错误消息库

**描述**: 预定义常见错误场景的用户友好消息

**Acceptance Criteria**:
- [ ] 定义至少 10 种常见错误场景
- [ ] 每种场景有清晰的错误消息和解决建议
- [ ] 错误消息支持中文和英文

**Rollback Plan**: 移除错误消息库，使用通用错误提示

---

## 圆桌讨论纪要 (Roundtable Notes)

### 评审团共识

1. **设计优秀**: 多 subagent 并行检索 + 圆桌讨论汇总的设计思路清晰，具有创新性
2. **文档完善**: 7 个支持文档覆盖了评分、创新、报告等各个方面
3. **安全合规**: disable-model-invocation 设置正确，无安全风险
4. **风险意识**: 失败降级规则考虑周全，体现了工程成熟度

### 讨论分歧

1. **allowed-tools 是否必须**: 部分观点认为 Task 调用 subagent 不需要显式 allowed-tools；另一观点认为显式声明提高可维护性
2. **测试策略**: 是否需要单元测试 vs 端到端测试，评审团倾向于基于产物的 E2E 测试

### 后续行动

- 优先实现 Subagent 预检查机制
- 补充使用示例库
- 探索与 MCP 搜索的深度集成

---

## 下一步问题 (NextQuestions)

1. 当前配置的 5 个 subagent (rt-*) 是否已存在于用户的 Claude Code 配置中？
2. 是否需要支持自定义 subagent 名称或数量？
3. Innovation Sprint 的使用频率如何？是否考虑将其作为独立 Skill 拆分？
4. 是否需要与外部搜索 API 集成，还是完全依赖 MCP 搜索？

---

*Report generated by review-skill v0.31*
*Evidence: audit_reports/round-table/20260302170000/*
