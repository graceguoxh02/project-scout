#!/usr/bin/env python3
"""GitHub repository search via REST API."""

import time
import os
import requests


GITHUB_API = "https://api.github.com/search/repositories"


def _get_headers():
    """Build request headers, with optional token for higher rate limits."""
    headers = {"Accept": "application/vnd.github.v3+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
    return headers


def _search_once(query: str, limit: int, headers: dict) -> list[dict]:
    """Execute a single GitHub search API call."""
    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": min(limit, 100),
    }
    try:
        resp = requests.get(GITHUB_API, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data.get("items", [])
    except requests.RequestException as e:
        print(f"  [GitHub] Search failed for '{query}': {e}")
        return []


def _parse_repo(item: dict) -> dict:
    """Extract key fields from a GitHub API repo item."""
    return {
        "name": item.get("full_name", ""),
        "description": (item.get("description") or "")[:200],
        "url": item.get("html_url", ""),
        "stars": item.get("stargazers_count", 0),
        "forks": item.get("forks_count", 0),
        "language": item.get("language") or "",
        "topics": item.get("topics", []),
        "last_updated": (item.get("updated_at") or "")[:10],
        "created_at": (item.get("created_at") or "")[:10],
        "license": (item.get("license") or {}).get("spdx_id", ""),
        "open_issues": item.get("open_issues_count", 0),
    }


def search_github(query: str, keywords: list[str], limit: int = 10) -> list[dict]:
    """
    Search GitHub for repositories matching the query and keywords.

    Args:
        query: Main search term (project description)
        keywords: List of specific keywords
        limit: Max results to return (after dedup)

    Returns:
        List of repo dicts, sorted by stars descending
    """
    headers = _get_headers()
    seen = set()
    results = []

    # Build search queries: the main query + each keyword
    search_terms = [query] + keywords
    # Also try combining first two keywords if we have multiple
    if len(keywords) >= 2:
        search_terms.append(f"{keywords[0]} {keywords[1]}")

    print(f"[GitHub] Searching {len(search_terms)} queries...")

    for i, term in enumerate(search_terms):
        if i > 0:
            time.sleep(1.5)  # Rate limit: stay well under 10 req/min

        items = _search_once(term, limit, headers)
        print(f"  Query '{term}': {len(items)} results")

        for item in items:
            full_name = item.get("full_name", "")
            if full_name not in seen:
                seen.add(full_name)
                results.append(_parse_repo(item))

    # Sort by stars and return top N
    results.sort(key=lambda x: x["stars"], reverse=True)
    results = results[:limit]

    print(f"[GitHub] Total unique repos after dedup: {len(results)}")
    return results
