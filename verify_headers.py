#!/usr/bin/env python3
"""
Verify that two C header files are functionally identical.
"""

import re
import sys


FIELD_REGEX = re.compile(r'\.(\w+)\s*=\s*"([^"]*)"', re.DOTALL)


def extract_struct_data(header_text: str) -> dict[str, str]:
    """Return dict of .field = "value" pairs found anywhere in the header."""
    return {name: val for name, val in FIELD_REGEX.findall(header_text)}


def compare_headers(h1: str, h2: str) -> bool:
    d1, d2 = map(extract_struct_data, (h1, h2))

    if not d1 or not d2:
        print("Error: Could not find any struct data in one or both headers")
        return False

    all_fields = sorted(set(d1) | set(d2))
    print(f"Comparing {len(all_fields)} fields...")

    for f in all_fields:
        v1, v2 = d1.get(f, ""), d2.get(f, "")
        if v1 != v2:
            print(
                f"❌ Field '{f}' differs:\n   {file1}: '{v1}'\n   {file2}: '{v2}'")
            return False
        print(f"✅ Field '{f}': '{v1}'")

    print("\n🎉 All fields match! Headers are functionally identical.")
    return True


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 verify_headers.py <header1> <header2>")
        sys.exit(1)

    file1, file2 = sys.argv[1:3]
    print(f"Comparing {file1} and {file2}...")

    try:
        with open(file1) as f1, open(file2) as f2:
            ok = compare_headers(f1.read(), f2.read())
            sys.exit(0 if ok else 1)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
