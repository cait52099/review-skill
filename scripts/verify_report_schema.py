#!/usr/bin/env python3
"""
verify_report_schema.py - Report Schema Verification Tool

Verifies that a skill audit report contains the required sections:
- 改进建议 (Opportunities) - at least 5 items
- 演进路线 (Evolution Roadmap)
- Backlog - at least 5 items with acceptance + rollback

Usage:
    python verify_report_schema.py <report.md>
    python verify_report_schema.py <report.md> --verbose

Exit codes:
    0 - PASS: All required sections present with minimum items
    1 - FAIL: Missing sections or insufficient items
"""

import sys
import re
import json
import argparse
from pathlib import Path

# Required sections and their patterns
REQUIRED_SECTIONS = {
    'opportunities': {
        'title': r'^##\s+.*(?:改进建议|Opportunities)',
        'min_items': 5,
        'item_pattern': r'^\|\s*\d+\s*\|',  # Table row starting with number
    },
    'roadmap': {
        'title': r'^##\s+.*(?:演进|Evolution).*Roadmap',
        'min_items': 1,  # At least one phase
        'item_pattern': r'(Phase\s*\d+|v\d+|MVP|Current State)',  # Version/phase markers
    },
    'backlog': {
        'title': r'^##\s+Backlog',
        'min_items': 5,
        'item_pattern': r'(EV-\d+|ID)',  # ID column like EV-001 or just look for ID markers
        'acceptance_pattern': r'(Acceptance|验收)',  # Must have acceptance criteria
        'rollback_pattern': r'(Rollback|回滚)',    # Must have rollback plan
    },
    'invocation_chain': {
        'title': r'^##\s+.*(?:调用链路审计|Invocation Chain|Agent Frontmatter)',
        'min_items': 0,  # Can be 0 if no agents found - optional section
        'required': False,  # Optional section - only check if present
        'item_pattern': r'(agent|Agent|frontmatter|Frontmatter|FAIL|PASS|invalid|valid)',
    },
}

def count_items_in_section(content, section_config, start_pos, end_pos):
    """Count items in a section based on the item pattern."""
    section_content = content[start_pos:end_pos]
    items = re.findall(section_config['item_pattern'], section_content, re.MULTILINE)
    return len(items)

def check_section_has_field(content, section_config, start_pos, end_pos, field_name):
    """Check if a section has a specific field (e.g., Acceptance, Rollback)."""
    section_content = content[start_pos:end_pos]
    pattern = section_config.get(f'{field_name}_pattern')
    if pattern:
        return bool(re.search(pattern, section_content, re.IGNORECASE))
    return True  # No requirement for this field

def find_section_bounds(content, title_pattern, min_heading_level=2):
    """Find the start and end positions of a section.

    min_heading_level: 2 means look for ## (top-level), 3 means ### and below
    """
    match = re.search(title_pattern, content, re.IGNORECASE | re.MULTILINE)
    if not match:
        return None, None

    # Find the end of the title line (not just the match)
    line_end = content.find('\n', match.start())
    if line_end == -1:
        start = len(content)
    else:
        start = line_end + 1

    # Find the next TOP-LEVEL heading (##) or end of file
    # This allows sub-sections (###) to be part of the current section
    if min_heading_level == 2:
        # Look for ## (same level as current)
        next_match = re.search(r'\n##\s+', content[start:])
    else:
        # Look for any heading
        next_match = re.search(r'\n#{1,6}\s+', content[start:])

    if next_match:
        end = start + next_match.start()
    else:
        end = len(content)

    return start, end

