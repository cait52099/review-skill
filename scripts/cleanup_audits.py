#!/usr/bin/env python3
"""
cleanup_audits.py - Clean up old audit reports

Usage:
    python cleanup_audits.py --retain-days 7          # Dry-run (default)
    python cleanup_audits.py --retain-days 7 --yes  # Actually delete
    python cleanup_audits.py --retain-days 30 --yes # Keep last 30 days

Parameters:
    --retain-days N  : Keep audits from the last N days (default: 7)
    --dry-run        : Show what would be deleted without deleting (default)
    --yes, -y        : Actually perform the deletion
    --audit-dir PATH : Base audit directory (default: ./audit_reports)
"""

import argparse
import os
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description='Clean up old audit reports'
    )
    parser.add_argument(
        '--retain-days',
        type=int,
        default=7,
        help='Number of days to retain (default: 7)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        help='Show what would be deleted without deleting (default)'
    )
    parser.add_argument(
        '--yes', '-y',
        action='store_false',
        dest='dry_run',
        help='Actually perform the deletion'
    )
    parser.add_argument(
        '--audit-dir',
        type=str,
        default='./audit_reports',
        help='Base audit directory (default: ./audit_reports)'
    )
    return parser.parse_args()


def get_directory_age_days(dir_path: Path) -> int:
    """Get age of directory in days based on mtime."""
    if not dir_path.exists():
        return -1
    mtime = datetime.fromtimestamp(dir_path.stat().st_mtime)
    age = datetime.now() - mtime
    return age.days


def find_old_audits(audit_dir: Path, retain_days: int):
    """Find audit directories older than retain_days."""
    old_dirs = []

    if not audit_dir.exists():
        print(f"[!] Directory does not exist: {audit_dir}")
        return old_dirs

    for skill_dir in audit_dir.iterdir():
        if not skill_dir.is_dir():
            continue

        for audit_subdir in skill_dir.iterdir():
            if not audit_subdir.is_dir():
                continue

            age = get_directory_age_days(audit_subdir)
            if age >= retain_days:
                old_dirs.append((audit_subdir, age))

    return sorted(old_dirs, key=lambda x: x[1], reverse=True)


def main():
    args = parse_args()
    audit_dir = Path(args.audit_dir).resolve()

    print(f"[i] Audit directory: {audit_dir}")
    print(f"[i] Retain days: {args.retain_days}")
    print(f"[i] Mode: {'DRY-RUN' if args.dry_run else 'LIVE'}")
    print()

    old_audits = find_old_audits(audit_dir, args.retain_days)

    if not old_audits:
        print("[+] No old audits found")
        return 0

    print(f"[i] Found {len(old_audits)} audit(s) to clean up:")
    print("-" * 60)

    total_size = 0
    for audit_path, age in old_audits:
        size = sum(f.stat().st_size for f in audit_path.rglob('*') if f.is_file())
        total_size += size
        size_mb = size / (1024 * 1024)
        print(f"  {audit_path.name} (age: {age} days, size: {size_mb:.2f} MB)")

    print("-" * 60)
    print(f"Total: {len(old_audits)} directory(ies), {total_size / (1024*1024):.2f} MB")
    print()

    if args.dry_run:
        print("[!] This is a DRY-RUN. Use --yes to actually delete.")
        print("[i] To delete these old audits, run:")
        print(f"    python cleanup_audits.py --retain-days {args.retain_days} --yes")
        return 0

    # Actually delete
    confirm = input(f"[?] Delete {len(old_audits)} old audit(s)? (y/N): ")
    if confirm.lower() != 'y':
        print("[!] Cancelled")
        return 1

    deleted_count = 0
    for audit_path, age in old_audits:
        try:
            shutil.rmtree(audit_path)
            print(f"[+] Deleted: {audit_path.name}")
            deleted_count += 1
        except Exception as e:
            print(f"[-] Failed to delete {audit_path.name}: {e}")

    print()
    print(f"[+] Done: {deleted_count}/{len(old_audits)} audit(s) deleted")
    return 0


if __name__ == '__main__':
    sys.exit(main())
