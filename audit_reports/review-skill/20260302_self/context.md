# Evidence Context: review-skill
_Generated: 2026-03-02T21:39:54.154702_

---

This context is generated from static analysis and should be used
for all review and roundtable discussions.

**Important**: This context does NOT contain actual secret values.
Any suspected secrets are marked by type and location only.

---

## File Structure

**Total Files**: 207
**Total Size**: 1940922 bytes

### File Types
- `.json`: 120 files
- `.md`: 73 files
- `.py`: 12 files
- `.pyc`: 2 files

### Key Files
#### SKILL.md
- Size: 8140 bytes
- Summary: ---
name: review-skill
description: Read-only audit tool for Claude Code skills - generates structured audit reports with findings, fix suggestions, a

#### test_fixtures/broken_agents/bad-agent.md
- Size: 180 bytes
- Summary: ---
name: bad-agent
description: This agent has broken YAML
broken_yaml: [unclosed list
---

# Bad Agent

This agent has invalid YAML frontmatter that

#### test_fixtures/broken_agents/audit/invocation_checks.json
- Size: 7865 bytes
- Summary: {
  "skill_name": "broken_agents",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\review-skill\\test_fixtures\\broken_agents",
  "scan_time": "202

#### docs/EVOLUTION_PLAYBOOK.md
- Size: 4027 bytes
- Summary: # Evolution Playbook - 进化实践手册

## 概述

Evolution Playbook 提供常见反模式、对标点和优先级策略，帮助 Evolution Strategist 生成高质量的改进建议。

## 常见反模式 (Anti-Patterns)

### Security

#### docs/RUBRIC.md
- Size: 3003 bytes
- Summary: # review-skill Smoke Test Rubric

## Overview

This document provides smoke test instructions for validating the review-skill installation.

## Smoke 

#### audit_reports/all_skills_summary.md
- Size: 2389 bytes
- Summary: # All Skills Quick Audit Summary

**Generated**: 2026-03-02T13:02:57.567385

**Total Skills Audited**: 38

## Risk Ranking (lower is better)

| Rank |

#### audit_reports/cancel/20260302_130241/summary.md
- Size: 282 bytes
- Summary: # Quick Audit Summary: cancel

**Audit Time**: 2026-03-02T13:02:41.664924

**Skill Path**: C:\Users\hcai\.claude\skills\cancel

## Findings

- Total F

#### audit_reports/cancel/20260302_130241/checks.json
- Size: 590 bytes
- Summary: {
  "skill_name": "cancel",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\cancel",
  "scan_time": "2026-03-02T13:02:41.648835",
  "total_findings

#### audit_reports/cancel/20260302_130241/inventory.json
- Size: 1485 bytes
- Summary: {
  "skill_name": "cancel",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\cancel",
  "scan_time": "2026-03-02T13:02:41.446524",
  "files": [
    

#### audit_reports/note/20260302_130245/summary.md
- Size: 278 bytes
- Summary: # Quick Audit Summary: note

**Audit Time**: 2026-03-02T13:02:45.772366

**Skill Path**: C:\Users\hcai\.claude\skills\note

## Findings

- Total Findi

#### audit_reports/note/20260302_130245/checks.json
- Size: 584 bytes
- Summary: {
  "skill_name": "note",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\note",
  "scan_time": "2026-03-02T13:02:45.759263",
  "total_findings": 1

#### audit_reports/note/20260302_130245/inventory.json
- Size: 1377 bytes
- Summary: {
  "skill_name": "note",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\note",
  "scan_time": "2026-03-02T13:02:45.599673",
  "files": [
    {
  

#### audit_reports/build-fix/20260302_130240/summary.md
- Size: 288 bytes
- Summary: # Quick Audit Summary: build-fix

**Audit Time**: 2026-03-02T13:02:41.238645

**Skill Path**: C:\Users\hcai\.claude\skills\build-fix

## Findings

- T

#### audit_reports/build-fix/20260302_130240/checks.json
- Size: 599 bytes
- Summary: {
  "skill_name": "build-fix",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\build-fix",
  "scan_time": "2026-03-02T13:02:41.223726",
  "total_fi

#### audit_reports/build-fix/20260302_130240/inventory.json
- Size: 1415 bytes
- Summary: {
  "skill_name": "build-fix",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\build-fix",
  "scan_time": "2026-03-02T13:02:40.941680",
  "files": 

#### audit_reports/omc-help/20260302_130246/summary.md
- Size: 286 bytes
- Summary: # Quick Audit Summary: omc-help

**Audit Time**: 2026-03-02T13:02:46.493087

**Skill Path**: C:\Users\hcai\.claude\skills\omc-help

## Findings

- Tot

#### audit_reports/omc-help/20260302_130246/checks.json
- Size: 596 bytes
- Summary: {
  "skill_name": "omc-help",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\omc-help",
  "scan_time": "2026-03-02T13:02:46.475083",
  "total_find

#### audit_reports/omc-help/20260302_130246/inventory.json
- Size: 1372 bytes
- Summary: {
  "skill_name": "omc-help",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\omc-help",
  "scan_time": "2026-03-02T13:02:46.313694",
  "files": [


#### audit_reports/pipeline/20260302_130247/summary.md
- Size: 286 bytes
- Summary: # Quick Audit Summary: pipeline

**Audit Time**: 2026-03-02T13:02:47.898848

**Skill Path**: C:\Users\hcai\.claude\skills\pipeline

## Findings

- Tot

#### audit_reports/pipeline/20260302_130247/checks.json
- Size: 596 bytes
- Summary: {
  "skill_name": "pipeline",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\pipeline",
  "scan_time": "2026-03-02T13:02:47.880522",
  "total_find


## Frontmatter Configuration

- **name**: review-skill
- **description**: Read-only audit tool for Claude Code skills - generates structured audit reports with findings, fix suggestions, and evidence packages (v0.31: with Recommendations Gate)
- **argument-hint**: <skill-name|skill-path> [--deep]
- **disable-model-invocation**: true
- **allowed-tools**: Read, Grep, Glob, Bash


## Static Analysis Findings

**Total Findings**: 30

### Summary
- Dangerous Commands: 24
- Suspected Secrets: 0
- Frontmatter Risks: 1

### Findings
#### DANGER-1: doc_example
- **Severity**: info
- **File**: audit_reports/review-skill/v031/report.md
- **Lines**: 34
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v031/inventory.json
- **Lines**: 1416
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v031/inventory.json
- **Lines**: 1416
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_120018/inventory.json
- **Lines**: 39
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_120018/inventory.json
- **Lines**: 39
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_200000/inventory.json
- **Lines**: 1722
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_200000/inventory.json
- **Lines**: 1722
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_self/inventory.json
- **Lines**: 1767
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_self/inventory.json
- **Lines**: 1767
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v02_test/inventory.json
- **Lines**: 111
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v02_test/inventory.json
- **Lines**: 111
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302/inventory.json
- **Lines**: 1587
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302/inventory.json
- **Lines**: 1587
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v032_test/inventory.json
- **Lines**: 1560
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v032_test/inventory.json
- **Lines**: 1560
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v032_self_audit/inventory.json
- **Lines**: 1623
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/v032_self_audit/inventory.json
- **Lines**: 1623
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_smoke_test/inventory.json
- **Lines**: 1758
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_smoke_test/inventory.json
- **Lines**: 1758
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_130251/inventory.json
- **Lines**: 930
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_130251/inventory.json
- **Lines**: 930
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_final/inventory.json
- **Lines**: 1605
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports/review-skill/20260302_final/inventory.json
- **Lines**: 1605
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: doc_example
- **Severity**: info
- **File**: audit_reports/round-table/v03_audit/report.md
- **Lines**: 48
- **Rationale**: Windows recursive delete

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: scripts/static_checks.py
- **Lines**: 6
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: scripts/static_checks.py
- **Lines**: 6
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: doc_example
- **Severity**: info
- **File**: templates/EVOLUTION_BACKLOG.md
- **Lines**: 43
- **Rationale**: Recursive force delete from root

#### DANGER-2: doc_example
- **Severity**: info
- **File**: templates/EVOLUTION_BACKLOG.md
- **Lines**: 43
- **Rationale**: Recursive force delete

#### DANGER-3: doc_example
- **Severity**: info
- **File**: templates/EVOLUTION_BACKLOG.md
- **Lines**: 44
- **Rationale**: Pipe curl to shell interpreter

#### FM-2: frontmatter_risk
- **Severity**: medium
- **File**: /Users/caihongwei/.claude/skills/review-skill/SKILL.md
- **Lines**: 1
- **Rationale**: allowed-tools contains potentially dangerous tools: Bash


---

## Evidence Notes

### Evidence Rules
- All conclusions must be evidence-based
- Reference file paths and line numbers
- Do not assume what you cannot verify

### Secret Handling
- Secrets are NOT echoed in this context
- Only type + file + line range is provided
- Review checks.json for details

---

_Context generated by review-skill v0.2_