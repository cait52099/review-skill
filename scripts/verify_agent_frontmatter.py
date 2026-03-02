#!/usr/bin/env python3
"""
verify_agent_frontmatter.py - Agent Markdown Frontmatter Verification Tool

Verifies that agent Markdown files have valid YAML frontmatter:
- Check for opening/closing '---' delimiters within first 80 lines
- Verify required fields: name:, description:
- Optional: Parse YAML to catch syntax errors

Usage:
    python verify_agent_frontmatter.py <agent_md_path>
    python verify_agent_frontmatter.py --agent-dir <agents_dir>

Output:
    Returns JSON with status: PASS|FAIL|WARN and evidence
"""

import sys
import re
import json
from pathlib import Path

# Required frontmatter fields
REQUIRED_FIELDS = ['name', 'description']

# Try to import yaml, but don't fail if not available
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


def find_frontmatter(content):
    """Find YAML frontmatter in markdown file.

    Returns:
        tuple: (frontmatter_content, start_line, end_line) or (None, None, None)
    """
    lines = content.split('\n')

    # Look for opening '---' within first 80 lines
    start_line = None
    for i, line in enumerate(lines[:80]):
        if line.strip() == '---':
            start_line = i
            break

    if start_line is None:
        return None, None, None

    # Look for closing '---'
    end_line = None
    for i, line in enumerate(lines[start_line + 1:80], start_line + 1):
        if line.strip() == '---':
            end_line = i
            break

    if end_line is None:
        return None, start_line, None

    # Extract frontmatter content
    fm_lines = lines[start_line + 1:end_line]
    fm_content = '\n'.join(fm_lines)

    return fm_content, start_line, end_line


def parse_frontmatter_yaml(fm_content):
    """Parse YAML frontmatter content.

    Returns:
        dict: Parsed YAML content, or None if parsing fails
    """
    if not HAS_YAML:
        # Fallback: simple key-value parsing
        return parse_frontmatter_simple(fm_content)

    try:
        return yaml.safe_load(fm_content)
    except yaml.YAMLError as e:
        return {'__parse_error__': str(e)}


