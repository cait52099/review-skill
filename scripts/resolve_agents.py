#!/usr/bin/env python3
"""
resolve_agents.py - Resolve Agent Locations

Searches for agent .md files in standard locations:
- Project .claude/agents
- User ~/.claude/agents (or %USERPROFILE%\.claude\agents on Windows)

Returns name->path mapping and identifies conflicts.

Usage:
    python resolve_agents.py
    python resolve_agents.py --project /path/to/project
    python resolve_agents.py --output agents.json

Output:
    JSON with agent name -> path mapping and conflicts
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime


def get_user_claude_dir():
    """Get user-level Claude config directory."""
    if sys.platform == 'win32':
        # Windows: %USERPROFILE%\.claude
        userprofile = os.environ.get('USERPROFILE', str(Path.home()))
        return Path(userprofile) / '.claude'
    else:
        # Unix-like: ~/.claude
        return Path.home() / '.claude'


def find_agent_files_in_dir(agents_dir):
    """Find all .md agent files in a directory.

    Args:
        agents_dir: Path to agents directory

    Returns:
        dict: name -> path mapping
    """
    agents_dir = Path(agents_dir)
    agents = {}

    if not agents_dir.exists():
        return agents

    # Recursively find all .md files
    for root, dirs, files in os.walk(agents_dir):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for filename in files:
            if filename.endswith('.md') and not filename.startswith('.'):
                filepath = Path(root) / filename
                # Extract agent name from filename (without .md)
                agent_name = filename[:-3]
                agents[agent_name] = str(filepath.resolve())

    return agents


def find_all_agents(project_path=None):
    """Find all agents in standard locations.

    Args:
        project_path: Optional project path to check first

    Returns:
        dict: {
            'agents': {name: path},
            'locations': [location_info],
            'conflicts': [{name, paths}]
        }
    """
    agents = {}
    locations = []

    # 1. Check project .claude/agents first (highest priority)
    if project_path:
        project_agents_dir = Path(project_path) / '.claude' / 'agents'
        if project_agents_dir.exists():
            project_agents = find_agent_files_in_dir(project_agents_dir)
            agents.update(project_agents)
            locations.append({
                'location': str(project_agents_dir),
                'type': 'project',
                'count': len(project_agents)
            })

    # 2. Check user ~/.claude/agents
    user_agents_dir = get_user_claude_dir() / 'agents'
    if user_agents_dir.exists():
        user_agents = find_agent_files_in_dir(user_agents_dir)
        # Check for conflicts
        for name, path in user_agents.items():
            if name in agents:
                # Conflict - same agent in project and user
                pass
            agents[name] = path
        locations.append({
            'location': str(user_agents_dir),
            'type': 'user',
            'count': len(user_agents)
        })

    # 3. Find conflicts (same name in multiple locations)
    # This is implicit - if a name appears in multiple locations, it's a conflict
    name_to_locations = {}
    for name, path in agents.items():
        if name not in name_to_locations:
            name_to_locations[name] = []
        name_to_locations[name].append(path)

    conflicts = []
    for name, paths in name_to_locations.items():
        if len(paths) > 1:
            conflicts.append({
                'name': name,
                'paths': paths,
                'message': f"Agent '{name}' found in {len(paths)} locations"
            })

    return {
        'agents': agents,
        'locations': locations,
        'conflicts': conflicts,
        'total_count': len(agents),
        'conflict_count': len(conflicts)
    }


def resolve_agents(project_path=None, output_file=None):
    """Resolve all available agents.

    Args:
        project_path: Optional project path
        output_file: Optional output file path

    Returns:
        dict: Resolution result
    """
    result = find_all_agents(project_path)
    result['scan_time'] = datetime.now().isoformat()

    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"Output written to: {output_file}")

    return result


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description='Resolve agent locations from standard directories'
    )
    parser.add_argument(
        '--project', '-p',
        help='Project path to check first'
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

    result = resolve_agents(args.project, args.output)

    # Output
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Scan time: {result.get('scan_time', 'N/A')}")
        print(f"Total agents: {result.get('total_count', 0)}")
        print(f"Conflicts: {result.get('conflict_count', 0)}")

        print(f"\nLocations:")
        for loc in result.get('locations', []):
            print(f"  - {loc['location']} ({loc['type']}, {loc['count']} agents)")

        if result.get('conflicts'):
            print(f"\nConflicts detected:")
            for conflict in result['conflicts']:
                print(f"  - {conflict['message']}")
                for path in conflict['paths']:
                    print(f"      {path}")

        print(f"\nAgents:")
        for name, path in sorted(result.get('agents', {}).items()):
            print(f"  - {name}: {path}")


if __name__ == '__main__':
    main()
