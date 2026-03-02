# review-skill Smoke Test Rubric

## Overview

This document provides smoke test instructions for validating the review-skill installation.

## Smoke Test Procedure

### 1. Self-Audit Test

Run the review-skill against itself to verify functionality:

```bash
# Navigate to review-skill scripts directory
cd C:/Users/hcai/.claude/skills/review-skill/scripts

# Run scan_skill.py
python scan_skill.py review-skill

# Run static_checks.py
python static_checks.py C:/Users/hcai/.claude/skills/review-skill
```

### 2. Expected Outputs

After running the scripts, verify:

1. **inventory.json** exists in `audit_reports/review-skill/<timestamp>/`
2. **checks.json** exists in same directory
3. **checks.json** contains at least these detection categories:
   - Dangerous command detection (type: `dangerous_command`)
   - Suspected secret detection (type: `suspected_secret`)
   - Frontmatter risk detection (type: `frontmatter_risk`)

### 3. Verification Commands

```bash
# Check inventory.json structure
python -c "import json; d=json.load(open('audit_reports/review-skill/*/inventory.json')); print('Files:', d['summary']['total_files'])"

# Check checks.json findings
python -c "import json; d=json.load(open('audit_reports/review-skill/*/checks.json')); print('Total:', d['total_findings'])"
```

### 4. Pass/Fail Criteria

| Criterion | Pass | Fail |
|-----------|------|------|
| Scripts run without errors | Exit code 0 | Any exception |
| inventory.json generated | File exists | Missing file |
| checks.json generated | File exists | Missing file |
| Finds frontmatter risks | Has findings | Empty findings |
| No secret echoing | No values in output | Secret values exposed |

## Test Scenarios

### Scenario 1: Scan Existing Skill

```bash
python scan_skill.py team
```

Expected: Finds team skill and generates inventory.json

### Scenario 2: Scan by Path

```bash
python scan_skill.py C:/Users/hcai/.claude/skills/team
```

Expected: Direct path scan succeeds

### Scenario 3: Static Check Full Analysis

```bash
python static_checks.py C:/Users/hcai/.claude/skills/review-skill
```

Expected: Generates checks.json with findings

## Troubleshooting

### Python not found
- Ensure Python 3.6+ is installed
- Use `python3` on Linux/macOS

### Module not found
- Only uses built-in libraries (json, os, re, pathlib)
- No pip packages required

### Path issues on Windows
- Use forward slashes or raw strings
- Check USERPROFILE environment variable

## Manual Verification

To manually verify the audit output:

1. Open `audit_reports/review-skill/<timestamp>/inventory.json`
2. Verify `files` array contains SKILL.md
3. Verify `frontmatter` object has parsed fields

4. Open `audit_reports/review-skill/<timestamp>/checks.json`
5. Check `findings` array for objects with:
   - `id`, `type`, `severity`, `file`, `lines`, `rationale`

---

*For review-skill v1.0 - MVP Read-only Audit*