def verify_report(report_path):
    """Verify that the report has all required sections."""
    report_path = Path(report_path)

    if not report_path.exists():
        print(f"[!] Error: Report file not found: {report_path}")
        return False, ["Report file not found"]

    with open(report_path, 'r', encoding='utf-8') as f:
        content = f.read()

    results = []
    all_passed = True

    print(f"[*] Verifying report: {report_path.name}")
    print("=" * 50)

    for section_name, config in REQUIRED_SECTIONS.items():
        title_pattern = config['title']
        min_items = config['min_items']
        is_required = config.get('required', True)  # Default to required

        start, end = find_section_bounds(content, title_pattern)

        if start is None:
            if is_required:
                print(f"[!] FAIL: Missing section '{section_name}'")
                results.append(f"Missing: {section_name}")
                all_passed = False
            else:
                print(f"[*] {section_name}: Optional section - skipped")
                results.append(f"{section_name}: Optional - skipped")
            continue

        # Count items
        item_count = count_items_in_section(content, config, start, end)

        # Check for required fields
        has_acceptance = check_section_has_field(
            content, config, start, end, 'acceptance')
        has_rollback = check_section_has_field(
            content, config, start, end, 'rollback')

        # Report results
        passed = True
        status = "OK"

        if item_count < min_items:
            print(f"[!] FAIL: {section_name} - only {item_count}/{min_items} items")
            passed = False
            all_passed = False
        else:
            print(f"[*] {section_name}: {item_count} items [OK]")

        # Special checks for backlog
        if section_name == 'backlog':
            if not has_acceptance:
                print(f"[!] FAIL: Backlog missing Acceptance criteria")
                passed = False
                all_passed = False
            else:
                print(f"    - Acceptance criteria [OK]")

            if not has_rollback:
                print(f"[!] FAIL: Backlog missing Rollback plan")
                passed = False
                all_passed = False
            else:
                print(f"    - Rollback plan [OK]")

        if passed:
            results.append(f"{section_name}: PASS ({item_count} items)")
        else:
            results.append(f"{section_name}: FAIL ({item_count}/{min_items} items)")

    print("=" * 50)

    if all_passed:
        print("[*] RESULT: PASS - All required sections present")
        return True, results
    else:
        print("[!] RESULT: FAIL - Report schema incomplete")
        print("[!] Action: Re-run synthesize to add missing sections")
        return False, results


def verify_invocation_checks(audit_dir):
    """Verify invocation_checks.json for agent frontmatter failures.

    Args:
        audit_dir: Path to audit directory containing invocation_checks.json

    Returns:
        tuple: (passed: bool, results: list)
    """
    audit_dir = Path(audit_dir)
    invocation_checks_file = audit_dir / 'invocation_checks.json'

    if not invocation_checks_file.exists():
        print(f"[*] invocation_checks.json not found - skipping invocation chain check")
        return True, ["invocation_checks.json: not found, skipping"]

    try:
        with open(invocation_checks_file, 'r', encoding='utf-8') as f:
            checks = json.load(f)
    except json.JSONDecodeError as e:
        print(f"[!] FAIL: invocation_checks.json has invalid JSON: {e}")
        return False, [f"invocation_checks.json: invalid JSON - {e}"]

    results = []

    # Check overall status
    status = checks.get('status', 'UNKNOWN')
    findings = checks.get('findings', [])
    summary = checks.get('summary', {})

    print(f"[*] Invocation Chain Check:")
    print(f"    - Status: {status}")
    print(f"    - Total agents: {summary.get('total_agent_files', 0)}")
    print(f"    - Valid: {summary.get('valid_agents', 0)}")
    print(f"    - Invalid: {summary.get('invalid_agents', 0)}")
    print(f"    - Warnings: {summary.get('warnings', 0)}")

    # Check for invalid agents (frontmatter failures)
    invalid_agents = [f for f in findings if f.get('severity') == 'high' and 'agent_frontmatter_invalid' in f.get('type', '')]

    if invalid_agents:
        print(f"[!] FAIL: {len(invalid_agents)} agent(s) with invalid frontmatter:")
        for agent in invalid_agents[:5]:  # Show first 5
            print(f"    - {Path(agent['file']).name}: {agent.get('reason', 'Unknown')}")
        if len(invalid_agents) > 5:
            print(f"    ... and {len(invalid_agents) - 5} more")
        results.append(f"frontmatter: FAIL ({len(invalid_agents)} invalid agents)")
        return False, results

    if status == 'FAIL':
        results.append(f"frontmatter: FAIL (status=FAIL)")
        return False, results

    results.append(f"frontmatter: PASS ({summary.get('valid_agents', 0)} valid)")
    return True, results


