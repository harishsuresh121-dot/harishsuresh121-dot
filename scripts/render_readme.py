#!/usr/bin/env python3
"""Rotate only the marked project section of the profile README.

Edit profile/projects.json to change the featured project facts and links.
All other README sections are preserved. The studio SVG is the layout clock,
so the Markdown and graphic always agree even when a run crosses an hour.
"""
import argparse
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- PROFILE:PROJECTS:START -->"
END = "<!-- PROFILE:PROJECTS:END -->"
LAYOUTS = (
    "PIXEL STUDIO", "MISSION CONTROL", "TERMINAL", "BENTO", "BLUEPRINT",
    "EDITORIAL", "ORBITAL", "RETRO ARCADE",
)

def load_projects():
    rows = json.loads((ROOT / "profile/projects.json").read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty featured project list")
    for p in rows:
        for field in ("name", "category", "summary", "url"):
            if not isinstance(p.get(field), str) or not p[field].strip():
                raise ValueError(f"Missing project {field}")
        if not p["url"].startswith("https://"):
            raise ValueError("Project links must use HTTPS")
        for label, url in p["links"]:
            if not label or not url.startswith("https://"):
                raise ValueError("Evidence links must include a label and HTTPS URL")
    return rows

def link(label, url):
    return f"[{label}]({url})"

def html_link(label, url):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'

def render_section(layout, projects):
    def title(p):
        return link(p["name"], p["url"])
    def evidence(p):
        return " · ".join(link(label, url) for label, url in p["links"])
    def cell(p):
        links = " · ".join(html_link(label, url) for label, url in p["links"])
        return (
            '<td width="50%" valign="top">'
            f'<sub>{escape(p["category"].upper())}</sub><br>'
            f'<strong>{html_link(p["name"], p["url"])}</strong><br><br>'
            f'{escape(p["summary"])}<br><br>{links}</td>'
        )

    if layout == "PIXEL STUDIO":
        content = "\n".join(
            f"- **{title(p)}** — {p['category']}\n"
            f"  - {p['summary']}\n  - {evidence(p)}"
            for p in projects
        )
    elif layout == "MISSION CONTROL":
        content = "| Project | Engineering focus | Evidence |\n| :-- | :-- | :-- |\n"
        content += "\n".join(
            f"| {title(p)} | {p['summary']} | {evidence(p)} |" for p in projects
        )
    elif layout == "TERMINAL":
        content = "\n\n".join(
            f"> **{i:02d} / {title(p)}** · {p['category']}\n>\n"
            f"> {p['summary']}\n>\n> {evidence(p)}"
            for i, p in enumerate(projects, 1)
        )
    elif layout == "BENTO":
        cells = [cell(p) for p in projects]
        if len(cells) % 2:
            cells.append('<td width="50%"></td>')
        content = '<table>\n' + '\n'.join(
            '<tr>' + ''.join(cells[i:i+2]) + '</tr>' for i in range(0, len(cells), 2)
        ) + '\n</table>'
    elif layout == "BLUEPRINT":
        content = "\n\n".join(
            f"### {i:02d} · {title(p)}\n\n"
            f"**Scope:** {p['category']}  \n"
            f"**Implementation:** {p['summary']}  \n"
            f"**Explore:** {evidence(p)}"
            for i, p in enumerate(projects, 1)
        )
    elif layout == "EDITORIAL":
        lead, *rest = projects
        content = (
            f"### In focus: {title(lead)}\n\n{lead['summary']}\n\n"
            f"{evidence(lead)}\n\n### More selected work\n\n"
            + "\n".join(f"- **{title(p)}** — {p['summary']} {evidence(p)}" for p in rest)
        )
    elif layout == "ORBITAL":
        content = '<dl>\n' + '\n'.join(
            f'<dt>{html_link(p["name"],p["url"])} · {escape(p["category"])}</dt>'
            f'<dd>{escape(p["summary"])}<br>'
            + ' · '.join(html_link(label,url) for label,url in p["links"])
            + '</dd>' for p in projects
        ) + '\n</dl>'
    elif layout == "RETRO ARCADE":
        content = "\n\n".join(
            f"**{i:02d} / {p['category'].upper()}**  \n"
            f"**{title(p)}**  \n{p['summary']}  \n"
            f"{evidence(p)}"
            for i, p in enumerate(projects, 1)
        )
    else:
        raise ValueError(f"Unknown studio layout: {layout}")
    return f"## Featured work\n\n<sub>Studio view: {layout.title()} · Rotating hourly</sub>\n\n{content}"

def replace_section(readme, layout, projects):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("Missing or duplicate project section markers; refusing to overwrite README")
    before, remainder = readme.split(START, 1)
    if END in before or END not in remainder:
        raise ValueError("Project section markers are reversed")
    _, after = remainder.split(END, 1)
    return (
        before + START + "\n"
        "<!-- Generated from profile/projects.json; edit that file to update featured work. -->\n\n"
        + render_section(layout, projects) + "\n\n" + END + after
    )

def check(readme, projects):
    original_before, rest = readme.split(START, 1)
    _, original_after = rest.split(END, 1)
    variants = set()
    for layout in LAYOUTS:
        rendered = replace_section(readme, layout, projects)
        before, rest = rendered.split(START, 1)
        section, after = rest.split(END, 1)
        assert before == original_before and after == original_after
        assert rendered == replace_section(rendered, layout, projects)
        for p in projects:
            assert p["name"] in section
            assert p["url"] in section
            assert p["summary"] in section or escape(p["summary"]) in section
            for label, url in p["links"]:
                assert url in section and label in section
        variants.add(section)
    assert len(variants) == len(LAYOUTS)
    for invalid in (readme.replace(START, ""), readme.replace(END, ""), START + readme):
        try:
            replace_section(invalid, LAYOUTS[0], projects)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid marker placement accepted")
    print(f"All {len(variants)} README layouts passed: facts, links, preservation and repeatability.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Validate all layouts without writing")
    args = parser.parse_args()
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    projects = load_projects()
    if args.check:
        check(readme, projects)
        return
    layout = ET.parse(ROOT / "assets/studio.svg").getroot().get("data-layout")
    if layout not in LAYOUTS:
        raise ValueError("Unknown or missing SVG layout; README unchanged")
    result = replace_section(readme, layout, projects)
    readme_path.write_text(result, encoding="utf-8")

if __name__ == "__main__":
    main()
