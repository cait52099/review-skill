# Skill Audit Report Template

## Summary

| Field | Value |
|-------|-------|
| **Skill Name** | {skill_name} |
| **Audit Date** | {audit_date} |
| **Overall Score** | {overall_score}/10 |
| **Auditor** | review-skill v0.32 |

## Scorecard

| Dimension | Score (1-10) | Notes |
|-----------|-------------|-------|
| Documentation | {doc_score} | {doc_notes} |
| Security | {security_score} | {security_notes} |
| Code Quality | {quality_score} | {quality_notes} |
| Compliance | {compliance_score} | {compliance_notes} |
| Risks | {risk_score} | {risk_notes} |

## Findings

### High Severity

{finding_high}

### Medium Severity

{finding_medium}

### Low Severity

{finding_low}

### Non-executable Mentions (Doc Examples)

{finding_doc_examples}

> **Note (v0.32)**: Items in this section are documentation examples (e.g., `rm -rf` shown in rollback instructions). They are downgraded to INFO severity and do not require remediation. Use `--doc-danger=on` if you need original severity assessment.

### Agent Frontmatter Checks

{finding_invocation_checks}

> **Note (v0.33)**: This section shows results from agent YAML frontmatter validation. Invalid frontmatter will cause agent loading/invocation failures. See `invocation_checks.json` for details.

## FixPlan

| Priority | Issue | Action | Effort |
|----------|-------|--------|--------|
| 1 | {fix_1} | {action_1} | {effort_1} |
| 2 | {fix_2} | {action_2} | {effort_2} |
| 3 | {fix_3} | {action_3} | {effort_3} |

## Risks

{risk_section}

### Risk Matrix

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| {risk_1} | {like_1} | {impact_1} | {mit_1} |

---

## 改进建议 (Opportunities)

_本节列出改进机会点。**重要**：即使 findings=0，也必须提供至少 5 条建议。_

| # | 类别 | 建议标题 | 描述 | 优先级 |
|---|------|----------|------|--------|
| 1 | {opp_1_cat} | {opp_1_title} | {opp_1_desc} | {opp_1_prio} |
| 2 | {opp_2_cat} | {opp_2_title} | {opp_2_desc} | {opp_2_prio} |
| 3 | {opp_3_cat} | {opp_3_title} | {opp_3_desc} | {opp_3_prio} |
| 4 | {opp_4_cat} | {opp_4_title} | {opp_4_desc} | {opp_4_prio} |
| 5 | {opp_5_cat} | {opp_5_title} | {opp_5_desc} | {opp_5_prio} |

### 建议详情

#### 1. {opp_1_title}
- **类别**: {opp_1_cat}
- **描述**: {opp_1_desc_full}
- **预期收益**: {opp_1_benefit}
- **实现难度**: {opp_1_effort}

#### 2. {opp_2_title}
- **类别**: {opp_2_cat}
- **描述**: {opp_2_desc_full}
- **预期收益**: {opp_2_benefit}
- **实现难度**: {opp_2_effort}

#### 3. {opp_3_title}
- **类别**: {opp_3_cat}
- **描述**: {opp_3_desc_full}
- **预期收益**: {opp_3_benefit}
- **实现难度**: {opp_3_effort}

#### 4. {opp_4_title}
- **类别**: {opp_4_cat}
- **描述**: {opp_4_desc_full}
- **预期收益**: {opp_4_benefit}
- **实现难度**: {opp_4_effort}

#### 5. {opp_5_title}
- **类别**: {opp_5_cat}
- **描述**: {opp_5_desc_full}
- **预期收益**: {opp_5_benefit}
- **实现难度**: {opp_5_effort}

---

## Roundtable Notes

_This section contains multi-perspective analysis from the Evolution Roundtable (v0.2)._

### Security Reviewer

- **Score**: X/5
- **Key Findings**:
  - Finding 1
  - Finding 2
- **Recommendations**:
  - Recommendation 1

### UX Reviewer

- **Score**: X/5
- **Key Findings**:
  - Finding 1
  - Finding 2
- **Recommendations**:
  - Recommendation 1

### Flow Reviewer

- **Score**: X/5
- **Key Findings**:
  - Finding 1
  - Finding 2
- **Recommendations**:
  - Recommendation 1

### Maintainability Reviewer

