#!/usr/bin/env python3
"""
batch_quick_audit.py - Batch Quick Audit Tool for review-skill

Runs quick audits on multiple skills without LLM agents.
Generates inventory.json, checks.json, and summary.md for each skill.
Outputs all_skills_summary.md with ranking.

Usage:
    python batch_quick_audit.py [--output-dir <path>] [--source project|personal]

Examples:
    python batch_quick_audit.py
    python batch_quick_audit.py --source personal
    python batch_quick_audit.py --output-dir ./audits
"""

import os
import sys
import json
import subprocess
from datetime import datetime
from pathlib import Path
import argparse

# Add scripts directory to path for imports
SCRIPT_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(SCRIPT_DIR))

from list_skills import find_all_skills, find_project_skills, find_personal_skills

def run_quick_audit(skill_path, skill_name, output_base):
    """
    Run quick audit on a single skill.
    Returns path to the audit directory and findings summary.
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    audit_dir = output_base / skill_name / timestamp
    audit_dir.mkdir(parents=True, exist_ok=True)

    print(f"  [>] Auditing: {skill_name} -> {audit_dir}")

    # Step 1: Run scan_skill.py
    try:
        result = subprocess.run(
            [sys.executable, str(SCRIPT_DIR / 'scan_skill.py'), skill_path, '--out-dir', str(audit_dir)],
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode != 0:
            print(f"    [!]  scan_skill failed: {result.stderr}")
            return None
    except Exception as e:
        print(f"    [!]  scan_skill error: {e}")
        return None

    # Step 2: Run static_checks.py
    try:
        result = subprocess.run(
            [sys.executable, str(SCRIPT_DIR / 'static_checks.py'), '--audit-dir', str(audit_dir)],
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode != 0:
            print(f"    [!]  static_checks failed: {result.stderr}")
    except Exception as e:
        print(f"    [!]  static_checks error: {e}")

    # Step 3: Generate summary
    checks_file = audit_dir / 'checks.json'
    inventory_file = audit_dir / 'inventory.json'

    summary = {
        'skill_name': skill_name,
        'skill_path': skill_path,
        'audit_time': datetime.now().isoformat(),
        'audit_dir': str(audit_dir),
        'total_findings': 0,
        'findings_by_type': {},
        'risk_score': 0
    }

    if checks_file.exists():
        with open(checks_file, 'r', encoding='utf-8') as f:
            checks = json.load(f)
            summary['total_findings'] = checks.get('total_findings', 0)
            summary['findings_by_type'] = checks.get('summary', {})

            # Calculate risk score (lower is better)
            findings = checks.get('findings', [])
            risk_score = 0
            for f in findings:
                severity = f.get('severity', 'low')
                if severity == 'high':
                    risk_score += 10
                elif severity == 'medium':
                    risk_score += 5
                else:
                    risk_score += 1
            summary['risk_score'] = risk_score

    # Write individual summary
    summary_file = audit_dir / 'summary.md'
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write(f"# Quick Audit Summary: {skill_name}\n\n")
        f.write(f"**Audit Time**: {summary['audit_time']}\n\n")
        f.write(f"**Skill Path**: {skill_path}\n\n")
        f.write(f"## Findings\n\n")
        f.write(f"- Total Findings: {summary['total_findings']}\n")
        for ftype, count in summary['findings_by_type'].items():
            f.write(f"- {ftype}: {count}\n")
        f.write(f"\n**Risk Score**: {summary['risk_score']} (lower is better)\n")

    return summary

def generate_all_skills_summary(audits, output_dir):
    """
    Generate all_skills_summary.md with rankings.
    """
    # Sort by risk score (ascending - lower is better)
    sorted_audits = sorted(audits, key=lambda x: x.get('risk_score', 999))

    summary_file = output_dir / 'all_skills_summary.md'

    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("# All Skills Quick Audit Summary\n\n")
        f.write(f"**Generated**: {datetime.now().isoformat()}\n\n")
        f.write(f"**Total Skills Audited**: {len(audits)}\n\n")

        # Rankings by risk score
        f.write("## Risk Ranking (lower is better)\n\n")
        f.write("| Rank | Skill | Risk Score | Findings |\n")
        f.write("|------|-------|------------|----------|\n")

        for i, audit in enumerate(sorted_audits, 1):
            findings = audit.get('total_findings', 0)
            risk = audit.get('risk_score', 0)
            f.write(f"| {i} | {audit['skill_name']} | {risk} | {findings} |\n")

        f.write("\n")

        # Rankings by findings count
        by_findings = sorted(audits, key=lambda x: x.get('total_findings', 0))
        f.write("## Findings Count Ranking\n\n")
        f.write("| Rank | Skill | Findings |\n")
        f.write("|------|-------|----------|\n")

        for i, audit in enumerate(by_findings, 1):
            findings = audit.get('total_findings', 0)
            f.write(f"| {i} | {audit['skill_name']} | {findings} |\n")

        f.write("\n")

        # Summary statistics
        total_findings = sum(a.get('total_findings', 0) for a in audits)
        avg_risk = sum(a.get('risk_score', 0) for a in audits) / len(audits) if audits else 0

        f.write("## Statistics\n\n")
        f.write(f"- Total Findings: {total_findings}\n")
        f.write(f"- Average Risk Score: {avg_risk:.1f}\n")
        f.write(f"- Skills with Findings: {len([a for a in audits if a.get('total_findings', 0) > 0])}\n")
        f.write(f"- Clean Skills: {len([a for a in audits if a.get('total_findings', 0) == 0])}\n")

    return summary_file

def main():
    # Fix Windows console encoding
    import io
    import sys
    if sys.platform == 'win32':
        try:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        except:
            pass

    parser = argparse.ArgumentParser(
        description='Batch quick audit for all available skills'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='./audit_reports',
        help='Output directory for audit reports'
    )
    parser.add_argument(
        '--source',
        type=str,
        choices=['project', 'personal', 'all'],
        default='all',
        help='Source of skills to audit'
    )
    parser.add_argument(
        '--json-output',
        type=str,
        help='Output aggregated results to JSON file'
    )

    args = parser.parse_args()

    # Find skills
    if args.source == 'project':
        skills = find_project_skills()
    elif args.source == 'personal':
        skills = find_personal_skills()
    else:
        skills = find_all_skills()

    # Filter out conflicts if source is specific
    if args.source in ['project', 'personal']:
        skills = [s for s in skills if s['source'] == args.source]

    if not skills:
        print("No skills found to audit.")
        return 1

    print(f"\n[*] Found {len(skills)} skill(s) to audit")
    print(f"   Source: {args.source}")
    print(f"   Output: {args.output_dir}")
    print()

    # Create output directory
    output_base = Path(args.output_dir)
    output_base.mkdir(parents=True, exist_ok=True)

    # Run audits
    audits = []
    for skill in skills:
        if skill.get('conflict') and args.source == 'all':
            # Skip conflicts in all mode, user needs to specify source
            print(f"  ⏭️  Skipping {skill['name']} (conflict - use --source to select)")
            continue

        result = run_quick_audit(skill['path'], skill['name'], output_base)
        if result:
            audits.append(result)

    print(f"\n[*] Audited {len(audits)} skill(s)")

    if not audits:
        print("No audits completed.")
        return 1

    # Generate summary
    summary_file = generate_all_skills_summary(audits, output_base)
    print(f"[+] Summary: {summary_file}")

    # Output JSON if requested
    if args.json_output:
        json_output = Path(args.json_output)
        json_output.parent.mkdir(parents=True, exist_ok=True)
        with open(json_output, 'w', encoding='utf-8') as f:
            json.dump({
                'scan_time': datetime.now().isoformat(),
                'total_audited': len(audits),
                'audits': audits
            }, f, indent=2, ensure_ascii=False)
        print(f"[@] JSON: {json_output}")

    # Print quick summary
    print("\n[=] Quick Stats:")
    total_findings = sum(a.get('total_findings', 0) for a in audits)
    avg_risk = sum(a.get('risk_score', 0) for a in audits) / len(audits) if audits else 0
    print(f"   Total Findings: {total_findings}")
    print(f"   Average Risk Score: {avg_risk:.1f}")

    # Print top 3 by risk
    by_risk = sorted(audits, key=lambda x: x.get('risk_score', 0))[:3]
    print("\n[^] Top 3 (Lowest Risk):")
    for i, a in enumerate(by_risk, 1):
        print(f"   {i}. {a['skill_name']} (score: {a.get('risk_score', 0)})")

    return 0

if __name__ == '__main__':
    sys.exit(main())
