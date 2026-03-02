#!/usr/bin/env python3
"""
verify_invocation_chain.py - Invocation Chain and Agent Frontmatter Verification

Scans skill for agent references and verifies YAML frontmatter:
1. Find all agent .md files in agents/ directories
2. Verify each agent's frontmatter using verify_agent_frontmatter.py
3. Write results to invocation_checks.json

Supports --agent-scope parameter:
- referenced: Only verify agents referenced in skill code (default)
- project: Verify project-level agents only
- user: Verify user-level agents only
- all: Verify all agents (global health check, WARN only unless --strict)

Usage:
    python verify_invocation_chain.py <skill-path> [output-dir]
    python verify_invocation_chain.py --audit-dir <audit-dir>
    python verify_invocation_chain.py <skill-path> --agent-scope referenced

Output:
    invocation_checks.json with frontmatter verification results
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path
from datetime import datetime
from importlib.util import spec_from_loader, module_from_spec
from importlib.machinery import SourceFileLoader

# Import verify_agent_frontmatter module
SCRIPT_DIR = Path(__file__).parent
VERIFY_AGENT_FM_PATH = SCRIPT_DIR / 'verify_agent_frontmatter.py'


def load_verify_agent_frontmatter():
    """Load verify_agent_frontmatter as a module."""
    spec = spec_from_loader("verify_agent_frontmatter", SourceFileLoader("verify_agent_frontmatter", str(VERIFY_AGENT_FM_PATH)))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def find_agent_directories(skill_path, scope='referenced'):
    """Find all directories that might contain agent .md files.

    Scope options:
    - referenced: Only find agents that are referenced in skill code (deprecated, use 'all')
    - project: Find project-level agents only (skill dir + parent .claude)
    - user: Find user-level agents only (~/.claude/agents)
    - all: Find all agents (project + user)

    Common patterns:
    - agents/ (within skill)
    - .claude/agents/ (within skill)
    - skills/*/agents/ (skill subdirectories)
    - ~/.claude/agents (user global)
    - project .claude/agents (if skill is in a project)
    """
    skill_path = Path(skill_path)
    agent_dirs = []

    # Get home directory for cross-platform support
    if os.name == 'nt':  # Windows
        home_dir = Path(os.environ.get('USERPROFILE', os.environ.get('HOME', '')))
    else:  # Unix-like
        home_dir = Path(os.environ.get('HOME', ''))

    # Determine which paths to scan based on scope
    # Note: 'referenced' scope still needs to scan user directory to find the referenced agents
    if scope in ['referenced', 'project', 'all']:
        # Check skill root for agents/ or .claude/agents/ subdirectories only
        for subdir in ['agents', '.claude/agents', 'subagents']:
            dir_path = skill_path / subdir
            if dir_path.exists() and dir_path.is_dir():
                agent_dirs.append(dir_path)

    if scope in ['project', 'all']:
        # Also check parent .claude directory (project-level agents)
        parent_claude = skill_path.parent / '.claude' / 'agents'
        if parent_claude.exists() and parent_claude.is_dir():
            agent_dirs.append(parent_claude)

    if scope in ['referenced', 'user', 'all']:
        # For 'referenced' scope, also check user directory to find referenced agents
        # Check ~/.claude/agents as fallback (user global agents)
        home_claude = home_dir / '.claude' / 'agents'
        if home_claude.exists() and home_claude.is_dir():
            agent_dirs.append(home_claude)

    return agent_dirs


def get_real_path(path):
    """Get real path handling cross-platform differences.

    Returns normalized path string for Windows/macOS/Linux.
    """
    path = Path(path)
    try:
        resolved = path.resolve()
        # Convert to string representation
        return str(resolved)
    except Exception:
        return str(path)


def find_agent_files(agent_dirs):
    """Find all .md files in agent directories."""
    agent_files = set()

    for agent_dir in agent_dirs:
        for root, dirs, files in os.walk(agent_dir):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for filename in files:
                if filename.endswith('.md') and not filename.startswith('.'):
                    agent_files.add(Path(root) / filename)

    return list(agent_files)


def extract_agent_names_from_skill(skill_path):
    """Extract agent names referenced in skill code.

    Looks for:
    - subagent_type: "xxx"
    - Task(subagent_type="xxx", ...)
    - /xxx (slash commands)
    """
    skill_path = Path(skill_path)
    agent_names = set()

    # Patterns to find agent references
    patterns = [
        r'subagent_type[:\s]*["\']?([a-zA-Z0-9_-]+)["\']?',  # subagent_type: xxx
        r'/([a-zA-Z0-9_-]+):',  # /xxx: pattern
        r'oh-my-claudecode:([a-zA-Z0-9_-]+)',  # oh-my-claudecode:xxx
        r'Task\([^)]*subagent_type[^)]*\)',  # Task(...) with subagent_type
    ]

    for root, dirs, files in os.walk(skill_path):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for filename in files:
            if not filename.startswith('.'):
                filepath = Path(root) / filename
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        for pattern in patterns:
                            matches = re.findall(pattern, content, re.IGNORECASE)
                            agent_names.update(matches)
                except:
                    pass

    return list(agent_names)


def verify_invocation_chain(skill_path, output_dir=None, agent_scope='referenced', strict_mode=False):
    """Verify invocation chain and agent frontmatter.

    Args:
        skill_path: Path to the skill directory
        output_dir: Optional output directory
        agent_scope: Scope for agent verification (referenced|project|user|all)
        strict_mode: If True, global health warnings cause FAIL instead of WARN

    Returns:
        dict: Verification results
    """
    skill_path = Path(skill_path)

    if not skill_path.exists():
        raise FileNotFoundError(f"Skill not found: {skill_path}")

    # Extract referenced agents first
    referenced_agents = extract_agent_names_from_skill(skill_path)

    # Find agent directories based on scope
    agent_dirs = find_agent_directories(skill_path, agent_scope)

    # Find agent files
    agent_files = find_agent_files(agent_dirs)

    # Load frontmatter verifier
    try:
        verify_agent_fm = load_verify_agent_frontmatter()
    except Exception as e:
        print(f"[WARN] Could not load verify_agent_frontmatter: {e}")
        verify_agent_fm = None

    # Verify each agent file
    findings = []

    # Categorize agents into referenced vs non-referenced
    referenced_files = []
    non_referenced_files = []

    for agent_file in agent_files:
        # Extract agent name from filename (without .md extension)
        agent_name_from_file = agent_file.stem.lower()

        # Check if this agent is referenced in skill code
        # Use flexible matching: exact match, or substring match
        is_referenced = False
        if referenced_agents:
            for ref in referenced_agents:
                ref_lower = ref.lower().strip()
                if (agent_name_from_file == ref_lower or
                    ref_lower in agent_name_from_file or
                    agent_name_from_file in ref_lower):
                    is_referenced = True
                    break

        # Categorize based on scope
        if agent_scope == 'referenced':
            # Only check referenced agents
            if is_referenced:
                referenced_files.append(agent_file)
            else:
                non_referenced_files.append(agent_file)
        elif agent_scope in ['project', 'user']:
            # For project/user scope, check all in those directories
            referenced_files.append(agent_file)
        else:  # scope == 'all'
            # For 'all' scope, categorize properly
            if is_referenced:
                referenced_files.append(agent_file)
            else:
                non_referenced_files.append(agent_file)

    # If no agent files found but references exist, warn
    if not referenced_files and referenced_agents and agent_scope == 'referenced':
        findings.append({
            'type': 'agent_directory_missing',
            'severity': 'medium',
            'file': str(skill_path),
            'reason': 'Skill references agents but no matching agent files found in scanned directories',
            'referenced_agents': referenced_agents,
            'agent_scope': agent_scope
        })

    # Verify referenced agents (these are critical)
    for agent_file in referenced_files:
        if verify_agent_fm:
            # Pass referenced agent names for consistency check
            result = verify_agent_fm.verify_agent_frontmatter(
                agent_file,
                referenced_names=referenced_agents
            )
        else:
            # Fallback: simple check
            with open(agent_file, 'r', encoding='utf-8') as f:
                content = f.read()[:200]
            has_frontmatter = content.startswith('---')
            result = {
                'status': 'PASS' if has_frontmatter else 'FAIL',
                'file': str(agent_file),
                'evidence': {'reason': 'Basic check only'} if not has_frontmatter else {}
            }

        # Determine finding type
        if result['status'] == 'PASS':
            finding_type = 'agent_frontmatter_valid'
            severity = 'info'
        elif result['status'] == 'WARN':
            finding_type = 'agent_frontmatter_warning'
            severity = 'low'
        else:
            finding_type = 'agent_frontmatter_invalid'
            severity = 'high'

        findings.append({
            'id': f'AGENT-FM-{len(findings)+1}',
            'type': finding_type,
            'severity': severity,
            'file': str(result['file']),
            'file_path_resolved': get_real_path(result['file']),
            'reason': result.get('evidence', {}).get('reason', 'Unknown'),
            'line_range': result.get('evidence', {}).get('line_range'),
            'status': result['status'],
            'is_referenced': True,
            'scope': agent_scope
        })

    # For 'all' scope, also check non-referenced agents (global health)
    global_findings = []
    if agent_scope == 'all' and non_referenced_files:
        for agent_file in non_referenced_files:
            if verify_agent_fm:
                result = verify_agent_fm.verify_agent_frontmatter(agent_file)
            else:
                with open(agent_file, 'r', encoding='utf-8') as f:
                    content = f.read()[:200]
                has_frontmatter = content.startswith('---')
                result = {
                    'status': 'PASS' if has_frontmatter else 'FAIL',
                    'file': str(agent_file),
                    'evidence': {'reason': 'Basic check only'} if not has_frontmatter else {}
                }

            # Global health findings are WARN by default, FAIL only if --strict
            if result['status'] in ['FAIL', 'WARN']:
                severity = 'high' if strict_mode else 'medium'
                finding_type = 'global_agent_health_warning'
            else:
                severity = 'info'
                finding_type = 'global_agent_health_ok'

            global_findings.append({
                'id': f'GLOBAL-FM-{len(global_findings)+1}',
                'type': finding_type,
                'severity': severity,
                'file': str(agent_file),
                'file_path_resolved': get_real_path(result['file']),
                'reason': result.get('evidence', {}).get('reason', 'Unknown'),
                'line_range': result.get('evidence', {}).get('line_range'),
                'status': result['status'],
                'is_referenced': False,
                'scope': 'global_health'
            })

    # Build output with new structure
    passed = sum(1 for f in findings if f['severity'] == 'info')
    failed = sum(1 for f in findings if f['severity'] == 'high')
    warned = sum(1 for f in findings if f['severity'] in ['low', 'medium'])

    # Global health stats
    global_passed = sum(1 for f in global_findings if f['severity'] == 'info')
    global_failed = sum(1 for f in global_findings if f['severity'] == 'high')
    global_warned = sum(1 for f in global_findings if f['severity'] in ['low', 'medium'])

    result = {
        'skill_name': skill_path.name,
        'skill_path': str(skill_path.resolve()),
        'skill_path_resolved': get_real_path(skill_path),
        'scan_time': datetime.now().isoformat(),
        'agent_scope': agent_scope,
        'strict_mode': strict_mode,
        'scanned_paths': [get_real_path(d) for d in agent_dirs],
        'total_agent_files_scanned': len(agent_files),
        'total_referenced_checked': len(referenced_files),
        'total_global_checked': len(global_findings),
        'total_findings': len(findings) + len(global_findings),
        'findings': findings,
        'global_health_findings': global_findings,
        'referenced_check_summary': {
            'valid_agents': passed,
            'invalid_agents': failed,
            'warnings': warned,
            'referenced_agents': referenced_agents,
            'matched_agent_files': len(referenced_files)
        },
        'global_health_summary': {
            'status': 'healthy' if global_failed == 0 else 'unhealthy',
            'valid_agents': global_passed,
            'invalid_agents': global_failed,
            'warnings': global_warned,
            'total_global_agents': len(non_referenced_files),
            'note': 'Global health checks do not affect Go/No-Go unless --strict is specified'
        }
    }

    # Determine overall status (only based on referenced agents)
    result['status'] = 'PASS' if failed == 0 else 'FAIL'

    # Write output
    if output_dir:
        output_path = Path(output_dir)
    else:
        output_path = skill_path / 'audit_reports' / skill_path.name / datetime.now().strftime('%Y%m%d_%H%M%S')

    output_path.mkdir(parents=True, exist_ok=True)
    output_file = output_path / 'invocation_checks.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    return result, str(output_file)


def main():
    skill_path = None
    output_dir = None
    agent_scope = 'referenced'
    strict_mode = False

    # Use argparse for cleaner argument parsing
    parser = argparse.ArgumentParser(
        description='Verify invocation chain and agent frontmatter',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python verify_invocation_chain.py round-table
  python verify_invocation_chain.py round-table --agent-scope all
  python verify_invocation_chain.py round-table --agent-scope all --strict
  python verify_invocation_chain.py --audit-dir ./audit_reports/round-table

Agent Scope Options:
  referenced  - Only verify agents referenced in skill code (default)
  project    - Verify project-level agents only
  user      - Verify user-level agents only
  all       - Verify all agents (global health check)
        '''
    )
    parser.add_argument('skill_path', nargs='?', help='Path to skill directory')
    parser.add_argument('--audit-dir', help='Audit directory containing inventory.json')
    parser.add_argument('--output-dir', '-o', help='Output directory for results')
    parser.add_argument(
        '--agent-scope',
        choices=['referenced', 'project', 'user', 'all'],
        default='referenced',
        help='Scope for agent verification (default: referenced)'
    )
    parser.add_argument(
        '--strict',
        action='store_true',
        help='Treat global health warnings as failures (for --agent-scope=all)'
    )

    args = parser.parse_args()

    # Handle positional args and flags
    if args.audit_dir:
        audit_dir = Path(args.audit_dir)
        inventory_file = audit_dir / 'inventory.json'
        if inventory_file.exists():
            with open(inventory_file, 'r', encoding='utf-8') as f:
                inventory = json.load(f)
            skill_path = inventory.get('skill_path')
        output_dir = args.audit_dir

    if args.skill_path:
        skill_path = args.skill_path

    if not skill_path:
        parser.print_help()
        sys.exit(1)

    agent_scope = args.agent_scope
    strict_mode = args.strict
    output_dir = args.output_dir or output_dir

    skill_path = Path(skill_path)
    if not skill_path.exists():
        print(f"Error: Skill path not found: {skill_path}")
        sys.exit(1)

    print(f"Verifying invocation chain for: {skill_path}")
    print(f"Agent scope: {agent_scope}" + (" (strict mode)" if strict_mode else ""))

    try:
        result, output_file = verify_invocation_chain(
            skill_path,
            output_dir,
            agent_scope=agent_scope,
            strict_mode=strict_mode
        )
        print(f"\nVerification complete!")
        print(f"Output: {output_file}")
        print(f"Status: {result['status']}")
        print(f"Agent scope: {result['agent_scope']}")
        print(f"Scanned paths: {len(result['scanned_paths'])}")

        # Print referenced check summary
        ref_sum = result['referenced_check_summary']
        print(f"\nReferenced Agents Check:")
        print(f"  - Total checked: {ref_sum['matched_agent_files']}")
        print(f"  - Valid: {ref_sum['valid_agents']}")
        print(f"  - Invalid: {ref_sum['invalid_agents']}")
        print(f"  - Warnings: {ref_sum['warnings']}")

        # Print global health summary if applicable
        if result.get('global_health_summary') and result['global_health_summary']['total_global_agents'] > 0:
            global_sum = result['global_health_summary']
            print(f"\nGlobal Agent Health (informational):")
            print(f"  - Total global agents: {global_sum['total_global_agents']}")
            print(f"  - Status: {global_sum['status']}")
            print(f"  - Note: {global_sum['note']}")

    except Exception as e:
        print(f"Error during verification: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
