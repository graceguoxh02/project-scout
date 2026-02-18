#!/usr/bin/env python3
"""
Project Scout - Research similar projects across open-source platforms.

Usage:
    python scout.py --query "PDF extraction tool" --keywords "pdf parser,document AI,OCR" --limit 10
"""

import os
import sys
import re
import argparse
from datetime import datetime

# Setup paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")

sys.path.insert(0, SCRIPT_DIR)

from search_github import search_github
from search_huggingface import search_huggingface
from report import generate_report


def sanitize_name(name: str) -> str:
    """Convert a query string to a safe directory name."""
    # Replace non-alphanumeric (and non-Chinese) chars with underscores
    safe = re.sub(r'[^\w\u4e00-\u9fff]+', '_', name).strip('_')
    return safe[:40]


def main():
    parser = argparse.ArgumentParser(
        description="Research similar projects across GitHub and HuggingFace"
    )
    parser.add_argument("--query", required=True, help="Project description or main search term")
    parser.add_argument("--keywords", required=True, help="Comma-separated search keywords")
    parser.add_argument("--limit", type=int, default=10, help="Max results per platform (default: 10)")
    parser.add_argument("--github-only", action="store_true", help="Only search GitHub")
    parser.add_argument("--hf-only", action="store_true", help="Only search HuggingFace")

    args = parser.parse_args()
    keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]

    print(f"\n{'=' * 60}")
    print(f"Project Scout - Open Source Research Tool")
    print(f"{'=' * 60}")
    print(f"Query: {args.query}")
    print(f"Keywords: {', '.join(keywords)}")
    print(f"Limit: {args.limit} per platform")
    print(f"{'=' * 60}\n")

    results = {
        "github": [],
        "huggingface_models": [],
        "huggingface_datasets": [],
        "huggingface_spaces": [],
    }

    # Search GitHub
    if not args.hf_only:
        print("─── GitHub Search ───\n")
        results["github"] = search_github(args.query, keywords, args.limit)
        print()

    # Search HuggingFace
    if not args.github_only:
        print("─── HuggingFace Search ───\n")
        hf = search_huggingface(args.query, keywords, args.limit)
        results["huggingface_models"] = hf["models"]
        results["huggingface_datasets"] = hf["datasets"]
        results["huggingface_spaces"] = hf["spaces"]
        print()

    # Generate report
    print("─── Generating Report ───\n")
    timestamp = datetime.now().strftime("%Y-%m-%d")
    dir_name = f"{timestamp}_{sanitize_name(args.query)}"
    output_dir = os.path.join(REPORTS_DIR, dir_name)

    paths = generate_report(results, args.query, keywords, output_dir)

    # Summary
    total = (
        len(results["github"])
        + len(results["huggingface_models"])
        + len(results["huggingface_datasets"])
        + len(results["huggingface_spaces"])
    )

    print(f"\n{'=' * 60}")
    print(f"Research complete! Found {total} results across platforms.")
    print(f"{'=' * 60}")
    print(f"  GitHub repos:      {len(results['github'])}")
    print(f"  HF Models:         {len(results['huggingface_models'])}")
    print(f"  HF Datasets:       {len(results['huggingface_datasets'])}")
    print(f"  HF Spaces:         {len(results['huggingface_spaces'])}")
    print(f"{'─' * 60}")
    print(f"  Output directory:  {output_dir}")
    print(f"  Markdown report:   {paths['md']}")
    print(f"  Excel report:      {paths['xlsx']}")
    print(f"{'=' * 60}")
    print(f"\nNote: Product Hunt results should be added by Claude via WebSearch.")


if __name__ == "__main__":
    main()
