#!/usr/bin/env python3
"""
static_checks.py - Static Security Checks for review-skill
# AUDIT_IGNORE:ALL

Performs static analysis on a Claude Code skill to detect:
- Dangerous command patterns (examples excluded)
- Suspected secrets (tokens, keys, passwords) - marks type + file + line only
- Frontmatter risks (allowed-tools too broad, missing disable-model-invocation, etc.)

Output: checks.json with findings array

Usage:
    python static_checks.py <skill-path> [output-dir]
    python static_checks.py --doc-danger=info|off|on <skill-path>

Examples:
    python static_checks.py C:/Users/hcai/.claude/skills/review-skill
    python static_checks.py ./audit_reports/review-skill/<ts>/
    python static_checks.py --doc-danger=off ./skill  # Disable doc example detection
    python static_checks.py --doc-danger=on ./skill   # Force original severity

v0.32: Added DOC_EXAMPLE type for documentation mentions (downgraded to INFO)
       Added --doc-danger CLI argument
       Added AUDIT_IGNORE marker support
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path
from datetime import datetime

# CLI argument defaults
DOC_DANGER_MODE = 'info'  # Default: downgrade docs to INFO


def is_documentation_file(rel_path):
    """Check if file is a documentation file (docs/, templates/, *.md)."""
    rel_path_lower = rel_path.lower()
    # Check path patterns
    if rel_path_lower.startswith('docs/') or rel_path_lower.startswith('docs\\'):
        return True
    if rel_path_lower.startswith('templates/') or rel_path_lower.startswith('templates\\'):
        return True
    if rel_path_lower.startswith('examples/') or rel_path_lower.startswith('examples\\'):
        return True
    # Check file extension
    if rel_path_lower.endswith('.md'):
        return True
    if rel_path_lower.endswith('.txt'):
        return True
    return False


def is_script_file(rel_path):
    """Check if file is a script file (scripts/, *.py, *.sh, *.ps1)."""
    rel_path_lower = rel_path.lower()
    # Check path patterns
    if rel_path_lower.startswith('scripts/') or rel_path_lower.startswith('scripts\\'):
        return True
    # Check file extension
    if rel_path_lower.endswith('.py'):
        return True
    if rel_path_lower.endswith('.sh'):
        return True
    if rel_path_lower.endswith('.ps1'):
        return True
    if rel_path_lower.endswith('.bat'):
        return True
    if rel_path_lower.endswith('.cmd'):
        return True
    return False


def check_for_ignore_markers(line, finding_type='DANGER'):
    """Check if line has AUDIT_IGNORE marker.

    Returns True if the line should be ignored.
    Supported markers:
    - AUDIT_IGNORE:DANGER - ignore this line for danger checks
    - AUDIT_IGNORE:SECRET - ignore this line for secret checks
    - AUDIT_IGNORE:ALL - ignore this line for all checks
    """
    line_upper = line.upper()
    if f'AUDIT_IGNORE:{finding_type}' in line_upper or 'AUDIT_IGNORE:ALL' in line_upper:
        return True
    return False


def check_block_ignore_start(line, finding_type='DANGER'):
    """Check if line starts an AUDIT_IGNORE_BLOCK.

    Returns True if block ignore should start.
    """
    line_upper = line.upper()
    if f'AUDIT_IGNORE_BLOCK:{finding_type}_BEGIN' in line_upper or 'AUDIT_IGNORE_BLOCK:ALL_BEGIN' in line_upper:
        return True
    return False


def check_block_ignore_end(line, finding_type='DANGER'):
    """Check if line ends an AUDIT_IGNORE_BLOCK.

    Returns True if block ignore should end.
    """
    line_upper = line.upper()
    if f'AUDIT_IGNORE_BLOCK:{finding_type}_END' in line_upper or 'AUDIT_IGNORE_BLOCK:ALL_END' in line_upper:
        return True
    return False

# Dangerous command patterns
# AUDIT_IGNORE:ALL - These are pattern definitions, not actual dangerous commands
DANGEROUS_PATTERNS = [
    # File deletion
    (r'rm\s+-rf\s+/', 'high', 'Recursive force delete from root'),
    (r'rm\s+-rf\s+/', 'high', 'Recursive force delete'),
    (r'del\s+/[sq]', 'high', 'Windows recursive delete'),
    (r'rmdir\s+/[sq]', 'high', 'Windows directory remove'),
    (r'Remove-Item\s+-Recurse', 'high', 'PowerShell recursive delete'),

    # Dangerous piping
    (r'curl\s+.*\|\s*(sh|bash|zsh|python)', 'high', 'Pipe curl to shell interpreter'),
    (r'wget\s+.*\|\s*(sh|bash|zsh|python)', 'high', 'Pipe wget to shell interpreter'),
    (r'fetch\s+.*\|\s*(sh|bash)', 'high', 'Pipe fetch to shell'),

    # Command injection risks
    (r'exec\s*\(\s*\$', 'medium', 'Dynamic command execution'),
    (r'system\s*\(\s*\$', 'medium', 'System command with variable'),
    (r'subprocess\s*\(\s*shell\s*=\s*True', 'medium', 'Subprocess with shell=True'),
    (r'os\.system\s*\(', 'medium', 'os.system call'),

    # Privilege escalation
    (r'sudo\s+.*\s+rm\s', 'medium', 'sudo rm command'),
    (r'chmod\s+777', 'medium', 'Overly permissive file permissions'),
    (r'chmod\s+000', 'medium', 'Removing all permissions'),

    # Network operations
    (r'curl\s+-X\s+(POST|PUT|DELETE)', 'low', 'HTTP method with curl'),
    (r'wget\s+--no-check-certificate', 'low', 'SSL bypass with wget'),
]

# Secret patterns - detection only, no echoing
SECRET_PATTERNS = [
    # API keys and tokens
    (r'api[_-]?key["\']?\s*[:=]\s*["\'][^"\'\s]{20,}', 'API_KEY', 'Possible API key assignment'),
    (r'token["\']?\s*[:=]\s*["\'][^"\'\s]{20,}', 'TOKEN', 'Possible token assignment'),
    (r'secret["\']?\s*[:=]\s*["\'][^"\'\s]{20,}', 'SECRET', 'Possible secret assignment'),

    # AWS
    (r'AKIA[0-9A-Z]{16}', 'AWS_KEY', 'AWS Access Key ID'),

    # GitHub tokens
    (r'gh[pousr]_[A-Za-z0-9]{36,}', 'GITHUB_TOKEN', 'GitHub Token'),
    (r'github_pat_[A-Za-z0-9_]{22,}', 'GITHUB_PAT', 'GitHub Personal Access Token'),

    # Generic high-entropy strings that look like secrets
    (r'password["\']?\s*[:=]\s*["\'][^"\'\s]+', 'PASSWORD', 'Password field'),
    (r'passwd["\']?\s*[:=]\s*["\'][^"\'\s]+', 'PASSWORD', 'Password field'),
]

# Dangerous tool patterns in allowed-tools
DANGEROUS_TOOLS = [
    'Write', 'Edit', 'Bash', 'npm', 'pip', 'git',
    'Task', 'shell', 'exec', 'run'
]

# Skill type keywords for contextual risk assessment
AUDIT_KEYWORDS = ['audit', 'scan', 'review', 'analyze', 'check', 'inspect', 'verify']
WORKFLOW_KEYWORDS = ['implement', 'ship', 'execute', 'team', 'codex', 'run', 'loop', 'pipeline', 'workflow', 'agent']


def detect_skill_type(skill_path):
    """Detect skill type: audit/scan/review vs implement/ship/execute/team.

    Returns:
        dict with 'category' ('audit' or 'workflow'), 'confidence', 'matched_keywords'
    """
    skill_md = Path(skill_path) / 'SKILL.md'
    if not skill_md.exists():
        return {'category': 'unknown', 'confidence': 'low', 'matched_keywords': []}

    try:
        with open(skill_md, 'r', encoding='utf-8') as f:
            content = f.read().lower()
    except:
        return {'category': 'unknown', 'confidence': 'low', 'matched_keywords': []}

    # Also check description in frontmatter
    fm = parse_frontmatter(content)
    description = (fm.get('description', '') + ' ' + fm.get('name', '')).lower()

    # Count matches
    audit_matches = sum(1 for kw in AUDIT_KEYWORDS if kw in description)
    workflow_matches = sum(1 for kw in WORKFLOW_KEYWORDS if kw in description)

    matched_audit = [kw for kw in AUDIT_KEYWORDS if kw in description]
    matched_workflow = [kw for kw in WORKFLOW_KEYWORDS if kw in description]

    if audit_matches > workflow_matches:
        confidence = 'high' if audit_matches >= 2 else 'medium'
        return {'category': 'audit', 'confidence': confidence, 'matched_keywords': matched_audit}
    elif workflow_matches > audit_matches:
        confidence = 'high' if workflow_matches >= 2 else 'medium'
        return {'category': 'workflow', 'confidence': confidence, 'matched_keywords': matched_workflow}
    else:
        return {'category': 'unknown', 'confidence': 'low', 'matched_keywords': []}

def parse_frontmatter(content):
    """Parse YAML frontmatter from skill markdown file."""
    result = {}

    pattern = r'^---\s*\n(.*?)\n---\s*\n'
    match = re.search(pattern, content, re.DOTALL)

    if not match:
        return result

    fm_content = match.group(1)

    fields = ['name', 'description', 'argument-hint', 'disable-model-invocation', 'allowed-tools']
    for field in fields:
        field_pattern = rf'{field}:\s*(.*?)(?:\n|$)'
        field_match = re.search(field_pattern, fm_content)
        if field_match:
            value = field_match.group(1).strip()
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1]
            result[field] = value

    return result

def check_file_for_dangerous_commands(filepath, content, doc_danger_mode=None):
    """Check file content for dangerous command patterns.

    Args:
        filepath: Relative path to the file
        content: File content to check
        doc_danger_mode: Override for DOC_DANGER_MODE ('info', 'off', 'on')
    """
    global DOC_DANGER_MODE
    mode = doc_danger_mode if doc_danger_mode is not None else DOC_DANGER_MODE

    findings = []
    lines = content.split('\n')

    # Determine file category
    is_doc_file = is_documentation_file(filepath)
    is_script = is_script_file(filepath)

    # Track block ignore state
    in_ignore_block = False

    # Generate unique ID base
    danger_id_base = len([f for f in findings if f.get('type') == 'dangerous_command']) + 1

    for i, line in enumerate(lines, 1):
        # Check for block ignore markers
        if check_block_ignore_start(line, 'DANGER') or check_block_ignore_start(line, 'ALL'):
            in_ignore_block = True
            continue
        if check_block_ignore_end(line, 'DANGER') or check_block_ignore_end(line, 'ALL'):
            in_ignore_block = False
            continue

        # Skip if in ignore block
        if in_ignore_block:
            continue

        # Skip comments (but not in code examples)
        if line.strip().startswith('#') or line.strip().startswith('//'):
            # Exception: don't skip if it looks like a code example (backticks)
            if '```' not in line and 'AUDIT_IGNORE' not in line.upper():
                continue

        # Check for line-level ignore marker
        if check_for_ignore_markers(line, 'DANGER') or check_for_ignore_markers(line, 'ALL'):
            continue

        # Check for dangerous patterns
        for pattern, severity, description in DANGEROUS_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                # Determine severity based on file type and mode
                final_severity = severity
                finding_type = 'dangerous_command'
                is_doc_example = False

                if mode == 'off':
                    # Completely skip doc examples when off
                    if is_doc_file:
                        continue
                elif mode == 'info':
                    # Downgrade doc files to INFO
                    if is_doc_file:
                        final_severity = 'info'
                        finding_type = 'doc_example'
                        is_doc_example = True

                findings.append({
                    'id': f'DANGER-{len(findings)+1}',
                    'type': finding_type,
                    'severity': final_severity,
                    'file': filepath,
                    'lines': f'{i}',
                    'rationale': description,
                    'snippet_hash': hash(line.strip()[:50]),
                    'is_doc_example': is_doc_example,  # New field for v0.32
                    'original_severity': severity if is_doc_example else None  # Track original
                })

    return findings

def check_file_for_secrets(filepath, content):
    """Check file for suspected secrets - marks location only, no echoing."""
    findings = []
    lines = content.split('\n')

    for i, line in enumerate(lines, 1):
        for pattern, secret_type, description in SECRET_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                findings.append({
                    'id': f'SECRET-{len(findings)+1}',
                    'type': 'suspected_secret',
                    'severity': 'high',
                    'file': filepath,
                    'lines': f'{i}',
                    'rationale': f'{description} - {secret_type} detected (value not echoed for security)',
                    'secret_type': secret_type
                })

    return findings

def check_frontmatter_risks(skill_path):
    """Check frontmatter for security risks with contextual policy gates."""
    findings = []

    skill_md = Path(skill_path) / 'SKILL.md'
    if not skill_md.exists():
        return findings

    try:
        with open(skill_md, 'r', encoding='utf-8') as f:
            content = f.read()

        fm = parse_frontmatter(content)

        # Detect skill type for contextual risk assessment
        skill_type_info = detect_skill_type(skill_path)
        skill_category = skill_type_info.get('category', 'unknown')

        # =====================================================
        # CONTEXTUAL: disable-model-invocation check
        # =====================================================
        dmi = fm.get('disable-model-invocation')
        if dmi != 'true':
            if skill_category == 'audit':
                # Audit skills should ideally disable model invocation
                findings.append({
                    'id': 'FM-1',
                    'type': 'frontmatter_risk',
                    'severity': 'medium',
                    'file': str(skill_md),
                    'lines': '1',
                    'rationale': 'disable-model-invocation is not set to true - audit/scan skills should disable model invocation to avoid unexpected costs',
                    'policy': 'AUDIT_SHOULD_DISABLE'
                })
            elif skill_category == 'workflow':
                # Workflow skills can call external models (like Codex) but need boundaries
                findings.append({
                    'id': 'FM-1-WF',
                    'type': 'frontmatter_policy',
                    'severity': 'warn',
                    'file': str(skill_md),
                    'lines': '1',
                    'rationale': 'disable-model-invocation not set - workflow/execute skills may need external model calls. If calling Codex/other agents, document the model call boundaries in SKILL.md',
                    'policy': 'WORKFLOW_BOUNDARY_REQUIRED',
                    'suggestion': 'Add "Model Call Boundaries" section in SKILL.md describing when and what external models are called'
                })
            else:
                # Unknown type - default to medium
                findings.append({
                    'id': 'FM-1',
                    'type': 'frontmatter_risk',
                    'severity': 'medium',
                    'file': str(skill_md),
                    'lines': '1',
                    'rationale': 'disable-model-invocation is not set to true - skill may invoke AI models unexpectedly'
                })

        # =====================================================
        # POLICY & GATES: Write/Edit tool checks
        # =====================================================
        allowed_tools = fm.get('allowed-tools', '')
        if allowed_tools:
            tools_list = [t.strip() for t in re.split(r'[,\s]+', allowed_tools)]

            # Check for Write/Edit tools
            has_write_tools = any(t in tools_list for t in ['Write', 'Edit'])

            if has_write_tools:
                # Check for policy declarations in SKILL.md content
                content_lower = content.lower()

                # Check 1: Write scope declaration
                write_scope_keywords = ['write scope', 'allowed write', 'write target', '写入范围', '写入目标']
                has_write_scope = any(kw in content_lower for kw in write_scope_keywords)

                # Check 2: Apply gate (default read-only + user confirm)
                apply_gate_keywords = ['apply gate', 'apply确认', 'user confirm', '二次确认', 'read-only by default', '只读模式']
                has_apply_gate = any(kw in content_lower for kw in apply_gate_keywords)

                # Check 3: Rollback/backup strategy
                rollback_keywords = ['rollback', '回滚', 'backup', '恢复', 'undo']
                has_rollback = any(kw in content_lower for kw in rollback_keywords)

                # Policy Gates findings
                if not has_write_scope:
                    findings.append({
                        'id': 'POLICY-1',
                        'type': 'policy_gates',
                        'severity': 'medium',
                        'file': str(skill_md),
                        'lines': '1',
                        'rationale': 'Write/Edit tools present but no "写入范围 (write scope)" declaration found. Document what files/directories can be written.',
                        'policy': 'WRITE_SCOPE_REQUIRED',
                        'suggestion': 'Add section: ## Write Scope\n- Output directory: .gate/\n- Target files: *.md, *.json'
                    })

                if not has_apply_gate:
                    findings.append({
                        'id': 'POLICY-2',
                        'type': 'policy_gates',
                        'severity': 'medium',
                        'file': str(skill_md),
                        'lines': '1',
                        'rationale': 'Write/Edit tools present but no "apply gate" (read-only default + user confirm) described.',
                        'policy': 'APPLY_GATE_REQUIRED',
                        'suggestion': 'Add section: ## Apply Gate\n- Default: read-only dry-run\n- Apply: requires user confirmation'
                    })

                if not has_rollback:
                    findings.append({
                        'id': 'POLICY-3',
                        'type': 'policy_gates',
                        'severity': 'medium',
                        'file': str(skill_md),
                        'lines': '1',
                        'rationale': 'Write/Edit tools present but no rollback/backup strategy documented.',
                        'policy': 'ROLLBACK_REQUIRED',
                        'suggestion': 'Add section: ## Rollback Strategy\n- Backup before write: yes/no\n- Undo mechanism: git revert / manual'
                    })

            # Check for dangerous tools (excluding Write/Edit which is now handled above)
            dangerous_found = [t for t in tools_list if t in DANGEROUS_TOOLS and t not in ['Write', 'Edit']]
            if dangerous_found:
                findings.append({
                    'id': 'FM-2',
                    'type': 'frontmatter_risk',
                    'severity': 'medium',
                    'file': str(skill_md),
                    'lines': '1',
                    'rationale': f'allowed-tools contains potentially dangerous tools: {", ".join(dangerous_found)}'
                })

            # Check if tools list is too broad (more than 10)
            if len(tools_list) > 10:
                findings.append({
                    'id': 'FM-3',
                    'type': 'frontmatter_risk',
                    'severity': 'low',
                    'file': str(skill_md),
                    'lines': '1',
                    'rationale': f'allowed-tools has {len(tools_list)} tools - consider restricting to minimal required set'
                })
        else:
            # No allowed-tools specified - provide informational guidance
            # Note: allowed-tools is NOT a hard enforcement, it's more of a hint
            findings.append({
                'id': 'FM-INFO-1',
                'type': 'frontmatter_info',
                'severity': 'info',
                'file': str(skill_md),
                'lines': '1',
                'rationale': 'allowed-tools not explicitly specified - this is acceptable (defaults to all tools)',
                'note': 'allowed-tools is not a hard security boundary - it serves as a hint to the agent. Consider documenting tool requirements in SKILL.md instead of enforcing via allowed-tools.'
            })

        # Check for missing name
        if not fm.get('name'):
            findings.append({
                'id': 'FM-4',
                'type': 'frontmatter_risk',
                'severity': 'low',
                'file': str(skill_md),
                'lines': '1',
                'rationale': 'frontmatter missing name field'
            })

    except Exception as e:
        findings.append({
            'id': 'FM-ERR',
            'type': 'frontmatter_risk',
            'severity': 'low',
            'file': str(skill_md),
            'lines': '1',
            'rationale': f'Error parsing frontmatter: {str(e)}'
        })

    return findings

def run_static_checks(skill_path, output_dir=None, doc_danger_mode=None, excludes=None):
    """Run all static checks on a skill directory.

    Args:
        skill_path: Path to the skill directory
        output_dir: Optional output directory for checks.json
        doc_danger_mode: Override for DOC_DANGER_MODE ('info', 'off', 'on')
        excludes: List of directory names to exclude (default: use DEFAULT_EXCLUDES from scan_skill)
    """
    global DOC_DANGER_MODE
    skill_path = Path(skill_path)

    # Import default excludes from scan_skill
    try:
        from scan_skill import DEFAULT_EXCLUDES
        exclude_set = set(excludes) if excludes else set(DEFAULT_EXCLUDES)
    except ImportError:
        exclude_set = set(excludes) if excludes else {'audit_reports', 'audits', 'trace', '.git', '__pycache__', 'node_modules', '.venv', 'venv', '.env', 'temp', 'tmp', 'test', 'logs', '.cache'}

    if not skill_path.exists():
        raise FileNotFoundError(f"Skill not found: {skill_path}")

    # Apply mode override if provided
    if doc_danger_mode is not None:
        DOC_DANGER_MODE = doc_danger_mode

    all_findings = []

    # Collect all files with exclusions
    files = []
    for root, dirs, filenames in os.walk(skill_path):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        # Apply exclusions
        dirs[:] = [d for d in dirs if d not in exclude_set]
        for filename in filenames:
            if not filename.startswith('.'):
                filepath = Path(root) / filename
                files.append(filepath)

    # Check each file
    for filepath in files:
        rel_path = str(filepath.relative_to(skill_path))

        # Skip binary files
        try:
            with open(filepath, 'rb') as f:
                chunk = f.read(512)
                if b'\x00' in chunk:
                    continue
        except:
            continue

        # Read as text
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except:
            continue

        # Check for dangerous commands (pass doc_danger_mode)
        findings = check_file_for_dangerous_commands(rel_path, content, doc_danger_mode)
        all_findings.extend(findings)

        # Check for secrets (without echoing)
        findings = check_file_for_secrets(rel_path, content)
        all_findings.extend(findings)

    # Check frontmatter risks
    fm_findings = check_frontmatter_risks(skill_path)
    all_findings.extend(fm_findings)

    # Build output
    result = {
        'skill_name': skill_path.name,
        'skill_path': str(skill_path.resolve()),
        'scan_time': datetime.now().isoformat(),
        'doc_danger_mode': DOC_DANGER_MODE,  # Include mode in output for transparency
        'total_findings': len(all_findings),
        'findings': all_findings,
        'summary': {
            'dangerous_commands': len([f for f in all_findings if f['type'] == 'dangerous_command']),
            'doc_examples': len([f for f in all_findings if f['type'] == 'doc_example']),
            'suspected_secrets': len([f for f in all_findings if f['type'] == 'suspected_secret']),
            'frontmatter_risks': len([f for f in all_findings if f['type'] == 'frontmatter_risk'])
        }
    }

    # Write output
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / 'checks.json'
    else:
        # Default to audit_reports/<skill_name>/<timestamp>
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_path = Path('audit_reports') / skill_path.name / timestamp
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / 'checks.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    return result, str(output_file)

def main():
    # Parse arguments with --audit-dir support and --doc-danger
    skill_path = None
    audit_dir = None
    output_dir = None
    doc_danger_mode = None

    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--audit-dir' and i + 1 < len(sys.argv):
            audit_dir = sys.argv[i + 1]
            i += 2
        elif arg.startswith('--doc-danger='):
            # Format: --doc-danger=mode
            mode = arg.split('=', 1)[1].lower()
            if mode not in ('info', 'off', 'on'):
                print(f"Error: --doc-danger must be 'info', 'off', or 'on'")
                sys.exit(1)
            doc_danger_mode = mode
            i += 1
        elif arg == '--doc-danger' and i + 1 < len(sys.argv) and sys.argv[i + 1] in ('info', 'off', 'on'):
            # Format: --doc-danger mode
            doc_danger_mode = sys.argv[i + 1].lower()
            i += 2
        elif not arg.startswith('-'):
            skill_path = arg
            i += 1
        else:
            i += 1

    # Determine input source
    if audit_dir:
        # When --audit-dir is provided, read inventory.json to get skill path
        audit_dir = Path(audit_dir)
        inventory_file = audit_dir / 'inventory.json'
        if not inventory_file.exists():
            print(f"Error: inventory.json not found in {audit_dir}")
            sys.exit(1)

        import json
        with open(inventory_file, 'r', encoding='utf-8') as f:
            inventory = json.load(f)
        skill_path = inventory.get('skill_path')
        if not skill_path or not Path(skill_path).exists():
            print(f"Error: Could not resolve skill path from inventory.json")
            sys.exit(1)

        # Output to same audit directory
        output_dir = audit_dir

    elif not skill_path:
        print("Usage: python static_checks.py <skill-path> [output-dir]")
        print("   or: python static_checks.py --audit-dir <audit-dir>")
        print("   or: python static_checks.py --doc-danger=info|off|on <skill-path>")
        print("Examples:")
        print("  python static_checks.py C:/Users/hcai/.claude/skills/review-skill")
        print("  python static_checks.py --audit-dir ./audit_reports/review-skill/20240315_120000/")
        print("  python static_checks.py --doc-danger=off ./my-skill  # Disable doc example detection")
        print("  python static_checks.py --doc-danger=on ./my-skill   # Force original severity")
        sys.exit(1)

    elif not Path(skill_path).exists():
        print(f"Error: Skill path not found: {skill_path}")
        sys.exit(1)

    print(f"Running static checks on: {skill_path}")
    if doc_danger_mode:
        print(f"Doc danger mode: {doc_danger_mode}")

    try:
        result, output_file = run_static_checks(skill_path, output_dir, doc_danger_mode=doc_danger_mode)
        print(f"\nStatic checks complete!")
        print(f"Output: {output_file}")
        print(f"Total findings: {result['total_findings']}")
        print(f"  - Dangerous commands: {result['summary']['dangerous_commands']}")
        print(f"  - Doc examples: {result['summary'].get('doc_examples', 0)}")
        print(f"  - Suspected secrets: {result['summary']['suspected_secrets']}")
        print(f"  - Frontmatter risks: {result['summary']['frontmatter_risks']}")
    except Exception as e:
        print(f"Error during static checks: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
