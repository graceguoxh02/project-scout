#!/usr/bin/env python3
"""Report generation: Markdown + Excel."""

import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter


def _fmt_num(n: int) -> str:
    """Format number for display: 1234 -> '1.2k', 1234567 -> '1.2M'."""
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n / 1_000:.1f}k"
    return str(n)


def _truncate(s: str, max_len: int = 80) -> str:
    """Truncate string with ellipsis."""
    if len(s) <= max_len:
        return s
    return s[: max_len - 3] + "..."


# ─── Markdown Report ───


def _md_github(repos: list[dict]) -> str:
    """Generate GitHub section for Markdown report."""
    if not repos:
        return "## GitHub Repositories\n\nNo results found.\n"

    lines = ["## GitHub Repositories\n"]
    lines.append("| # | Repository | Stars | Language | Description | Last Updated |")
    lines.append("|---|-----------|-------|----------|-------------|--------------|")
    for i, r in enumerate(repos, 1):
        name = f"[{r['name']}]({r['url']})"
        desc = _truncate(r["description"], 60)
        lines.append(
            f"| {i} | {name} | {_fmt_num(r['stars'])} | {r['language']} | {desc} | {r['last_updated']} |"
        )
    return "\n".join(lines) + "\n"


def _md_hf_models(models: list[dict]) -> str:
    """Generate HuggingFace Models section."""
    if not models:
        return "## HuggingFace Models\n\nNo results found.\n"

    lines = ["## HuggingFace Models\n"]
    lines.append("| # | Model | Downloads | Likes | Pipeline | Last Updated |")
    lines.append("|---|-------|-----------|-------|----------|--------------|")
    for i, m in enumerate(models, 1):
        name = f"[{m['id']}]({m['url']})"
        lines.append(
            f"| {i} | {name} | {_fmt_num(m['downloads'])} | {m['likes']} | {m['pipeline_tag']} | {m['last_modified']} |"
        )
    return "\n".join(lines) + "\n"


def _md_hf_datasets(datasets: list[dict]) -> str:
    """Generate HuggingFace Datasets section."""
    if not datasets:
        return "## HuggingFace Datasets\n\nNo results found.\n"

    lines = ["## HuggingFace Datasets\n"]
    lines.append("| # | Dataset | Downloads | Likes | Last Updated |")
    lines.append("|---|---------|-----------|-------|--------------|")
    for i, d in enumerate(datasets, 1):
        name = f"[{d['id']}]({d['url']})"
        lines.append(
            f"| {i} | {name} | {_fmt_num(d['downloads'])} | {d['likes']} | {d['last_modified']} |"
        )
    return "\n".join(lines) + "\n"


def _md_hf_spaces(spaces: list[dict]) -> str:
    """Generate HuggingFace Spaces section."""
    if not spaces:
        return "## HuggingFace Spaces\n\nNo results found.\n"

    lines = ["## HuggingFace Spaces\n"]
    lines.append("| # | Space | Likes | SDK | Last Updated |")
    lines.append("|---|-------|-------|-----|--------------|")
    for i, s in enumerate(spaces, 1):
        name = f"[{s['id']}]({s['url']})"
        lines.append(
            f"| {i} | {name} | {s['likes']} | {s['sdk']} | {s['last_modified']} |"
        )
    return "\n".join(lines) + "\n"


def _generate_markdown(results: dict, query: str, keywords: list[str], output_dir: str) -> str:
    """Generate the full Markdown report."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    kw_str = ", ".join(keywords)

    # Summary counts
    gh_count = len(results.get("github", []))
    model_count = len(results.get("huggingface_models", []))
    dataset_count = len(results.get("huggingface_datasets", []))
    space_count = len(results.get("huggingface_spaces", []))

    md = f"""# Project Scout Report: {query}

> Generated: {now}
> Keywords: {kw_str}

## Summary

| Platform | Category | Results Found |
|----------|----------|---------------|
| GitHub | Repositories | {gh_count} |
| HuggingFace | Models | {model_count} |
| HuggingFace | Datasets | {dataset_count} |
| HuggingFace | Spaces | {space_count} |
| Product Hunt | Products | _See below (Claude WebSearch)_ |

---

{_md_github(results.get("github", []))}

---

{_md_hf_models(results.get("huggingface_models", []))}

---

{_md_hf_datasets(results.get("huggingface_datasets", []))}

---

{_md_hf_spaces(results.get("huggingface_spaces", []))}

---

## Product Hunt

> This section is populated by Claude using WebSearch after the script runs.
> Claude will search "site:producthunt.com {{keywords}}" and add results here.

| # | Product | Tagline | URL | Category |
|---|---------|---------|-----|----------|
| _待 Claude 补充_ | | | | |

---

## Next Steps

