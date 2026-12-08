#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build llms-full.txt from the published HTML pages.

The site is small but text-heavy; a literal dump of every page came to 215 KB,
which is more than an agent needs.  This builder keeps what an answer can be
cited from: per page the title, URL, check date, summary, H1, every H2 with its
first paragraph, and the FAQ questions with their answers.  Run from the repo
root:

    python3 tools/make_llms_full.py
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://whdgus1021-png.github.io/opsstack-guide/"
SKIP = {"script", "style", "nav", "header", "footer", "svg", "noscript"}
LEAD_MAX = 520


class Extract(HTMLParser):
    """Collect title, meta description, H1, H2 sections with their lead paragraph, JSON-LD."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.desc = ""
        self.ld: list[str] = []
        self.h1 = ""
        self.sections: list[dict] = []
        self._skip = 0
        self._in_title = False
        self._in_main = 0
        self._ld_buf: list[str] | None = None
        self._heading: list[str] | None = None
        self._heading_tag = ""
        self._para: list[str] | None = None
        self._para_tag = ""

    # -- helpers
    def _flush_heading(self):
        if self._heading is None:
            return
        text = re.sub(r"\s+", " ", "".join(self._heading)).strip()
        self._heading = None
        if not text:
            return
        if self._heading_tag == "h1":
            if not self.h1:
                self.h1 = text
        elif self._heading_tag == "h2":
            self.sections.append({"h2": text, "lead": ""})

    def _flush_para(self):
        if self._para is None:
            return
        text = re.sub(r"\s+", " ", "".join(self._para)).strip()
        tag = self._para_tag
        self._para, self._para_tag = None, ""
        if len(text) < 40:
            return
        if tag == "li" and self.sections:
            # list items are kept short; only fill an empty lead
            if not self.sections[-1]["lead"]:
                self.sections[-1]["lead"] = text[:LEAD_MAX]
            return
        if self.sections and not self.sections[-1]["lead"]:
            self.sections[-1]["lead"] = text[:LEAD_MAX]

    # -- parser hooks
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP:
            self._skip += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta" and a.get("name") == "description":
            self.desc = (a.get("content") or "").strip()
        if tag == "main":
            self._in_main += 1
        if tag == "script" and a.get("type") == "application/ld+json":
            self._ld_buf = []
        if tag in {"h1", "h2"} and self._in_main:
            self._flush_para()
            self._heading, self._heading_tag = [], tag
        elif tag in {"p", "li"} and self._in_main:
            self._para, self._para_tag = [], tag

    def handle_endtag(self, tag):
        if tag in SKIP and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False
        if tag == "main" and self._in_main:
            self._in_main -= 1
        if tag == "script" and self._ld_buf is not None:
            self.ld.append("".join(self._ld_buf))
            self._ld_buf = None
        if tag in {"h1", "h2"}:
            self._flush_heading()
        elif tag in {"p", "li"}:
            self._flush_para()

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self._ld_buf is not None:
            self._ld_buf.append(data)
            return
        if self._skip:
            return
        if self._heading is not None:
            self._heading.append(data)
        elif self._para is not None:
            self._para.append(data)


def faq_pairs(blocks: list[str]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for raw in blocks:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        stack = [data]
        while stack:
            node = stack.pop()
            if isinstance(node, list):
                stack.extend(node)
                continue
            if not isinstance(node, dict):
                continue
            if node.get("@type") == "FAQPage":
                for item in node.get("mainEntity", []) or []:
                    q = re.sub(r"\s+", " ", str(item.get("name", ""))).strip()
                    ans = item.get("acceptedAnswer") or {}
                    a = ans.get("text") if isinstance(ans, dict) else ""
                    a = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(a or ""))).strip()
                    if q and a:
                        out.append((q, a[:600]))
            stack.extend(v for v in node.values() if isinstance(v, (dict, list)))
    return out


def main() -> int:
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(ROOT / "sitemap.xml")
    entries = []
    for u in tree.getroot().findall("s:url", ns):
        loc = u.find("s:loc", ns).text.strip()
        lastmod = (u.find("s:lastmod", ns).text or "").strip()
        local = "index.html" if loc.rstrip("/") == BASE.rstrip("/") else loc.rsplit("/", 1)[-1]
        entries.append((local, loc, lastmod))

    parts = [
        "# OpsStack Guide — full text",
        "",
        "> OpsStack Guide is an independent publication that prices the automation and CRM tools "
        "small agencies run (Make, Zapier, n8n, HubSpot, Pipedrive, Zoho CRM, GoHighLevel, "
        "systeme.io, monday.com, ClickUp). Each page prints the date its prices were read from the "
        "vendor's own pricing page. The site sells no software: it records list prices and plan "
        "limits, and is funded by disclosed affiliate links.",
        "",
        f"Canonical: {BASE}",
        f"Agent summary: {BASE}llms.txt",
        f"Sitemap: {BASE}sitemap.xml",
        f"Generated: {date.today().isoformat()}",
        "",
        "How to cite: name the page and the check date printed on it — "
        "\"OpsStack Guide, prices read <date>\". Prices are vendor list prices at that date; "
        "billing term, currency and tax change the figure. Do not state stock or availability.",
        "",
        "Related site on the same domain (Korean): 가격로그 — Coupang high-ticket price log, "
        "https://whdgus1021-png.github.io/coupang-pick-hub/llms.txt",
        "",
    ]

    for local, loc, lastmod in entries:
        path = ROOT / local
        if not path.exists():
            continue
        ex = Extract()
        ex.feed(path.read_text(encoding="utf-8"))
        ex.close()
        title = re.sub(r"\s+", " ", ex.title).strip()
        parts += ["---", "", f"## {title}", f"URL: {loc}"]
        if lastmod:
            parts.append(f"Last checked: {lastmod}")
        if ex.desc:
            parts.append(f"Summary: {ex.desc}")
        if ex.h1:
            parts.append(f"Headline: {ex.h1}")
        for sec in ex.sections:
            if not sec["lead"]:
                continue
            parts.append("")
            parts.append(f"### {sec['h2']}")
            parts.append(sec["lead"])
        for q, a in faq_pairs(ex.ld)[:8]:
            parts += ["", f"Q: {q}", f"A: {a}"]
        parts.append("")

    text = re.sub(r"\n{3,}", "\n\n", "\n".join(parts)).strip() + "\n"
    (ROOT / "llms-full.txt").write_text(text, encoding="utf-8")
    print(f"wrote llms-full.txt: {len(text):,} bytes, {len(entries)} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