def extract_top_items(report_path, section_name, count=5):
    """Extract top N item titles from a section."""
    report_path = Path(report_path)

    if not report_path.exists():
        return []

    with open(report_path, 'r', encoding='utf-8') as f:
        content = f.read()

    config = REQUIRED_SECTIONS.get(section_name)
    if not config:
        return []

    title_pattern = config['title']
    start, end = find_section_bounds(content, title_pattern)

    if start is None:
        return []

    section_content = content[start:end]

    # Extract item titles - section-specific formats
    titles = []
    lines = section_content.split('\n')

    if section_name == 'opportunities':
        # Format: Table row like | 1 | category | title | desc | priority |
        for line in lines[:count+10]:
            match = re.match(r'\|\s*\d+\s*\|[^|]*\|([^|]+)\|', line)
            if match:
                title = match.group(1).strip()
                if title:
                    titles.append(title)

    elif section_name == 'backlog':
        # Format: Table with ID column like | EV-001 | theme | title |
        # Try both table format and detailed format, collect all
        for line in lines[:count+15]:
            # Table format: | EV-001 | theme | Title |
            match = re.match(r'\|\s*[A-Z]+-\d+\s*\|[^|]*\|\s*([^|]+)', line)
            if match:
                title = match.group(1).strip()
                if title:
                    titles.append(title)

        # If no table format found, try detailed format
        if not titles:
            for line in lines[:count+15]:
                match = re.match(r'####\s+[A-Z]+-\d+:\s*(.+)', line)
                if match:
                    title = match.group(1).strip()
                    if title:
                        titles.append(title)
    else:
        # Default: look for any numbered items
        for line in lines[:count+10]:
            match = re.match(r'\|\s*\d+\s*\|\s*([^|]+)', line)
            if match:
                title = match.group(1).strip()
                if title:
                    titles.append(title)

    return titles[:count]

def main():
    parser = argparse.ArgumentParser(
        description='Verify skill audit report schema'
    )
    parser.add_argument(
        'report',
        nargs='?',
        help='Path to report.md'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show detailed output'
    )
    parser.add_argument(
        '--top-opportunities',
        action='store_true',
        help='Extract top 5 opportunities titles'
    )
    parser.add_argument(
        '--top-backlog',
        action='store_true',
        help='Extract top 5 backlog titles'
    )

    args = parser.parse_args()

    # Fix Windows console encoding
    if sys.platform == 'win32':
        try:
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        except:
            pass

    # If no report provided, try to find latest
    if not args.report:
        # Look for latest report in audit_reports
        audit_reports = Path('.')
        if not audit_reports.exists():
            print("[!] No report specified and audit_reports not found")
            return 1

        # Find latest report.md
        reports = list(audit_reports.glob('**/report.md'))
        if not reports:
            print("[!] No report.md found")
            return 1

        # Sort by mtime
        reports.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        args.report = str(reports[0])
        print(f"[*] Using latest report: {args.report}")

    # Verify report
    passed, results = verify_report(args.report)

    # Verify invocation_checks.json (if exists)
    audit_dir = Path(args.report).parent
    inv_passed, inv_results = verify_invocation_checks(audit_dir)

    # Combine results
    results.extend(inv_results)
    if not inv_passed:
        passed = False

    if args.verbose:
        for r in results:
            print(f"  - {r}")

    if args.top_opportunities:
        print("\n[*] Top 5 Opportunities:")
        titles = extract_top_items(args.report, 'opportunities', 5)
        for i, title in enumerate(titles, 1):
            print(f"  {i}. {title}")

    if args.top_backlog:
        print("\n[*] Top 5 Backlog:")
        titles = extract_top_items(args.report, 'backlog', 5)
        for i, title in enumerate(titles, 1):
            print(f"  {i}. {title}")

    return 0 if passed else 1

if __name__ == '__main__':
    sys.exit(main())