> Claude will provide analysis after reviewing the results above:
> - Market overview
> - Competitive landscape
> - Technology stack references
> - Differentiation suggestions
"""

    filepath = os.path.join(output_dir, "report.md")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(md)
    return filepath


# ─── Excel Report ───


HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
CELL_ALIGN = Alignment(vertical="top", wrap_text=True)
LINK_FONT = Font(color="0563C1", underline="single")


def _style_header(ws, col_count: int):
    """Apply header styling to the first row."""
    for col in range(1, col_count + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = HEADER_ALIGN


def _auto_width(ws, col_count: int, max_width: int = 40):
    """Auto-adjust column widths based on content."""
    for col in range(1, col_count + 1):
        max_len = 0
        for row in ws.iter_rows(min_col=col, max_col=col, values_only=False):
            for cell in row:
                val = str(cell.value or "")
                max_len = max(max_len, min(len(val), max_width))
        ws.column_dimensions[get_column_letter(col)].width = max_len + 3


def _write_summary(wb: Workbook, results: dict):
    """Write Summary sheet."""
    ws = wb.active
    ws.title = "Summary"
    headers = ["Platform", "Category", "Results Found"]
    ws.append(headers)
    ws.append(["GitHub", "Repositories", len(results.get("github", []))])
    ws.append(["HuggingFace", "Models", len(results.get("huggingface_models", []))])
    ws.append(["HuggingFace", "Datasets", len(results.get("huggingface_datasets", []))])
    ws.append(["HuggingFace", "Spaces", len(results.get("huggingface_spaces", []))])
    ws.append(["Product Hunt", "Products", "(Claude WebSearch)"])
    _style_header(ws, len(headers))
    _auto_width(ws, len(headers))


def _write_github(wb: Workbook, repos: list[dict]):
    """Write GitHub sheet."""
    ws = wb.create_sheet("GitHub")
    headers = ["#", "Name", "URL", "Stars", "Forks", "Language", "Topics", "Description", "License", "Last Updated", "Created"]
    ws.append(headers)
    for i, r in enumerate(repos, 1):
        ws.append([
            i, r["name"], r["url"], r["stars"], r["forks"],
            r["language"], ", ".join(r["topics"]), r["description"],
            r["license"], r["last_updated"], r["created_at"],
        ])
        # Make URL clickable
        ws.cell(row=i + 1, column=3).font = LINK_FONT
        ws.cell(row=i + 1, column=3).hyperlink = r["url"]
    _style_header(ws, len(headers))
    _auto_width(ws, len(headers))


def _write_hf_models(wb: Workbook, models: list[dict]):
    """Write HF Models sheet."""
    ws = wb.create_sheet("HF Models")
    headers = ["#", "Model ID", "URL", "Downloads", "Likes", "Pipeline", "Tags", "Last Modified"]
    ws.append(headers)
    for i, m in enumerate(models, 1):
        tags_str = ", ".join(m["tags"][:5]) if m["tags"] else ""
        ws.append([
            i, m["id"], m["url"], m["downloads"], m["likes"],
            m["pipeline_tag"], tags_str, m["last_modified"],
        ])
        ws.cell(row=i + 1, column=3).font = LINK_FONT
        ws.cell(row=i + 1, column=3).hyperlink = m["url"]
    _style_header(ws, len(headers))
    _auto_width(ws, len(headers))


def _write_hf_datasets(wb: Workbook, datasets: list[dict]):
    """Write HF Datasets sheet."""
    ws = wb.create_sheet("HF Datasets")
    headers = ["#", "Dataset ID", "URL", "Downloads", "Likes", "Tags", "Last Modified"]
    ws.append(headers)
    for i, d in enumerate(datasets, 1):
        tags_str = ", ".join(d["tags"][:5]) if d["tags"] else ""
        ws.append([
            i, d["id"], d["url"], d["downloads"], d["likes"],
            tags_str, d["last_modified"],
        ])
        ws.cell(row=i + 1, column=3).font = LINK_FONT
        ws.cell(row=i + 1, column=3).hyperlink = d["url"]
    _style_header(ws, len(headers))
    _auto_width(ws, len(headers))


def _write_hf_spaces(wb: Workbook, spaces: list[dict]):
    """Write HF Spaces sheet."""
    ws = wb.create_sheet("HF Spaces")
    headers = ["#", "Space ID", "URL", "Likes", "SDK", "Last Modified"]
    ws.append(headers)
    for i, s in enumerate(spaces, 1):
        ws.append([
            i, s["id"], s["url"], s["likes"], s["sdk"], s["last_modified"],
        ])
        ws.cell(row=i + 1, column=3).font = LINK_FONT
        ws.cell(row=i + 1, column=3).hyperlink = s["url"]
    _style_header(ws, len(headers))
    _auto_width(ws, len(headers))


def _write_product_hunt_template(wb: Workbook):
    """Write empty Product Hunt sheet as template."""
    ws = wb.create_sheet("Product Hunt")
    headers = ["#", "Product Name", "URL", "Tagline", "Upvotes", "Category", "Launch Date"]
    ws.append(headers)
    _style_header(ws, len(headers))
    _auto_width(ws, len(headers))


def _generate_excel(results: dict, output_dir: str) -> str:
    """Generate the Excel workbook."""
    wb = Workbook()
    _write_summary(wb, results)
    _write_github(wb, results.get("github", []))
    _write_hf_models(wb, results.get("huggingface_models", []))
    _write_hf_datasets(wb, results.get("huggingface_datasets", []))
    _write_hf_spaces(wb, results.get("huggingface_spaces", []))
    _write_product_hunt_template(wb)

    filepath = os.path.join(output_dir, "report.xlsx")
    wb.save(filepath)
    return filepath


# ─── Public API ───


def generate_report(results: dict, query: str, keywords: list[str], output_dir: str) -> dict:
    """
    Generate Markdown and Excel reports.

    Args:
        results: Dict with keys: github, huggingface_models, huggingface_datasets, huggingface_spaces
        query: Original search query
        keywords: List of keywords used
        output_dir: Directory to write reports to

    Returns:
        Dict with file paths: {"md": "...", "xlsx": "..."}
    """
    os.makedirs(output_dir, exist_ok=True)

    md_path = _generate_markdown(results, query, keywords, output_dir)
    xlsx_path = _generate_excel(results, output_dir)

    return {"md": md_path, "xlsx": xlsx_path}
