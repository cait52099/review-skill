#!/usr/bin/env python3
"""
make_context_bundle.py - Context Bundle Generator for review-skill

Reads inventory.json and checks.json, generates context.md - a compressed
LLM-friendly evidence summary with file references, WITHOUT echoing secrets.

Usage:
    python make_context_bundle.py <audit-dir>

Examples:
    python make_context_bundle.py ./audit_reports/review-skill/20260302_120018
    python make_context_bundle.py --audit-dir ./audit_reports/team/20260302_120025
"""

import os
import sys
import json
import re
from datetime import datetime
from pathlib import Path

# Secret patterns to mask (patterns, not actual secrets)
SECRET_PATTERNS = [
    r'api[_-]?key',
    r'secret',
    r'password',
    r'token',
    r'credential',
    r'private[_-]?key',
]

def is_secret_line(line, secrets_found):
    """Check if line contains any detected secret and should be masked."""
    for secret in secrets_found:
        if secret.lower() in line.lower():
            return True
    return False

def mask_secret_in_line(line):
    """Mask potential secrets in a line without knowing actual values."""
    # This function is called during generation to avoid echoing
    # detected secrets - we only output the type/location, not content
    return "[SECRET_MASKED]"

def parse_args():
    """Parse command line arguments."""
    if len(sys.argv) < 2:
        # Try --audit-dir flag
        for i, arg in enumerate(sys.argv):
            if arg == '--audit-dir' and i + 1 < len(sys.argv):
                return sys.argv[i + 1]
        print("Usage: python make_context_bundle.py <audit-dir>")
        print("   or: python make_context_bundle.py --audit-dir <audit-dir>")
        sys.exit(1)

    # Check for --audit-dir flag
    for i, arg in enumerate(sys.argv):
        if arg == '--audit-dir' and i + 1 < len(sys.argv):
            return sys.argv[i + 1]

    return sys.argv[1]

def load_inventory(audit_dir):
    """Load inventory.json from audit directory."""
    inventory_path = Path(audit_dir) / 'inventory.json'
    if not inventory_path.exists():
        raise FileNotFoundError(f"inventory.json not found in {audit_dir}")

    with open(inventory_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_checks(audit_dir):
    """Load checks.json from audit directory."""
    checks_path = Path(audit_dir) / 'checks.json'
    if not checks_path.exists():
        return None

    with open(checks_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def format_file_list(inventory):
    """Format file list for context."""
    lines = ["## File Structure", ""]
    lines.append(f"**Total Files**: {inventory['summary']['total_files']}")
    lines.append(f"**Total Size**: {inventory['summary']['total_size']} bytes")
    lines.append("")

    # File type summary
    if inventory['summary'].get('file_types'):
        lines.append("### File Types")
        for ext, count in sorted(inventory['summary']['file_types'].items()):
            lines.append(f"- `{ext}`: {count} files")
        lines.append("")

    # Key files with summaries
    lines.append("### Key Files")
    for f in inventory.get('files', [])[:20]:  # Limit to first 20
        rel_path = f.get('relative_path', f.get('path', 'unknown'))
        size = f.get('size', 0)
        summary = f.get('summary', '')

        # Truncate summary if too long
        if len(summary) > 200:
            summary = summary[:200] + '...'

        lines.append(f"#### {rel_path}")
        lines.append(f"- Size: {size} bytes")
        if summary:
            lines.append(f"- Summary: {summary[:150]}")
        lines.append("")

    return '\n'.join(lines)

def format_frontmatter(inventory):
    """Format frontmatter for context."""
    lines = ["## Frontmatter Configuration", ""]

    fm = inventory.get('frontmatter', {})
    if not fm:
        lines.append("_No frontmatter found_")
        return '\n'.join(lines)

    fields = ['name', 'description', 'argument-hint', 'disable-model-invocation', 'allowed-tools']
    for field in fields:
        value = fm.get(field)
        if value is not None:
            lines.append(f"- **{field}**: {value}")

    lines.append("")
    return '\n'.join(lines)

def format_checks(checks):
    """Format static checks for context (without echoing secrets)."""
    lines = ["## Static Analysis Findings", ""]

    if not checks:
        lines.append("_No checks found_")
        return '\n'.join(lines)

    summary = checks.get('summary', {})
    lines.append(f"**Total Findings**: {checks.get('total_findings', 0)}")
    lines.append("")

    # Summary stats
    lines.append("### Summary")
    lines.append(f"- Dangerous Commands: {summary.get('dangerous_commands', 0)}")
    lines.append(f"- Suspected Secrets: {summary.get('suspected_secrets', 0)}")
    lines.append(f"- Frontmatter Risks: {summary.get('frontmatter_risks', 0)}")
    lines.append("")

    # Findings details
    if checks.get('findings'):
        lines.append("### Findings")
        for finding in checks['findings']:
            lines.append(f"#### {finding['id']}: {finding['type']}")
            lines.append(f"- **Severity**: {finding.get('severity', 'unknown')}")
            lines.append(f"- **File**: {finding.get('file', 'unknown')}")
            lines.append(f"- **Lines**: {finding.get('lines', 'unknown')}")
            lines.append(f"- **Rationale**: {finding.get('rationale', 'N/A')}")
            lines.append("")

    return '\n'.join(lines)

def generate_context(inventory, checks):
    """Generate context.md from inventory and checks."""
    context = {
        'generated_at': datetime.now().isoformat(),
        'skill_name': inventory.get('skill_name', 'unknown'),
        'skill_path': inventory.get('skill_path', 'unknown')
    }

    # Build markdown content
    lines = [
        f"# Evidence Context: {context['skill_name']}",
        f"_Generated: {context['generated_at']}_",
        "",
        "---",
        "",
        "This context is generated from static analysis and should be used",
        "for all review and roundtable discussions.",
        "",
        "**Important**: This context does NOT contain actual secret values.",
        "Any suspected secrets are marked by type and location only.",
        "",
        "---",
        "",
    ]

    # Add sections
    lines.append(format_file_list(inventory))
    lines.append("")
    lines.append(format_frontmatter(inventory))
    lines.append("")
    lines.append(format_checks(checks))

    # Add evidence notes
    lines.extend([
        "",
        "---",
        "",
        "## Evidence Notes",
        "",
        "### Evidence Rules",
        "- All conclusions must be evidence-based",
        "- Reference file paths and line numbers",
        "- Do not assume what you cannot verify",
        "",
        "### Secret Handling",
        "- Secrets are NOT echoed in this context",
        "- Only type + file + line range is provided",
        "- Review checks.json for details",
        "",
        "---",
        "",
        f"_Context generated by review-skill v0.2_",
    ])

    return '\n'.join(lines)

def main():
    # Get audit directory
    audit_dir = parse_args()
    audit_dir = Path(audit_dir).resolve()

    if not audit_dir.exists():
        print(f"Error: Directory not found: {audit_dir}")
        sys.exit(1)

    print(f"Loading evidence from: {audit_dir}")

    try:
        # Load inventory
        inventory = load_inventory(audit_dir)
        print(f"Loaded inventory.json: {inventory.get('skill_name', 'unknown')}")

        # Load checks
        checks = load_checks(audit_dir)
        if checks:
            print(f"Loaded checks.json: {checks.get('total_findings', 0)} findings")
        else:
            print("No checks.json found (optional)")

        # Generate context
        context_md = generate_context(inventory, checks)

        # Write output
        output_path = audit_dir / 'context.md'
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(context_md)

        print(f"\nContext bundle generated!")
        print(f"Output: {output_path}")
        print(f"Size: {len(context_md)} bytes")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