def parse_frontmatter_simple(fm_content):
    """Simple fallback parser without PyYAML.

    Returns:
        dict: Parsed key-value pairs
    """
    result = {}
    for line in fm_content.split('\n'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if ':' in line:
            key, value = line.split(':', 1)
            result[key.strip()] = value.strip()
    return result


def verify_agent_frontmatter(agent_path, referenced_names=None):
    """Verify that an agent markdown file has valid frontmatter.

    Args:
        agent_path: Path to the agent markdown file
        referenced_names: Optional list of agent names referenced in skill code

    Returns:
        dict: Verification result with status, evidence
    """
    agent_path = Path(agent_path)

    if not agent_path.exists():
        return {
            'status': 'FAIL',
            'file': str(agent_path),
            'evidence': {
                'reason': 'File does not exist',
                'line_range': None
            }
        }

    try:
        with open(agent_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return {
            'status': 'FAIL',
            'file': str(agent_path),
            'evidence': {
                'reason': f'Cannot read file: {str(e)}',
                'line_range': None
            }
        }

    # Find frontmatter
    fm_content, start_line, end_line = find_frontmatter(content)

    if start_line is None:
        return {
            'status': 'FAIL',
            'file': str(agent_path),
            'evidence': {
                'reason': 'Missing frontmatter delimiter (---). Agent files must start with YAML frontmatter.',
                'line_range': '1',
                'suggestion': 'Add --- at the beginning and end of YAML frontmatter'
            }
        }

    if end_line is None:
        return {
            'status': 'FAIL',
            'file': str(agent_path),
            'evidence': {
                'reason': 'Missing closing frontmatter delimiter (---)',
                'line_range': f'{start_line + 1}+',
                'suggestion': f'Add closing --- after line {start_line + 1}'
            }
        }

    # Parse YAML
    parsed = parse_frontmatter_yaml(fm_content)

    # Check for YAML parse errors
    if parsed is None or '__parse_error__' in parsed:
        return {
            'status': 'FAIL',
            'file': str(agent_path),
            'evidence': {
                'reason': f'YAML syntax error: {parsed.get("__parse_error__", "Unknown error")}',
                'line_range': f'{start_line + 1}-{end_line}',
                'suggestion': 'Check YAML syntax (indentation, quotes, special characters)'
            }
        }

    # Check required fields
    missing_fields = []
    for field in REQUIRED_FIELDS:
        if field not in parsed or not parsed[field]:
            missing_fields.append(field)

    if missing_fields:
        return {
            'status': 'FAIL',
            'file': str(agent_path),
            'evidence': {
                'reason': f'Missing required frontmatter field(s): {", ".join(missing_fields)}',
                'line_range': f'{start_line + 1}-{end_line}',
                'required_fields': REQUIRED_FIELDS,
                'found_fields': list(parsed.keys())
            }
        }

    # Check field values are non-empty
    empty_fields = []
    for field in REQUIRED_FIELDS:
        if parsed.get(field) in [None, '', 'null']:
            empty_fields.append(field)

    if empty_fields:
        return {
            'status': 'WARN',
            'file': str(agent_path),
            'evidence': {
                'reason': f'Empty frontmatter field(s): {", ".join(empty_fields)}',
                'line_range': f'{start_line + 1}-{end_line}',
                'fields': parsed
            }
        }

    # Name consistency check: frontmatter name vs filename vs referenced name
    name_warnings = []
    fm_name = parsed.get('name', '').lower().strip() if parsed.get('name') else None
    filename = agent_path.stem.lower()

    if fm_name and referenced_names:
        # Check if frontmatter name matches any referenced name
        matched_ref = None
        for ref in referenced_names:
            ref_lower = ref.lower().strip()
            if fm_name == ref_lower or fm_name in ref_lower or ref_lower in fm_name:
                matched_ref = ref
                break

        if not matched_ref:
            name_warnings.append(f'Frontmatter name "{fm_name}" does not match any referenced agent names: {referenced_names}')

    # Check if frontmatter name matches filename
    if fm_name and fm_name != filename:
        # Allow some flexibility (e.g., rt-tech vs rt-tech-agent)
        if not (filename in fm_name or fm_name in filename):
            name_warnings.append(f'Frontmatter name "{fm_name}" does not match filename "{filename}"')

    # Build evidence
    evidence = {
        'line_range': f'{start_line + 1}-{end_line}',
        'name': parsed.get('name'),
        'description': parsed.get('description', '')[:100] + '...' if len(parsed.get('description', '')) > 100 else parsed.get('description', '')
    }

    if name_warnings:
        evidence['name_consistency_warnings'] = name_warnings
        # Name inconsistency is a warning, not a failure
        return {
            'status': 'WARN',
            'file': str(agent_path),
            'evidence': evidence
        }

    return {
        'status': 'PASS',
        'file': str(agent_path),
        'evidence': evidence
    }


def verify_agent_dir(agent_dir):
    """Verify all agent files in a directory.

    Args:
        agent_dir: Path to directory containing agent .md files

    Returns:
        dict: Summary of verification results
    """
    agent_dir = Path(agent_dir)

    if not agent_dir.exists():
        return {
            'status': 'FAIL',
            'reason': f'Directory does not exist: {agent_dir}'
        }

    results = []
    for md_file in agent_dir.glob('*.md'):
        result = verify_agent_frontmatter(md_file)
        results.append(result)

    # Summary
    passed = sum(1 for r in results if r['status'] == 'PASS')
    failed = sum(1 for r in results if r['status'] == 'FAIL')
    warned = sum(1 for r in results if r['status'] == 'WARN')

    return {
        'status': 'PASS' if failed == 0 else 'FAIL',
        'directory': str(agent_dir),
        'total': len(results),
        'passed': passed,
        'failed': failed,
        'warned': warned,
        'results': results
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description='Verify agent Markdown frontmatter'
    )
    parser.add_argument(
        'path',
        nargs='?',
        help='Path to agent .md file or agent directory'
    )
    parser.add_argument(
        '--agent-dir',
        help='Directory containing agent files'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Output as JSON'
    )

    args = parser.parse_args()

    # Fix Windows console encoding
    if sys.platform == 'win32':
        try:
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        except:
            pass

    # Determine input path
    agent_path = args.path or args.agent_dir

    if not agent_path:
        parser.print_help()
        return 1

    # Run verification
    path = Path(agent_path)

    if path.is_file():
        result = verify_agent_frontmatter(path)
    elif path.is_dir():
        result = verify_agent_dir(path)
    else:
        result = {
            'status': 'FAIL',
            'reason': f'Path does not exist: {agent_path}'
        }

    # Output
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        if result['status'] == 'PASS':
            print(f"[PASS] {result.get('file', result.get('directory', 'N/A'))}")
            if 'evidence' in result:
                ev = result['evidence']
                if 'name' in ev:
                    print(f"  name: {ev['name']}")
                if 'description' in ev:
                    print(f"  description: {ev['description'][:60]}...")
        elif result['status'] == 'WARN':
            print(f"[WARN] {result.get('file', result.get('directory', 'N/A'))}")
            print(f"  {result['evidence']['reason']}")
        else:
            print(f"[FAIL] {result.get('file', result.get('directory', 'N/A'))}")
            print(f"  {result['evidence']['reason']}")

    # Exit code
    if result['status'] == 'FAIL':
        return 2
    elif result['status'] == 'WARN':
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
