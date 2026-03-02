#!/usr/bin/env python3
"""
list_skills.py - Skill Discovery Tool for review-skill

Scans both project and personal skill directories to discover available skills.
Outputs skills_index.json and console table.

Usage:
    python list_skills.py [--json-output <path>]

Examples:
    python list_skills.py
    python list_skills.py --json-output ./skills_index.json
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path
import argparse

# Cross-platform home directory detection
def get_home_dir():
    """Get user home directory cross-platform."""
    if os.name == 'nt':  # Windows
        return Path(os.environ.get('USERPROFILE', os.environ.get('HOME', '')))
    else:  # Unix-like
        return Path(os.environ.get('HOME', ''))

def find_project_skills():
    """
    Find project skills by traversing upward from current directory.
    Looks for .claude/skills directories.
    """
    project_skills = []
    current = Path.cwd()

    # Get home directory to avoid traversing into home
    home = get_home_dir()

    # Limit traversal to prevent infinite loops
    max_depth = 10
    for _ in range(max_depth):
        # Stop if we reach home directory
        try:
            current.resolve().relative_to(home.resolve())
            # If we're at or below home, don't search
            if str(current.resolve()).startswith(str(home.resolve())):
                break
        except:
            pass

        skills_dir = current / '.claude' / 'skills'
        if skills_dir.exists() and skills_dir.is_dir():
            # Found project skills - stop here (don't go higher)
            for item in skills_dir.iterdir():
                if item.is_dir():
                    skill_md = item / 'SKILL.md'
                    has_skill_md = skill_md.exists()
                    mtime = None
                    if has_skill_md:
                        try:
                            mtime = datetime.fromtimestamp(skill_md.stat().st_mtime).isoformat()
                        except:
                            pass

                    project_skills.append({
                        'name': item.name,
                        'path': str(item.resolve()),
                        'source': 'project',
                        'has_skill_md': has_skill_md,
                        'mtime': mtime
                    })
            break

        parent = current.parent
        if parent == current:  # Reached root
            break
        current = parent

    return project_skills

def find_personal_skills():
    """
    Find personal skills in ~/.claude/skills (or %USERPROFILE%\.claude\skills on Windows).
    """
    personal_skills = []
    home = get_home_dir()

    # Primary location
    skills_dir = home / '.claude' / 'skills'

    if skills_dir.exists() and skills_dir.is_dir():
        for item in skills_dir.iterdir():
            if item.is_dir():
                skill_md = item / 'SKILL.md'
                has_skill_md = skill_md.exists()
                mtime = None
                if has_skill_md:
                    try:
                        mtime = datetime.fromtimestamp(skill_md.stat().st_mtime).isoformat()
                    except:
                        pass

                personal_skills.append({
                    'name': item.name,
                    'path': str(item.resolve()),
                    'source': 'personal',
                    'has_skill_md': has_skill_md,
                    'mtime': mtime
                })

    return personal_skills

def find_all_skills():
    """
    Find all skills from both project and personal locations.
    Handles duplicates by marking conflicts.
    """
    project = find_project_skills()
    personal = find_personal_skills()

    # Combine and check for duplicates
    all_skills = {}

    # First pass: add project skills
    for skill in project:
        name = skill['name']
        skill['original_source'] = skill['source']
        all_skills[name] = skill

    # Second pass: add personal skills, mark conflicts
    for skill in personal:
        name = skill['name']
        if name in all_skills:
            # Duplicate - mark both as conflicts
            existing = all_skills[name]
            existing['conflict'] = True
            existing['sources'] = [existing['original_source'], skill['source']]

            skill['conflict'] = True
            skill['sources'] = [existing['original_source'], skill['source']]
            skill['original_source'] = skill['source']
            all_skills[name] = skill
        else:
            skill['original_source'] = skill['source']
            all_skills[name] = skill

    # Convert back to list
    skills_list = list(all_skills.values())

    # Sort by name
    skills_list.sort(key=lambda x: x['name'])

    return skills_list

def print_skills_table(skills):
    """Print skills in a formatted table."""
    if not skills:
        print("No skills found.")
        return

    # Calculate column widths
    name_width = max(len(s['name']) for s in skills) + 2
    source_width = 10
    path_width = min(max(len(s['path']) for s in skills), 50) + 2

    # Print header
    print(f"{'#':<4} {'Name':<{name_width}} {'Source':<{source_width}} {'Has SKILL.md':<15} {'mtime':<20}")
    print("-" * (4 + name_width + source_width + 15 + 20))

    # Print each skill
    for i, skill in enumerate(skills, 1):
        conflict_marker = " [CONFLICT]" if skill.get('conflict') else ""
        source = skill['source']
        if skill.get('conflict'):
            source = f"{skill.get('sources', [source])}"

        print(f"{i:<4} {skill['name']:<{name_width}} {source:<{source_width}} {str(skill['has_skill_md']):<15} {str(skill.get('mtime', 'N/A')):<20}")

    print()

    # Print conflict warnings
    conflicts = [s for s in skills if s.get('conflict')]
    if conflicts:
        print("[!] Duplicate skill names detected:")
        for skill in conflicts:
            print(f"   - {skill['name']}: found in {skill.get('sources', [])}")
            print(f"     Use --source=project or --source=personal to disambiguate")
        print()

def get_next_command(skill_name, source=None):
    """Generate the next command for the user."""
    if source:
        return f"/review-skill {skill_name} --source={source}"
    return f"/review-skill {skill_name}"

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
        description='List available Claude Code skills'
    )
    parser.add_argument(
        '--json-output',
        type=str,
        help='Output skills index to JSON file'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress console output, only write JSON'
    )

    args = parser.parse_args()

    # Find all skills
    skills = find_all_skills()

    # Output JSON
    result = {
        'scan_time': datetime.now().isoformat(),
        'total_skills': len(skills),
        'project_count': len([s for s in skills if s['source'] == 'project']),
        'personal_count': len([s for s in skills if s['source'] == 'personal']),
        'conflicts': len([s for s in skills if s.get('conflict')]),
        'skills': skills
    }

    if args.json_output:
        output_path = Path(args.json_output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"Skills index written to: {output_path}")

    if not args.quiet:
        print(f"\n[*] Found {len(skills)} skill(s)")
        print(f"   Project: {result['project_count']} | Personal: {result['personal_count']}")
        if result['conflicts'] > 0:
            print(f"   [!] Conflicts: {result['conflicts']}")
        print()
        print_skills_table(skills)

        # Show next commands
        print("[>] Next commands:")
        for skill in skills[:5]:
            if skill.get('conflict'):
                print(f"   /review-skill {skill['name']} --source=project")
                print(f"   /review-skill {skill['name']} --source=personal")
            else:
                print(f"   {get_next_command(skill['name'], skill['source'])}")

        if len(skills) > 5:
            print(f"   ... and {len(skills) - 5} more")

        print("\n[*] Tips:")
        print("   /review-skill --all --quick    # Batch audit all skills")
        print("   /review-skill <name>           # Audit specific skill")

    return 0

if __name__ == '__main__':
    sys.exit(main())
