---
name: review-skill
description: Read-only audit tool for Claude Code skills - generates structured audit reports with findings, fix suggestions, and evidence packages (v0.31: with Recommendations Gate)
argument-hint: "<skill-name|skill-path> [--deep]"
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash
# Bash Usage: Only used to run Python scripts in scripts/ directory. Commands are whitelisted:
#   python scripts/scan_skill.py, python scripts/static_checks.py, python scripts/cleanup_audits.py
# No user input is executed. This is a read-only audit tool.
---

# review-skill

Read-only audit tool for Claude Code skills. Generates structured audit reports with findings, fix suggestions, and evidence packages.

**v0.31 Features**: Schema Gate - report.md MUST contain 改进建议 (>=5 items), 演进路线, Backlog (>=5 items with acceptance+rollback).

## Usage

```
/review-skill <skill-path|skill-name> [--deep]
/review-skill --all --quick
/review-skill (no args - list skills)
```

### Arguments

- `skill-path` - Absolute or relative path to a skill directory
- `skill-name` - Name of skill to audit (searched in project .claude/skills then ~/.claude/skills)
- `--deep` - Optional: Enable deeper analysis including code complexity and dependency scanning
- `--all --quick` - Batch audit all available skills (quick mode, no LLM)
- `--source=project|personal` - Specify skill source to resolve conflicts

### v0.3: Skill Picker & Batch Audit

When called without arguments, lists all available skills:

```
/review-skill
```

Output:
- Table with skill names, sources, SKILL.md presence, mtime
- Conflict warnings for duplicate skill names
- Suggested next commands

Batch quick audit:

```
/review-skill --all --quick
```

Generates:
- `audit_reports/<skill>/<timestamp>/inventory.json`
- `audit_reports/<skill>/<timestamp>/checks.json`
- `audit_reports/<skill>/<timestamp>/summary.md`
- `audit_reports/all_skills_summary.md` (ranked by risk score)

## Workflow (v0.2)

### Phase 1: Preflight (Evidence Generation)

Run these commands in sequence to generate evidence:

```bash
# Step 1: Scan skill and generate inventory.json
cd C:\Users\hcai\.claude\skills\review-skill
python scripts/scan_skill.py <skill-path|skill-name> --out-dir ./audit_reports/<skill-name>/<timestamp>

# Step 2: Run static checks and generate checks.json
python scripts/static_checks.py --audit-dir ./audit_reports/<skill-name>/<timestamp>

# Step 3: Generate context.md (LLM-friendly evidence summary)
python scripts/make_context_bundle.py --audit-dir ./audit_reports/<skill-name>/<timestamp>
```

**Note**: Scripts are location-independent. They use `Path(__file__).resolve()` to find skill root.

### Phase 2: Evidence Review

All reviewers read from generated evidence:
- `inventory.json` - File structure and summaries
- `checks.json` - Static analysis findings (no secret echoes)
- `context.md` - Compressed evidence for LLM

### Phase 3: Parallel 5-Dimension Review

Based on evidence, evaluate 5 dimensions:
1. **Documentation** - argument-hint, examples, completeness
2. **Security** - dangerous commands, secrets, frontmatter risks
3. **Code Quality** - complexity, modularity, tests
4. **Compliance** - skill spec compliance
5. **Risks** - identified risks with mitigation

### Phase 4: Evolution Roundtable

After parallel reviews, conduct roundtable discussion:
- Each reviewer presents findings
- Identify consensus points
- Resolve conflicting views
- Evolution Strategist proposes Roadmap and Backlog

### Phase 5: Report Generation

Generate `report.md` with:
- Summary + Scorecard
- Findings (high/medium/low)
- FixPlan
- Risks
- **改进建议 (Opportunities)** - At least 5 improvement opportunities (v0.31)
- **演进路线 (Evolution Roadmap)** - MVP -> v1 -> v2 progression (v0.31)
- **Backlog** - At least 5 actionable items with acceptance criteria and rollback plans (v0.31)
- **Roundtable Notes** (v0.2)
- NextQuestions

