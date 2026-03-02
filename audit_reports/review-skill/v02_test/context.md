# Evidence Context: review-skill
_Generated: 2026-03-02T12:37:03.856513_

---

This context is generated from static analysis and should be used
for all review and roundtable discussions.

**Important**: This context does NOT contain actual secret values.
Any suspected secrets are marked by type and location only.

---

## File Structure

**Total Files**: 15
**Total Size**: 77435 bytes

### File Types
- `.json`: 5 files
- `.md`: 6 files
- `.py`: 4 files

### Key Files
#### SKILL.md
- Size: 5005 bytes
- Summary: ---
name: review-skill
description: Read-only audit tool for Claude Code skills - generates structured audit reports with findings, fix suggestions, a

#### audit_reports\non_team_test\preflight_env.json
- Size: 5378 bytes
- Summary: {
  "capture_time": "2026-03-02T12:33:33.531224",
  "platform": {
    "system": "Windows",
    "release": "10",
    "version": "10.0.26100",
    "mach

#### audit_reports\review-skill\20260302_120018\inventory.json
- Size: 5079 bytes
- Summary: {
  "skill_name": "review-skill",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\review-skill",
  "scan_time": "2026-03-02T12:00:18.574803",
  "fi

#### audit_reports\review-skill\20260302_120025\checks.json
- Size: 1701 bytes
- Summary: {
  "skill_name": "review-skill",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\review-skill",
  "scan_time": "2026-03-02T12:00:25.696964",
  "to

#### audit_reports\round-table\20260302_120252\inventory.json
- Size: 8628 bytes
- Summary: {
  "skill_name": "round-table",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\round-table",
  "scan_time": "2026-03-02T12:02:52.775669",
  "file

#### audit_reports\round-table\20260302_120308\checks.json
- Size: 605 bytes
- Summary: {
  "skill_name": "round-table",
  "skill_path": "C:\\Users\\hcai\\.claude\\skills\\round-table",
  "scan_time": "2026-03-02T12:03:08.337204",
  "tota

#### docs\EVOLUTION_PLAYBOOK.md
- Size: 4027 bytes
- Summary: # Evolution Playbook - 进化实践手册

## 概述

Evolution Playbook 提供常见反模式、对标点和优先级策略，帮助 Evolution Strategist 生成高质量的改进建议。

## 常见反模式 (Anti-Patterns)

### Security

#### docs\RUBRIC.md
- Size: 3003 bytes
- Summary: # review-skill Smoke Test Rubric

## Overview

This document provides smoke test instructions for validating the review-skill installation.

## Smoke 

#### scripts\debug_env.py
- Size: 4129 bytes
- Summary: #!/usr/bin/env python3
"""
debug_env.py - Environment Debugger for review-skill

Captures environment details for diagnosing team vs non-team executio

#### scripts\make_context_bundle.py
- Size: 8605 bytes
- Summary: #!/usr/bin/env python3
"""
make_context_bundle.py - Context Bundle Generator for review-skill

Reads inventory.json and checks.json, generates context

#### scripts\scan_skill.py
- Size: 9115 bytes
- Summary: #!/usr/bin/env python3
"""
scan_skill.py - Skill Scanner for review-skill

Scans a Claude Code skill directory and generates inventory.json with:
- Fi

#### scripts\static_checks.py
- Size: 13159 bytes
- Summary: #!/usr/bin/env python3
"""
static_checks.py - Static Security Checks for review-skill

Performs static analysis on a Claude Code skill to detect:
- Da

#### templates\EVOLUTION_BACKLOG.md
- Size: 2367 bytes
- Summary: # Evolution Backlog Template - 进化待办清单模板

## 概述

Evolution Backlog 是 review-skill v0.2 输出的可执行改进项清单，每项包含验收标准和回滚方案。

## 标准字段

每个 backlog 项必须包含以下字段：

| 字段

#### templates\REPORT_TEMPLATE.md
- Size: 4013 bytes
- Summary: # Skill Audit Report Template

## Summary

| Field | Value |
|-------|-------|
| **Skill Name** | {skill_name} |
| **Audit Date** | {audit_date} |
| *

#### templates\ROUND_TABLE.md
- Size: 2621 bytes
- Summary: # Roundtable Template - 圆桌会议模板

## 概述

Roundtable 是 review-skill v0.2 引入的多角色并行评审机制，模拟专家圆桌讨论，从不同维度对 skill 进行全面评估。

## 角色定义

### 1. Security Reviewer
- 


## Frontmatter Configuration

- **name**: review-skill
- **description**: Read-only audit tool for Claude Code skills - generates structured audit reports with findings, fix suggestions, and evidence packages (v0.2: with Evolution Roundtable)
- **argument-hint**: <skill-path|skill-name> [--deep]
- **disable-model-invocation**: true
- **allowed-tools**: Read, Grep, Glob, Bash


## Static Analysis Findings

**Total Findings**: 10

### Summary
- Dangerous Commands: 9
- Suspected Secrets: 0
- Frontmatter Risks: 1

### Findings
#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports\review-skill\20260302_120018\inventory.json
- **Lines**: 39
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports\review-skill\20260302_120018\inventory.json
- **Lines**: 39
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: audit_reports\review-skill\v02_test\inventory.json
- **Lines**: 111
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: audit_reports\review-skill\v02_test\inventory.json
- **Lines**: 111
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: scripts\static_checks.py
- **Lines**: 6
- **Rationale**: Windows recursive delete

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: scripts\static_checks.py
- **Lines**: 6
- **Rationale**: Pipe curl to shell interpreter

#### DANGER-1: dangerous_command
- **Severity**: high
- **File**: templates\EVOLUTION_BACKLOG.md
- **Lines**: 43
- **Rationale**: Recursive force delete from root

#### DANGER-2: dangerous_command
- **Severity**: high
- **File**: templates\EVOLUTION_BACKLOG.md
- **Lines**: 43
- **Rationale**: Recursive force delete

#### DANGER-3: dangerous_command
- **Severity**: high
- **File**: templates\EVOLUTION_BACKLOG.md
- **Lines**: 44
- **Rationale**: Pipe curl to shell interpreter

#### FM-2: frontmatter_risk
- **Severity**: medium
- **File**: C:\Users\hcai\.claude\skills\review-skill\SKILL.md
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