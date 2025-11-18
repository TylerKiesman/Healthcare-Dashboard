#!/usr/bin/env python3
"""Create a user in the database.

Usage (from project root):
  python backend/scripts/create_user.py --username admin --password secret

This script hashes the password with bcrypt and inserts into the `users` table.
"""
import os
import sys
import argparse
import asyncio

# Ensure package imports work
# When run in container, /app is the root; when run locally, use relative path
# scripts/create_user.py -> scripts/ -> . (backend root)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_ROOT = os.path.dirname(SCRIPT_DIR)
if BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)

from app.auth import create_user


def main():
    parser = argparse.ArgumentParser(description="Create a DB user for the Healthcare Dashboard")
    parser.add_argument("--username", required=True)
    parser.add_argument("--password", required=True)
    args = parser.parse_args()

    asyncio.run(create_user(args.username, args.password))
    print(f"Created user '{args.username}'")


if __name__ == "__main__":
    main()
