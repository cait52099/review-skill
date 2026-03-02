# Evolution Playbook - 进化实践手册

## 概述

Evolution Playbook 提供常见反模式、对标点和优先级策略，帮助 Evolution Strategist 生成高质量的改进建议。

## 常见反模式 (Anti-Patterns)

### Security 维度
| 反模式 | 描述 | 风险 |
|--------|------|------|
| Over-privileged Tools | allowed-tools 包含 Bash/Write 等高风险工具 | 高 |
| Secret Echo | 在输出中回显疑似 secrets | 高 |
| Unsafe Command | 未过滤危险命令 (rm -rf, curl|sh) | 高 |
| Missing disable-model-invocation | 审计类 skill 未禁用自动模型调用 | 中 |

### UX 维度
| 反模式 | 描述 | 风险 |
|--------|------|------|
| Vague Arguments | argument-hint 不清晰 | 中 |
| No Examples | 没有使用示例 | 低 |
| Inconsistent Naming | 参数命名不一致 | 低 |
| Missing Error Handling | 错误信息不友好 | 中 |

### Flow 维度
| 反模式 | 描述 | 风险 |
|--------|------|------|
| Linear Only | 仅有线性流程，无分支 | 中 |
| No Validation | 无中间验证点 | 高 |
| No Recovery | 失败后无法恢复 | 高 |
| Missing Exit Criteria | 无清晰的退出条件 | 中 |

### Maintainability 维度
| 反模式 | 描述 | 风险 |
|--------|------|------|
| Monolith Code | 单文件过长 (>500行) | 中 |
| No Tests | 关键逻辑无测试 | 中 |
| Tight Coupling | 模块间强耦合 | 中 |
| Missing Documentation | 核心功能无文档 | 低 |

### Cost 维度
| 反模式 | 描述 | 风险 |
|--------|------|------|
| Redundant Scans | 重复扫描相同文件 | 低 |
| No Caching | 无缓存机制 | 低 |
| Over-Fetching | 获取不必要的外部数据 | 低 |
| Sequential Only | 明明可并行却串行 | 低 |

## 对标点 (Benchmarking)

### 官方 Bundled Skills

| Skill | 亮点 | 可借鉴点 |
|-------|------|----------|
| /simplify | 并行3个 review agent | 多视角并行评审 |
| /code-review | 结构化评分体系 | 评分维度定义 |
| /test | 清晰的测试策略 | 验证驱动 |
| /plan | 分阶段工作流 | 阶段门禁 |

### 成熟度模型

```
Level 1: 基础可用
  - 基本功能工作
  - 文档完整
  - 无明显错误

Level 2: 可靠
  - 错误处理完善
  - 边界情况处理
  - 性能合理

Level 3: 优秀
  - 多维度评审
  - 进化建议
  - 可扩展架构

Level 4: 卓越
  - 自动化修复
  - 趋势分析
  - 社区生态
```

## 优先级策略

### 1. 安全优先
任何安全问题必须 P0，优先处理。

### 2. 影响力优先
影响大多数用户的改进优先于边缘case。

### 3. 成本效益
低投入高产出优先 (Quick Wins)。

### 4. 依赖关系
被依赖的改进先做。

### 5. 可逆性
风险高的改进优先有回滚方案。

## 进化维度库

### Security -> Evolution
- 建议: 最小权限原则
- 建议: 深度防御
- 建议: 安全默认

### UX -> Evolution
- 建议: 渐进式披露
- 建议: 清晰的错误信息
- 建议: 默认值友好

### Flow -> Evolution
- 建议: 幂等操作
- 建议: 中间状态保存
- 建议: 可中断恢复

### Maintainability -> Evolution
- 建议: 模块化
- 建议: 接口抽象
- 建议: 文档即代码

### Cost -> Evolution
- 建议: 按需加载
- 建议: 结果缓存
- 建议: 并行化

## 验收标准模板

每个 backlog 项必须有可测试的验收标准:

```markdown
### Acceptance Criteria

- [ ] Criterion 1 (可测试)
- [ ] Criterion 2 (可测试)
- [ ] Criterion 3 (可测试)

### Verification Method

说明如何验证每个标准:
1. 运行命令 X
2. 检查输出 Y
3. 期望结果 Z
```

## 回滚方案模板

```markdown
### Rollback Plan

1. **触发条件**: 部署后出现以下问题:
   - 问题 A
   - 问题 B

2. **回滚步骤**:
   - 步骤 1: 恢复文件 X
   - 步骤 2: 重启服务
   - 步骤 3: 验证

3. **预计时间**: X 分钟

4. **负责人**: XXX
```
