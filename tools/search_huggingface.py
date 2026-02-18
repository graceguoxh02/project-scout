#!/usr/bin/env python3
"""HuggingFace Hub search for models, datasets, and spaces."""

from huggingface_hub import HfApi


def _parse_model(model) -> dict:
    """Extract key fields from a HuggingFace model."""
    return {
        "id": model.id or "",
        "url": f"https://huggingface.co/{model.id}",
        "downloads": getattr(model, "downloads", 0) or 0,
        "likes": getattr(model, "likes", 0) or 0,
        "pipeline_tag": getattr(model, "pipeline_tag", "") or "",
        "last_modified": str(getattr(model, "last_modified", ""))[:10],
        "tags": getattr(model, "tags", []) or [],
    }


def _parse_dataset(dataset) -> dict:
    """Extract key fields from a HuggingFace dataset."""
    return {
        "id": dataset.id or "",
        "url": f"https://huggingface.co/datasets/{dataset.id}",
        "downloads": getattr(dataset, "downloads", 0) or 0,
        "likes": getattr(dataset, "likes", 0) or 0,
        "last_modified": str(getattr(dataset, "last_modified", ""))[:10],
        "tags": getattr(dataset, "tags", []) or [],
    }


def _parse_space(space) -> dict:
    """Extract key fields from a HuggingFace space."""
    return {
        "id": space.id or "",
        "url": f"https://huggingface.co/spaces/{space.id}",
        "likes": getattr(space, "likes", 0) or 0,
        "sdk": getattr(space, "sdk", "") or "",
        "last_modified": str(getattr(space, "last_modified", ""))[:10],
    }


def _search_models(api: HfApi, terms: list[str], limit: int) -> list[dict]:
    """Search models across multiple terms, deduplicate."""
    seen = set()
    results = []
    for term in terms:
        try:
            models = list(api.list_models(search=term, sort="downloads", limit=limit))
            print(f"  Models for '{term}': {len(models)} results")
            for m in models:
                if m.id not in seen:
                    seen.add(m.id)
                    results.append(_parse_model(m))
        except Exception as e:
            print(f"  [HuggingFace] Model search failed for '{term}': {e}")
    results.sort(key=lambda x: x["downloads"], reverse=True)
    return results[:limit]


def _search_datasets(api: HfApi, terms: list[str], limit: int) -> list[dict]:
    """Search datasets across multiple terms, deduplicate."""
    seen = set()
    results = []
    for term in terms:
        try:
            datasets = list(api.list_datasets(search=term, sort="downloads", limit=limit))
            print(f"  Datasets for '{term}': {len(datasets)} results")
            for d in datasets:
                if d.id not in seen:
                    seen.add(d.id)
                    results.append(_parse_dataset(d))
        except Exception as e:
            print(f"  [HuggingFace] Dataset search failed for '{term}': {e}")
    results.sort(key=lambda x: x["downloads"], reverse=True)
    return results[:limit]


def _search_spaces(api: HfApi, terms: list[str], limit: int) -> list[dict]:
    """Search spaces across multiple terms, deduplicate."""
    seen = set()
    results = []
    for term in terms:
        try:
            spaces = list(api.list_spaces(search=term, sort="likes", limit=limit))
            print(f"  Spaces for '{term}': {len(spaces)} results")
            for s in spaces:
                if s.id not in seen:
                    seen.add(s.id)
                    results.append(_parse_space(s))
        except Exception as e:
            print(f"  [HuggingFace] Space search failed for '{term}': {e}")
    results.sort(key=lambda x: x["likes"], reverse=True)
    return results[:limit]


def search_huggingface(query: str, keywords: list[str], limit: int = 10) -> dict:
    """
    Search HuggingFace for models, datasets, and spaces.

    Args:
        query: Main search term
        keywords: List of specific keywords
        limit: Max results per category

    Returns:
        Dict with keys: models, datasets, spaces (each a list of dicts)
    """
    api = HfApi()
    search_terms = [query] + keywords

    print(f"[HuggingFace] Searching {len(search_terms)} queries across models/datasets/spaces...")

    return {
        "models": _search_models(api, search_terms, limit),
        "datasets": _search_datasets(api, search_terms, limit),
        "spaces": _search_spaces(api, search_terms, limit),
    }
