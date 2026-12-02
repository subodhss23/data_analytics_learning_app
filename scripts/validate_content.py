#!/usr/bin/env python3
"""Validate and publish the curriculum.

This is a thin wrapper around the build pipeline. The build is the validation:
it executes every SQL and pandas solution, compares the results, checks that
starters do not already pass, and fails before publishing invalid content.
"""

from build_content import build


if __name__ == "__main__":
    build()
    print("Content is valid. Published content/curriculum.json and the app bundle.")
