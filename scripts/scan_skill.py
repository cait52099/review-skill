#!/usr/bin/env python3
"""
scan_skill.py - Skill Scanner for review-skill

Scans a Claude Code skill directory and generates inventory.json with:
- File listing with size, mtime
- Key file summaries
- Frontmatter parsing results

Usage:
    python scan_skill.py <skill-path|skill-name> [output-dir]

Examples:
    python scan_skill.py review-skill
    python scan_skill.py /path/to/skill
    python scan_skill.py team ./audit_reports
"""

import os
import sys
import json
import re
import stat
from datetime import datetime
from pathlib import Path

# Default exclusions to avoid scanning output directories, caches, etc.
DEFAULT_EXCLUDES = [
    'audit_reports',  # review-skill output
    'audits',         # Alternative output dir
    'trace',          # Trace logs
    '.git',           # Git data
    '__pycache__',   # Python cache
    'node_modules',   # NPM packages
    '.venv',          # Python virtual env
    'venv',           # Python virtual env
    '.env',           # Environment files
    'temp',           # Temp directories
    'tmp',            # Temp directories
    'test',           # Test outputs
    'logs',           # Log files
    '.cache',         # Cache directories
]

# Cross-platform home directory detection
def get_home_dir():
    """Get user home directory cross-platform."""
    if os.name == 'nt':  # Windows
        return Path(os.environ.get('USERPROFILE', os.environ.get('HOME', '')))
    else:  # Unix-like
        return Path(os.environ.get('HOME', ''))

def find_skill(skill_ref):
    """
    Find skill by name or path.
    Search order: project .claude/skills -> ~/.claude/skills
    """
    skill_ref = skill_ref.strip()

    # If it's an absolute path, check if exists
    if os.path.isabs(skill_ref):
        if Path(skill_ref).exists():
            return skill_ref
        return None

    # If it's a relative path from current directory
    if Path(skill_ref).exists():
        return str(Path(skill_ref).resolve())

    # Search in project .claude/skills
    project_skills = Path('.claude/skills') / skill_ref
    if project_skills.exists():
        return str(project_skills.resolve())

    # Search in ~/.claude/skills
    home = get_home_dir()
    user_skills = home / '.claude' / 'skills' / skill_ref
    if user_skills.exists():
        return str(user_skills.resolve())

    # Also check without .claude prefix for user skills
    user_skills_alt = home / '.claude' / 'skills'
    if user_skills_alt.exists():
        for item in user_skills_alt.iterdir():
            if item.is_dir() and item.name == skill_ref:
                return str(item.resolve())

    return None

def parse_frontmatter(content):
    """
    Parse YAML frontmatter from skill markdown file.
    Light regex-based parsing - no pyyaml dependency.
    """
    result = {
        'name': None,
        'description': None,
        'argument-hint': None,
        'disable-model-invocation': None,
        'allowed-tools': None,
        'raw_frontmatter': None
    }

    # Match YAML frontmatter (--- at start and end)
    pattern = r'^---\s*\n(.*?)\n---\s*\n'
    match = re.search(pattern, content, re.DOTALL)

    if not match:
        return result

    fm_content = match.group(1)
    result['raw_frontmatter'] = fm_content

    # Parse individual fields
    fields = ['name', 'description', 'argument-hint', 'disable-model-invocation', 'allowed-tools']
    for field in fields:
        # Match field: value (handles quoted and unquoted values)
        field_pattern = rf'{field}:\s*(.*?)(?:\n|$)'
        field_match = re.search(field_pattern, fm_content)
        if field_match:
            value = field_match.group(1).strip()
            # Remove quotes if present
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1]
            result[field] = value

    return result

def get_file_info(filepath):
    """Get file information including size, mtime, and content summary."""
    try:
        st = os.stat(filepath)
        file_stat = {
            'path': filepath,
            'size': st.st_size,
            'mtime': datetime.fromtimestamp(st.st_mtime).isoformat(),
            'mtime_unix': st.st_mtime,
            'is_binary': False
        }

        # Check if file is binary (first 512 bytes)
        try:
            with open(filepath, 'rb') as f:
                chunk = f.read(512)
                # Check for null bytes which indicate binary
                if b'\x00' in chunk:
                    file_stat['is_binary'] = True
                    file_stat['summary'] = '[binary file]'
                else:
                    # Try to read as text and get summary
                    try:
                        with open(filepath, 'r', encoding='utf-8') as tf:
                            content = tf.read()
                            file_stat['summary'] = content[:500] + ('...' if len(content) > 500 else '')
                    except:
                        file_stat['summary'] = '[cannot read as text]'
        except Exception as e:
            file_stat['summary'] = f'[error reading: {str(e)}]'

        return file_stat
    except Exception as e:
        return {
            'path': filepath,
            'error': str(e)
        }