- **Score**: X/5
- **Key Findings**:
  - Finding 1
  - Finding 2
- **Recommendations**:
  - Recommendation 1

### Cost Reviewer

- **Score**: X/5
- **Key Findings**:
  - Finding 1
  - Finding 2
- **Recommendations**:
  - Recommendation 1

### Consensus Points

- [Consensus finding 1]
- [Consensus finding 2]

### Conflict Points

- [Conflicting view 1]
- [Conflicting view 2]

---

## Policy & Gates

_This section documents skill-level policy gates for Write/Edit tools and model invocation boundaries (v0.33)._

### Skill Type Classification

| Attribute | Value |
|-----------|-------|
| **Category** | {skill_category} (audit/workflow/unknown) |
| **Confidence** | {skill_confidence} (high/medium/low) |
| **Matched Keywords** | {matched_keywords} |

### Model Invocation Boundaries

| Check | Status | Notes |
|-------|--------|-------|
| disable-model-invocation | {dmi_status} | {dmi_notes} |
| Model call boundaries documented | {boundary_status} | {boundary_notes} |

### Write/Edit Policy Gates

| Gate | Required | Present | Finding |
|------|----------|---------|---------|
| Write Scope Declaration | Yes | {write_scope_present} | {write_scope_finding} |
| Apply Gate (read-only default) | Yes | {apply_gate_present} | {apply_gate_finding} |
| Rollback Strategy | Yes | {rollback_present} | {rollback_finding} |

---

## Decisions (ADR-lite)

_This section contains executable decisions from the Evolution Roundtable to resolve conflict points (v0.33)._

### Decision {dec_id}: {dec_title}

- **Status**: {dec_status} (proposed/accepted/deferred)
- **Context**: {dec_context}
- **Decision**: {dec_decision}
- **Consequences**: {dec_consequences}

#### Acceptance Criteria

- [ ] {dec_ac_1}
- [ ] {dec_ac_2}

#### Rollback Plan

- Step 1: {dec_rb_1}
- Step 2: {dec_rb_2}

---

## Evolution Roadmap

_Recommended evolution path from MVP to v2._

### Current State: MVP (v0.1)

Current version features:
- Basic skill scanning
- Static security checks
- Simple report generation

### Phase 1: v1 (Short-term)

**Target**: 1-2 months

| ID | Item | Priority | Effort |
|----|------|----------|--------|
| v1-1 | Add argument validation | P0 | S |
| v1-2 | Improve error messages | P1 | S |
| v1-3 | Add --deep mode | P1 | M |

### Phase 2: v2 (Mid-term)

**Target**: 3-6 months

| ID | Item | Priority | Effort |
|----|------|----------|--------|
| v2-1 | Auto-fix suggestions | P2 | L |
| v2-2 | Trend analysis | P2 | M |
| v2-3 | Multi-skill comparison | P3 | L |

---

## Backlog

_Actionable improvement items with acceptance criteria and rollback plans._ **重要**：即使无高优先级修复项，也必须提供至少 5 条 backlog 条目。

### MVP Improvements

| ID | Theme | Title | Priority | Risk | Effort |
|----|-------|-------|----------|------|--------|
| EV-001 | security | Add dangerous command detection | P0 | low | S |
| EV-002 | ux | Improve argument-hint clarity | P1 | low | S |

#### EV-001: [Title]
- **Description**: [Detailed description]
- **Scope**: [Affected files/modules]
- **Acceptance**:
  - [ ] Criterion 1 (testable)
  - [ ] Criterion 2 (testable)
- **Rollback**:
  - Step 1: [Rollback action]
  - Step 2: [Rollback action]

#### EV-002: [Title]
- **Description**: [Detailed description]
- **Scope**: [Affected files/modules]
- **Acceptance**:
  - [ ] Criterion 1 (testable)
- **Rollback**:
  - Step 1: [Rollback action]

### v1 -> v2 Roadmap Items

| ID | Theme | Title | Priority | Risk | Effort |
|----|-------|-------|----------|------|--------|
| EV-010 | flow | Add Evolution Roundtable | P2 | medium | M |

---

## NextQuestions

1. {question_1}
2. {question_2}
3. {question_3}

---

*Generated by review-skill v0.32 - Claude Code Skill Auditor*
