#!/usr/bin/env python3
"""مزامنة sitemap.xml مع feed.xml في موقع أصداء المغرب.

الاستخدام:
    python3 tools/sync_sitemap.py            # فحص فقط، يطبع الفروق
    python3 tools/sync_sitemap.py --write     # إعادة كتابة sitemap.xml

القاعدة: كل مقال في feed.xml يجب أن يكون في sitemap.xml، والعكس. الصفحات
الثابتة المعلنة في PAGES تُضاف دائماً. لا يحذف السكربت شيئاً من المقالات:
إن وجد رابطاً في الخريطة وليس في التلقيم يبلّغ عنه ولا يحذفه إلا مع --write.
"""

import re
import sys
import datetime
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://asdaaalmaghrib.github.io"

PAGES = [
    "/",
    "/about.html",
    "/sections/siyasat.html",
    "/sections/iqtisad.html",
    "/sections/muassasat.html",
    "/sections/jihat.html",
    "/sections/muhit.html",
    "/methodology.html",
    "/contribute.html",
    "/data/",
]


def feed_urls():
    text = (ROOT / "feed.xml").read_text(encoding="utf-8")
    urls = []
    for item in re.findall(r"<item>(.*?)</item>", text, re.S):
        m = re.search(r"<link>\s*([^<\s]+)\s*</link>", item)
        if m:
            urls.append(m.group(1).strip())
    return urls


def sitemap_entries():
    path = ROOT / "sitemap.xml"
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    out = {}
    for block in re.findall(r"<url>(.*?)</url>", text, re.S):
        loc = re.search(r"<loc>\s*([^<\s]+)\s*</loc>", block)
        mod = re.search(r"<lastmod>\s*([^<\s]+)\s*</lastmod>", block)
        if loc:
            out[loc.group(1).strip()] = mod.group(1).strip() if mod else None
    return out


def main():
    write = "--write" in sys.argv[1:]
    today = datetime.date.today().isoformat()
    feed = feed_urls()
    current = sitemap_entries()

    ordered = []
    for url in feed:
        if url not in ordered:
            ordered.append(url)
    for page in PAGES:
        url = BASE + page
        if url not in ordered:
            ordered.append(url)

    missing = [u for u in ordered if u not in current]
    extra = [u for u in current if u not in ordered]

    print(f"feed: {len(feed)} رابط مقال، sitemap: {len(current)} رابطاً")
    print(f"ناقص في الخريطة: {len(missing)}")
    for u in missing:
        print("  +", u)
    print(f"زائد في الخريطة: {len(extra)}")
    for u in extra:
        print("  -", u)

    if not write:
        return 0 if not missing and not extra else 1

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in ordered:
        lastmod = current.get(url) or today
        lines.append(f"<url><loc>{url}</loc><lastmod>{lastmod}</lastmod></url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("تمت إعادة كتابة sitemap.xml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
