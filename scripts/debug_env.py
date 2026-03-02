#!/usr/bin/env python3
"""
debug_env.py - Environment Debugger for review-skill

Captures environment details for diagnosing team vs non-team execution differences:
- Current working directory (cwd)
- Python executable path
- Command line arguments (argv)
- PATH environment variable (truncated)
- Environment variables snapshot

Usage:
    python debug_env.py [output-file]

Examples:
    python debug_env.py
    python debug_env.py ./preflight_env.json
"""

import os
import sys
import json
import platform
from datetime import datetime
from pathlib import Path


def get_env_info():
    """
    Capture comprehensive environment information for debugging.
    """
    info = {
        'capture_time': datetime.now().isoformat(),
        'platform': {
            'system': platform.system(),
            'release': platform.release(),
            'version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor(),
        },
        'python': {
            'executable': sys.executable,
            'version': sys.version,
            'version_info': {
                'major': sys.version_info.major,
                'minor': sys.version_info.minor,
                'micro': sys.version_info.micro,
            },
            'prefix': sys.prefix,
            'exec_prefix': sys.exec_prefix,
        },
        'cwd': os.getcwd(),
        'argv': sys.argv,
        'path': sys.path.copy(),
    }

    # PATH variable (truncated for readability)
    path_env = os.environ.get('PATH', '')
    # Split and truncate to first 20 entries for readability
    path_entries = path_env.split(os.pathsep)
    info['PATH'] = {
        'full': path_env,
        'entries': path_entries[:20],
        'entry_count': len(path_entries),
        'truncated': len(path_entries) > 20
    }

    # Other relevant environment variables
    env_keys = [
        'USER', 'USERNAME', 'HOME', 'USERPROFILE',
        'VIRTUAL_ENV', 'CONDA_DEFAULT_ENV',
        'PYTHONPATH', 'PYTHONHOME',
        'TEAM', 'CLAUDE_API_KEY', 'ANTHROPIC_API_KEY'
    ]

    info['env_vars'] = {}
    for key in env_keys:
        if key in os.environ:
            info['env_vars'][key] = os.environ[key]

    # Add working directory contents for context
    try:
        cwd_contents = os.listdir('.')
        info['cwd_contents'] = cwd_contents[:20]  # First 20 items
        info['cwd_contents_truncated'] = len(cwd_contents) > 20
    except Exception as e:
        info['cwd_contents_error'] = str(e)

    # Platform-specific details
    if platform.system() == 'Windows':
        info['windows'] = {
            'COMSPEC': os.environ.get('COMSPEC'),
            'SYSTEMROOT': os.environ.get('SYSTEMROOT'),
            'PATHEXT': os.environ.get('PATHEXT'),
        }

    return info


def main():
    output_file = sys.argv[1] if len(sys.argv) > 1 else None

    info = get_env_info()

    # Print to stdout for immediate visibility
    print("=" * 60)
    print("Environment Debug Info")
    print("=" * 60)
    print(f"Time: {info['capture_time']}")
    print(f"Platform: {info['platform']['system']} {info['platform']['release']}")
    print(f"Python: {info['python']['executable']}")
    print(f"Python version: {info['python']['version']}")
    print(f"CWD: {info['cwd']}")
    print(f"argv: {info['argv']}")
    print(f"PATH entries: {info['PATH']['entry_count']}")
    print(f"PATH first 5: {info['PATH']['entries'][:5]}")
    print("=" * 60)

    # Write to file if specified
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(info, f, indent=2, ensure_ascii=False)

        print(f"\nOutput written to: {output_path}")

    # Also output JSON to stdout for piping
    print("\n--- JSON OUTPUT ---")
    print(json.dumps(info, indent=2, ensure_ascii=False))

    return info


if __name__ == '__main__':
    main()
