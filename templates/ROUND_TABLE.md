# Roundtable Template - 圆桌会议模板

## 概述

Roundtable 是 review-skill v0.2 引入的多角色并行评审机制，模拟专家圆桌讨论，从不同维度对 skill 进行全面评估。

## 角色定义

### 1. Security Reviewer
- **职责**: 评估技能的安全性
- **关注点**:
  - 危险命令检测 (dangerous commands)
  - 疑似 secrets 泄露
  - frontmatter 配置风险
  - allowed-tools 是否过度宽松

### 2. UX Reviewer
- **职责**: 评估用户体验和可用性
- **关注点**:
  - argument-hint 是否清晰
  - 文档完整性
  - 示例是否充分
  - 错误处理是否友好

### 3. Flow Reviewer
- **职责**: 评估工作流设计
- **关注点**:
  - 步骤是否逻辑清晰
  - 是否有清晰的入口/出口
  - 是否有适当的验证点
  - 是否支持恢复/重试

### 4. Maintainability Reviewer
- **职责**: 评估代码可维护性
- **关注点**:
  - 代码复杂度
  - 模块化程度
  - 文档与代码一致性
  - 依赖管理

### 5. Cost Reviewer
- **职责**: 评估资源消耗和成本
- **关注点**:
  - 执行时间
  - 外部依赖
  - API 调用成本
  - 并发/并行开销

### 6. Evolution Strategist (新增)
- **职责**: 提出进化建议和路线图
- **关注点**:
  - 当前版本成熟度
  - 短期改进点 (MVP -> v1)
  - 中期发展路线 (v1 -> v2)
  - 长期愿景

## 圆桌流程

### Phase 1: 独立评审 (Parallel)
每个 reviewer 基于 evidence (inventory.json, checks.json, context.md) 独立给出：
- 评分 (1-5)
- 发现 (findings)
- 建议 (recommendations)

### Phase 2: 观点汇总 (Convergence)
汇总所有 reviewer 观点，识别：
- **共识点**: 多数 reviewer 同意的发现
- **冲突点**: 不同 reviewer 相反的观点
- **遗漏点**: 无人覆盖的重要维度

### Phase 3: 进化规划 (Evolution)
由 Evolution Strategist 整合：
- Roadmap: MVP -> v1 -> v2 演进路线
- Backlog: 可执行的改进项清单

## 输出格式

### Round Table Notes

```
## Roundtable Notes

### Security Reviewer
- **Score**: X/5
- **Findings**:
  - Finding 1
  - Finding 2
- **Recommendations**:
  - Recommendation 1

### UX Reviewer
...

### Consensus
- [List of agreed findings]

### Conflicts
- [List of conflicting views]
```

## 证据驱动原则

所有 reviewer 必须基于以下证据进行评审：
1. `inventory.json` - 文件结构
2. `checks.json` - 静态检查结果
3. `context.md` - 压缩后的证据摘要

禁止凭空臆测，所有结论必须有证据支撑。