def scan_skill(skill_path, output_dir=None, excludes=None):
    """
    Scan a skill directory and generate inventory.

    Args:
        skill_path: Path to skill directory
        output_dir: Optional output directory
        excludes: List of directory/file names to exclude (default: DEFAULT_EXCLUDES)
    """
    skill_path = Path(skill_path)

    if not skill_path.exists():
        raise FileNotFoundError(f"Skill not found: {skill_path}")

    # Use provided excludes or default
    exclude_set = set(excludes) if excludes else set(DEFAULT_EXCLUDES)

    inventory = {
        'skill_name': skill_path.name,
        'skill_path': str(skill_path.resolve()),
        'scan_time': datetime.now().isoformat(),
        'excludes_used': list(exclude_set),
        'files': [],
        'frontmatter': {},
        'summary': {
            'total_files': 0,
            'total_size': 0,
            'file_types': {}
        }
    }

    # Collect all files recursively with exclusions
    files = []
    for root, dirs, filenames in os.walk(skill_path):
        # Skip hidden directories
        dirs[:] = [d for d in dirs if not d.startswith('.')]

        # Apply exclusions - filter out excluded directory names
        dirs[:] = [d for d in dirs if d not in exclude_set]

        for filename in filenames:
            if not filename.startswith('.'):
                filepath = Path(root) / filename
                files.append(str(filepath))

    # Process each file
    for filepath in files:
        rel_path = str(Path(filepath).relative_to(skill_path))
        file_info = get_file_info(filepath)
        file_info['relative_path'] = rel_path
        inventory['files'].append(file_info)

        # Update summary
        if 'size' in file_info:
            inventory['summary']['total_size'] += file_info['size']

            # Count file types
            ext = Path(filepath).suffix or 'no_extension'
            inventory['summary']['file_types'][ext] = inventory['summary']['file_types'].get(ext, 0) + 1

    inventory['summary']['total_files'] = len(files)

    # Parse frontmatter from SKILL.md if exists
    skill_md = skill_path / 'SKILL.md'
    if skill_md.exists():
        try:
            with open(skill_md, 'r', encoding='utf-8') as f:
                content = f.read()
            inventory['frontmatter'] = parse_frontmatter(content)
        except Exception as e:
            inventory['frontmatter'] = {'error': str(e)}

    # Write output
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / 'inventory.json'
    else:
        # Default to audit_reports/<skill_name>/<timestamp>
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_path = Path('audit_reports') / skill_path.name / timestamp
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / 'inventory.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(inventory, f, indent=2, ensure_ascii=False)

    return inventory, str(output_file)

def main():
    # Parse arguments with --out-dir and --exclude support
    skill_ref = None
    output_dir = None
    excludes = None

    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--out-dir' and i + 1 < len(sys.argv):
            output_dir = sys.argv[i + 1]
            i += 2
        elif arg == '--exclude' and i + 1 < len(sys.argv):
            # Parse comma-separated excludes
            excludes = [e.strip() for e in sys.argv[i + 1].split(',')]
            i += 2
        elif arg == '--no-exclude':
            # Disable default exclusions
            excludes = []
            i += 1
        elif not arg.startswith('-'):
            skill_ref = arg
            i += 1
        else:
            i += 1

    if not skill_ref:
        print("Usage: python scan_skill.py <skill-path|skill-name> [--out-dir <output-dir>] [--exclude \"a,b,c\"] [--no-exclude]")
        print("Examples:")
        print("  python scan_skill.py review-skill")
        print("  python scan_skill.py /path/to/skill")
        print("  python scan_skill.py team --out-dir ./audit_reports")
        print("  python scan_skill.py team --exclude \"audit_reports,docs\"")
        print("  python scan_skill.py team --no-exclude  # Disable all exclusions")
        print(f"\nDefault excludes: {', '.join(DEFAULT_EXCLUDES)}")
        sys.exit(1)

    print(f"Searching for skill: {skill_ref}")

    skill_path = find_skill(skill_ref)
    if not skill_path:
        print(f"Error: Skill '{skill_ref}' not found")
        print("Searched in:")
        print("  - Project .claude/skills/")
        print(f"  - {get_home_dir()}/.claude/skills/")
        sys.exit(1)

    print(f"Found skill at: {skill_path}")

    try:
        inventory, output_file = scan_skill(skill_path, output_dir, excludes)
        print(f"\nScan complete!")
        print(f"Output: {output_file}")
        print(f"Total files: {inventory['summary']['total_files']}")
        print(f"Total size: {inventory['summary']['total_size']} bytes")
        print(f"Excludes applied: {len(inventory['excludes_used'])} ({', '.join(inventory['excludes_used'][:5])}{'...' if len(inventory['excludes_used']) > 5 else ''})")
    except Exception as e:
        print(f"Error during scan: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
