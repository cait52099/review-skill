#!/usr/bin/env python3
"""
extract_agent_refs.py - Extract Agent References from Skill

Extracts agent names referenced in skill code for targeted verification.
Falls back to full agent health check if extraction fails.

Usage:
    python extract_agent_refs.py <skill-path>
    python extract_agent_refs.py <skill-path> --output refs.json

Output:
    JSON with referenced agent names
"""

import os
import sys
import re
import json
from pathlib import Path
from datetime import datetime


# Patterns to find agent references
AGENT_PATTERNS = [
    r'subagent_type[:\s]*["\']?([a-zA-Z0-9_-]+)["\']?',  # subagent_type: xxx
    r'/([a-zA-Z0-9_-]+):',  # /xxx: pattern
    r'oh-my-claudecode:([a-zA-Z0-9_-]+)',  # oh-my-claudecode:xxx
    r'rt-([a-z]+)',  # rt-tech, rt-market, etc.
    r'Task\(subagent_type=["\']([^"\']+)["\']',  # Task(subagent_type="xxx")
]

# Common agent types to include in fallback
COMMON_AGENTS = [
    'executor', 'explorer', 'planner', 'analyst', 'architect',
    'critic', 'debugger', 'build-fixer', 'designer', 'writer',
    'test-engineer', 'verifier', 'security-reviewer', 'code-reviewer',
    'rt-tech', 'rt-market', 'rt-competition', 'rt-risk', 'rt-delivery',
    'deep-executor', 'quality-reviewer'
]


def extract_agent_names_from_file(filepath):
    """Extract agent names from a single file."""
    agent_names = set()

    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        for pattern in AGENT_PATTERNS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            agent_names.update(matches)
    except Exception as e:
        print(f"[WARN] Could not read {filepath}: {e}")

    return agent_names


def extract_agent_refs(skill_path):
    """Extract all agent references from a skill directory.

    Args:
        skill_path: Path to skill directory

    Returns:
        dict: {
            'skill_name': str,
            'skill_path': str,
            'extraction_time': str,
            'referenced_agents': list,
            'extraction_method': 'pattern_matching' | 'fallback',
            'total_count': int
        }
    """
    skill_path = Path(skill_path)

    if not skill_path.exists():
        return {
            'status': 'FAIL',
            'reason': f'Skill path does not exist: {skill_path}'
        }

    # Find all markdown and code files to scan
    files_to_scan = []
    for root, dirs, files in os.walk(skill_path):
        # Skip hidden directories and common exclusions
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'audit_reports']]
        for filename in files:
            if filename.endswith(('.md', '.py', '.js', '.ts')) and not filename.startswith('.'):
                files_to_scan.append(Path(root) / filename)

    # Extract agent names
    all_agents = set()
    for filepath in files_to_scan:
        agents = extract_agent_names_from_file(filepath)
        all_agents.update(agents)

    # Clean up agent names (remove duplicates, empty, etc.)
    referenced_agents = sorted([a for a in all_agents if a and len(a) > 1])

    # Determine if we need fallback
    extraction_method = 'pattern_matching'
    if len(referenced_agents) == 0:
        print("[WARN] No agent references found via pattern matching. Using fallback.")
        referenced_agents = COMMON_AGENTS.copy()
        extraction_method = 'fallback'

    result = {
        'skill_name': skill_path.name,
        'skill_path': str(skill_path.resolve()),
        'extraction_time': datetime.now().isoformat(),
        'referenced_agents': referenced_agents,
        'extraction_method': extraction_method,
        'files_scanned': len(files_to_scan),
        'total_count': len(referenced_agents)
    }

    return result


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description='Extract agent references from skill'
    )
    parser.add_argument(
        'skill_path',
        help='Path to skill directory'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output JSON file path'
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

    result = extract_agent_refs(args.skill_path)

    # Output
    if args.json or args.output:
        output_json = json.dumps(result, indent=2, ensure_ascii=False)
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(output_json)
            print(f"Output written to: {args.output}")
        if args.json:
            print(output_json)
    else:
        print(f"Skill: {result.get('skill_name', 'N/A')}")
        print(f"Method: {result.get('extraction_method', 'N/A')}")
        print(f"Files scanned: {result.get('files_scanned', 0)}")
        print(f"Agents found: {result.get('total_count', 0)}")
        print(f"\nReferenced agents:")
        for agent in result.get('referenced_agents', []):
            print(f"  - {agent}")


if __name__ == '__main__':
    sys.exit(main())