### Phase 5.5: Schema Gate (v0.31)

After generating report.md, run schema verification to ensure compliance:

```bash
python scripts/verify_report_schema.py <report.md>
```

**Schema Requirements (v0.31)**:
- `## 改进建议 (Opportunities)` - At least 5 items
- `## 演进路线 (Evolution Roadmap)` - At least 1 phase
- `## Backlog` - At least 5 items with Acceptance and Rollback sections

**If Schema Fails**:
- Report is incomplete - must regenerate with missing sections
- Run synthesis again focusing on missing sections
- Even if findings=0, must provide 5+ opportunities and 5+ backlog items

## Output Structure

Audit reports are saved to:
```
audit_reports/<skill_name>/<timestamp>/
  ├── inventory.json    # File listing with metadata
  ├── checks.json      # Static analysis findings
  ├── context.md       # LLM-friendly evidence summary (v0.2)
  └── report.md        # Final audit report
```

## Report Format

### Summary
- Skill name, audit date, overall score (1-10)

### Scorecard
- Documentation: 1-10
- Security: 1-10
- Code Quality: 1-10
- Compliance: 1-10
- Risks: 1-10

### Findings
- List of issues with severity (high/medium/low), description, file location

### FixPlan
- Prioritized action items for remediation

### Risks
- Identified risks with mitigation suggestions

### Roundtable Notes (v0.2)
- Each reviewer's perspective
- Consensus and conflict points

### Evolution Roadmap (v0.2)
- MVP -> v1 -> v2 progression
- Priority items per phase

### Backlog (v0.2)
- Actionable items with acceptance criteria and rollback plans

### NextQuestions
- Follow-up questions for deeper investigation

## Evidence Injection

All reviews must be evidence-driven. Use the generated evidence files:

1. **inventory.json** - Contains file listing, sizes, frontmatter
2. **checks.json** - Contains security findings (type + file + line only, no secrets)
3. **context.md** - Compressed summary for LLM consumption

Do NOT echo suspected secrets. Only reference by type and location.

## Constraints

- **Read-only**: Does not modify target skill (unless --apply flag in v1)
- **No Secret Echo**: Detected secrets are marked by type + file + line range only
- **Evidence-based**: Every finding includes verifiable evidence
- **Whitelisted Commands**: Only run scripts from this skill's `scripts/` directory

## Templates

- `templates/ROUND_TABLE.md` - Roundtable role definitions and process
- `templates/EVOLUTION_BACKLOG.md` - Backlog item structure
- `templates/REPORT_TEMPLATE.md` - Report format

## Reference

- `docs/EVOLUTION_PLAYBOOK.md` - Anti-patterns and best practices
- `docs/RUBRIC.md` - Scoring criteria

## Examples

```bash
/review-skill team
/review-skill /path/to/skill
/review-skill team --deep
/review-skill (list all skills)
/review-skill --all --quick (batch audit)
```

## Scripts

### list_skills.py

List available skills from project and personal locations.

```bash
cd C:\Users\hcai\.claude\skills\review-skill
python scripts/list_skills.py
python scripts/list_skills.py --json-output ./skills_index.json
```

### batch_quick_audit.py

Run quick batch audits on all skills.

```bash
python scripts/batch_quick_audit.py
python scripts/batch_quick_audit.py --source personal
python scripts/batch_quick_audit.py --output-dir ./audits
```

### verify_report_schema.py (v0.31)

Verify report.md contains required sections per v0.31 schema gate.

```bash
python scripts/verify_report_schema.py <report.md>
python scripts/verify_report_schema.py <report.md> --verbose
python scripts/verify_report_schema.py <report.md> --top-opportunities
python scripts/verify_report_schema.py <report.md> --top-backlog
```

Exit codes:
- 0 - PASS: All required sections present with minimum items
- 1 - FAIL: Missing sections or insufficient items

Extract top items:
- `--top-opportunities`: Print top 5 opportunity titles
- `--top-backlog`: Print top 5 backlog item titles
