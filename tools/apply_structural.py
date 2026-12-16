#!/usr/bin/env python3
"""تمريرة بنيوية على الموقع: شارة نوع المادة في كل مقال، وروابط الأرشيف
والبحث في التذييل، وتصحيح روابط الأقسام الناقصة الامتداد.

يعمل على articles/*.html والصفحات الجذرية. idempotent: تشغيله مرتين لا يضاعف شيئاً.
"""
import re
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT / 'articles'
SLUGS = ('siyasat', 'iqtisad', 'muassasat', 'jihat', 'muhit')
BADGES = ('خبر', 'تحليل', 'بيانات', 'تقرير')
BADGE_STYLE = ('display:inline-block;background:#14283C;color:#fff;font-size:.72rem;'
               'padding:2px 9px;border-radius:10px;margin:0 0 10px')
FOOT_ART = ('<a href="../archive/2026-11.html">أرشيف نونبر 2026</a>'
            '<a href="../archive/2026-12.html">أرشيف دجنبر 2026</a>'
            '<a href="../search.html">البحث</a>')
FOOT_ROOT = ('<a href="archive/2026-11.html">أرشيف نونبر 2026</a>'
             '<a href="archive/2026-12.html">أرشيف دجنبر 2026</a>'
             '<a href="search.html">البحث</a>')


def article_type(text):
    head = re.sub(r'<[^>]+>', ' ', text[:5000])
    for words, label in ((('تقرير',), 'تقرير'),
                         (('بيانات', 'أرقام', 'معطيات'), 'بيانات'),
                         (('تحليل', 'تدقيق', 'تحقق', 'شهادة ميدانية'), 'تحليل')):
        if any(w in head for w in words):
            return label
    return 'خبر'


def fix_section_links(t):
    for s in SLUGS:
        t = t.replace('href="../sections/%s"' % s, 'href="../sections/%s.html"' % s)
    return t


def add_badge(t):
    if 'class="badge-type"' in t:
        return t
    m = re.search(r'<h1 class="article-title">', t)
    if not m:
        return t
    badge = '<p class="article-type"><span class="badge-type" style="%s">%s</span></p>\n' % (BADGE_STYLE, article_type(t))
    return t[:m.start()] + badge + t[m.start():]


def add_footer(t, art=True):
    foot = FOOT_ART if art else FOOT_ROOT
    if 'archive/2026-12.html' in t:
        return t
    anchor = ('<a href="../methodology.html">المنهجية</a>' if art else '<a href="methodology.html">المنهجية</a>')
    if anchor in t:
        return t.replace(anchor, anchor + foot, 1)
    anchor2 = ('<a href="../about.html">من نحن والمنهجية</a>' if art else '<a href="about.html">من نحن والمنهجية</a>')
    if anchor2 in t:
        return t.replace(anchor2, anchor2 + foot, 1)
    return t


def main():
    changed = 0
    for p in sorted(ART.glob('*.html')):
        t = old = p.read_text(encoding='utf-8')
        t = fix_section_links(t)
        t = add_badge(t)
        t = add_footer(t, True)
        if t != old:
            p.write_text(t, encoding='utf-8')
            changed += 1
    roots = [p for p in ROOT.glob('*.html') if p.name != 'index.html']
    for p in roots:
        t = old = p.read_text(encoding='utf-8')
        t = add_footer(t, False)
        if t != old:
            p.write_text(t, encoding='utf-8')
            changed += 1
    for p in (ROOT / 'sections').glob('*.html'):
        t = old = p.read_text(encoding='utf-8')
        t = add_footer(t, True)
        if t != old:
            p.write_text(t, encoding='utf-8')
            changed += 1
    print('files changed:', changed)


if __name__ == '__main__':
    main()
