#!/usr/bin/env python3
"""مولّد موقع أصداء المغرب: يبني feed.xml وsitemap.xml وindex.html وصفحات
الأرشيف الشهري وفهرس البحث من ملفات articles/*.html وحدها.

الاستخدام: python3 tools/build_site.py [--check]
- --check يطبع الفروق فقط ولا يكتب.
"""
import re
import sys
import html
import pathlib
import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT / 'articles'
BASE = 'https://asdaaalmaghrib.github.io'
SITE = 'أصداء المغرب'

MONTHS_AR = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'ماي', 6: 'يونيو',
             7: 'يوليوز', 8: 'غشت', 9: 'شتنبر', 10: 'أكتوبر', 11: 'نونبر', 12: 'دجنبر'}
MONTHS_RFC = {1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
              7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'}
SECTION_FILES = {
    'السياسات العمومية': 'siyasat',
    'الاقتصاد ومعيشة المواطن': 'iqtisad',
    'المؤسسات والقرار': 'muassasat',
    'الجهات': 'jihat',
    'المغرب ومحيطه': 'muhit',
}


def strip_tags(s):
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def parse(path):
    t = path.read_text(encoding='utf-8')
    title = strip_tags(re.search(r'<h1 class="article-title">(.*?)</h1>', t, re.S).group(1))
    lead_m = re.search(r'<p class="article-lead[^"]*">(.*?)</p>', t, re.S)
    lead = strip_tags(lead_m.group(1)) if lead_m else ''
    sec, badge = '', ''
    cs = re.search(r'<div class="card-section">(.*?)</div>', t, re.S)
    kick = re.search(r'<p class="article-kicker">(.*?)</p>', t, re.S)
    if cs:
        parts = [x.strip() for x in re.split(r'[·،]', strip_tags(cs.group(1)))]
        sec = parts[0]
        badge = parts[1] if len(parts) > 1 else ''
    elif kick:
        parts = [x.strip() for x in re.split(r'[·،]', strip_tags(kick.group(1)))]
        sec = parts[0]
        badge = parts[-1] if len(parts) > 1 else ''
    if not sec:
        act = re.search(r'<a href="\.\./sections/[a-z]+\.html" class="active"[^>]*>(.*?)</a>', t, re.S)
        if act:
            sec = strip_tags(act.group(1))
    raw = badge + ' ' + strip_tags(t[:4000])
    badge = 'خبر'
    for words, label in ((('تقرير',), 'تقرير'),
                         (('بيانات', 'أرقام', 'معطيات'), 'بيانات'),
                         (('تحليل', 'تدقيق', 'تحقق', 'شهادة ميدانية'), 'تحليل')):
        if any(w in raw for w in words):
            badge = label
            break
    m = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})"', t)
    date = m.group(1) if m else None
    if not date:
        by = re.search(r'<div class="article-byline">(.*?)</div>', t, re.S) or re.search(r'<p class="article-byline">(.*?)</p>', t, re.S)
        if by:
            mm = re.search(r'(\d{1,2})[^0-9]{0,25}(' + '|'.join(MONTHS_AR.values()) + r')[^0-9]{0,25}(\d{4})', strip_tags(by.group(1)))
            if mm:
                mon = [k for k, v in MONTHS_AR.items() if v == mm.group(2)][0]
                date = '%s-%02d-%02d' % (mm.group(3), mon, int(mm.group(1)))
    desc = re.search(r'<meta name="description" content="(.*?)">', t)
    return dict(slug=path.stem, title=title, lead=lead, section=sec or 'الموقع',
                date=date or '2026-01-01', badge=badge or 'خبر',
                desc=html.unescape(desc.group(1)) if desc else lead)


def load_articles():
    arts = [parse(p) for p in sorted(ART.glob('*.html'))]
    arts.sort(key=lambda a: (a['date'], a['slug']), reverse=True)
    return arts


def fmt_date(iso):
    d = datetime.date.fromisoformat(iso)
    return '<bdi dir="ltr">%d</bdi> %s <bdi dir="ltr">%d</bdi>' % (d.day, MONTHS_AR[d.month], d.year)


def build_feed(arts):
    items = []
    for a in arts:
        u = '%s/articles/%s.html' % (BASE, a['slug'])
        d = datetime.date.fromisoformat(a['date'])
        pub = '%s, %02d %s %d 09:00:00 +0000' % ('Mon Tue Wed Thu Fri Sat Sun'.split()[(d.weekday())], d.day, MONTHS_RFC[d.month], d.year)
        items.append('<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate>'
                     '<category>%s</category><description>%s</description></item>'
                     % (a['title'], u, u, pub, a['section'], a['desc']))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>%s</title>'
            '<link>%s/</link><description>قراءة وتحليل للشأن السياسي المغربي والسياسات العمومية، بالمصادر</description>'
            '<language>ar</language>%s</channel></rss>' % (SITE, BASE, ''.join(items)))


def build_sitemap(arts):
    pages = ['/', '/about.html', '/sections/siyasat.html', '/sections/iqtisad.html',
             '/sections/muassasat.html', '/sections/jihat.html', '/sections/muhit.html',
             '/methodology.html', '/contribute.html', '/corrections.html', '/legal.html',
             '/search.html', '/archive/2026-11.html', '/archive/2026-12.html']
    urls = ['<url><loc>%s/articles/%s.html</loc><lastmod>%s</lastmod></url>' % (BASE, a['slug'], a['date']) for a in arts]
    urls += ['<url><loc>%s%s</loc></url>' % (BASE, p) for p in pages]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + '\n'.join(urls) + '\n</urlset>\n')


def build_archive(arts, year, month):
    sel = [a for a in arts if a['date'].startswith('%d-%02d' % (year, month))]
    rows = ''.join('<li><a href="../articles/%s.html">%s</a><span class="d">%s، %s</span></li>'
                   % (a['slug'], a['title'], fmt_date(a['date']), a['section']) for a in sel)
    return '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>أرشيف %(label)s — أصداء المغرب</title>
<meta name="description" content="كل مقالات أصداء المغرب المنشورة في %(label)s: %(n)d مقالاً.">
<meta name="theme-color" content="#14283C">
<link rel="canonical" href="%(base)s/archive/%(y)d-%(m)02d.html">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="../site2.css">
<link rel="stylesheet" href="/motion.css">
</head>
<body>
<header class="site-header"><div class="site-masthead"><a class="site-logo" href="../index.html"><img class="logo-mark" src="/favicon.svg" alt="" width="30" height="30"><span class="logo-text">أصداء <span>المغرب</span></span></a></div>
<nav class="site-nav" aria-label="التنقل الرئيسي"><a href="../index.html">الرئيسية</a><a href="../sections/siyasat.html">السياسات العمومية</a><a href="../sections/iqtisad.html">الاقتصاد ومعيشة المواطن</a><a href="../sections/muassasat.html">المؤسسات والقرار</a><a href="../sections/jihat.html">الجهات</a><a href="../sections/muhit.html">المغرب ومحيطه</a><a href="../about.html">من نحن والمنهجية</a></nav></header>
<main class="site-frame">
<article class="article-body">
<h1 class="article-title">أرشيف %(label)s: %(n)d مقالاً</h1>
<p class="article-kicker"><a href="../index.html">الأرشيف</a>، %(label)s</p>
<p class="article-lead">كل ما نشرناه في %(label)s، مرتّباً من الأحدث إلى الأقدم.</p>
<ul class="archive-list">
%(rows)s
</ul>
</article>
</main>
<footer class="site-footer"><div class="footer-cols">
<div class="footer-about"><div class="footer-logo">أصداء المغرب</div><p>نفهم قبل أن نحكم، ونناقش بالحجة بعيدا عن الإشاعة والتجريح.</p></div>
<div><div class="footer-h">الموقع</div><a href="../about.html">من نحن</a><a href="../methodology.html">المنهجية</a><a href="../corrections.html">التصحيحات</a><a href="../legal.html">بيانات الموقع</a><a href="../archive/2026-11.html">أرشيف نونبر 2026</a><a href="../archive/2026-12.html">أرشيف دجنبر 2026</a><a href="../search.html">البحث</a></div>
</div><div class="footer-rights">© <bdi dir="ltr">2026</bdi> أصداء المغرب. جميع الحقوق محفوظة.</div></footer>
<script src="/motion.js" defer></script>
</body>
</html>
''' % dict(label='%s %d' % (MONTHS_AR[month], year), n=len(sel), rows=rows, base=BASE, y=year, m=month)


def build_search(arts):
    idx = [dict(t=a['title'], u='articles/%s.html' % a['slug'], s=a['section'],
                d=a['date'], x=a['lead'][:180], k=a['badge']) for a in arts]
    import json
    data = json.dumps(idx, ensure_ascii=False)
    return '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>البحث في أصداء المغرب</title>
<meta name="description" content="ابحث في كل مقالات أصداء المغرب بالكلمات: العنوان والنص والمصدر.">
<meta name="theme-color" content="#14283C">
<link rel="canonical" href="%(base)s/search.html">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="site2.css">
<link rel="stylesheet" href="/motion.css">
</head>
<body>
<header class="site-header"><div class="site-masthead"><a class="site-logo" href="index.html"><img class="logo-mark" src="/favicon.svg" alt="" width="30" height="30"><span class="logo-text">أصداء <span>المغرب</span></span></a></div>
<nav class="site-nav" aria-label="التنقل الرئيسي"><a href="index.html">الرئيسية</a><a href="sections/siyasat.html">السياسات العمومية</a><a href="sections/iqtisad.html">الاقتصاد ومعيشة المواطن</a><a href="sections/muassasat.html">المؤسسات والقرار</a><a href="sections/jihat.html">الجهات</a><a href="sections/muhit.html">المغرب ومحيطه</a><a href="about.html">من نحن والمنهجية</a></nav></header>
<main class="site-frame">
<article class="article-body">
<h1 class="article-title">ابحث في أرشيف أصداء المغرب</h1>
<p class="article-kicker">البحث</p>
<p class="article-lead">اكتب كلمة أو أكثر: نبحث في عناوين المقالات ومقدّماتها وأقسامها. البحث يعمل داخل صفحتك بلا خدمة خارجية.</p>
<form role="search" onsubmit="return false" style="margin:18px 0">
<label for="q" style="display:block;margin-bottom:6px">كلمات البحث</label>
<input id="q" type="search" autocomplete="off" style="width:100%%;padding:12px;border:1px solid #6b7684;border-radius:8px;font-size:1.05rem">
</form>
<p id="count" style="color:#5b6b7c;margin:0 0 14px">%(n)d مقالاً في الفهرس.</p>
<noscript><p style="margin:0 0 14px">البحث يعمل بالجافاسكربت في متصفحك. إن كان معطّلا فتصفّح الأرشيف من صفحاته الشهرية.</p></noscript>
<ul class="archive-list" id="results"></ul>
</article>
</main>
<footer class="site-footer"><div class="footer-cols">
<div class="footer-about"><div class="footer-logo">أصداء المغرب</div><p>نفهم قبل أن نحكم، ونناقش بالحجة بعيدا عن الإشاعة والتجريح.</p></div>
<div><div class="footer-h">الموقع</div><a href="about.html">من نحن</a><a href="methodology.html">المنهجية</a><a href="corrections.html">التصحيحات</a><a href="legal.html">بيانات الموقع</a><a href="archive/2026-11.html">أرشيف نونبر 2026</a><a href="archive/2026-12.html">أرشيف دجنبر 2026</a></div>
</div><div class="footer-rights">© <bdi dir="ltr">2026</bdi> أصداء المغرب. جميع الحقوق محفوظة.</div></footer>
<script>
var ARTICLES = %(data)s;
var q = document.getElementById('q'), out = document.getElementById('results'), cnt = document.getElementById('count');
function render(list) {
  out.innerHTML = list.slice(0, 40).map(function(a) {
    return '<li><a href="' + a.u + '">' + a.t + '</a><span class="d">' + a.d + '، ' + a.s + '، ' + a.k + '</span></li>';
  }).join('');
  cnt.textContent = list.length ? (list.length + ' نتيجة') : 'لا نتيجة. جرّب كلمة أخرى.';
}
function search() {
  var words = q.value.trim().split(/\\s+/).filter(Boolean);
  if (!words.length) { cnt.textContent = ARTICLES.length + ' مقالاً في الفهرس.'; out.innerHTML = ''; return; }
  var res = ARTICLES.filter(function(a) {
    var hay = (a.t + ' ' + a.x + ' ' + a.s + ' ' + a.k).toLowerCase();
    return words.every(function(w) { return hay.indexOf(w.toLowerCase()) !== -1; });
  });
  render(res);
}
q.addEventListener('input', search);
</script>
<script src="/motion.js" defer></script>
</body>
</html>
''' % dict(base=BASE, n=len(idx), data=data)


def main():
    arts = load_articles()
    out = {
        'feed.xml': build_feed(arts),
        'sitemap.xml': build_sitemap(arts),
        'archive/2026-11.html': build_archive(arts, 2026, 11),
        'archive/2026-12.html': build_archive(arts, 2026, 12),
        'search.html': build_search(arts),
    }
    check = '--check' in sys.argv
    for rel, content in out.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        old = p.read_text(encoding='utf-8') if p.exists() else ''
        status = 'same' if old == content else 'changed'
        print('%-24s %s (%d bytes)' % (rel, status, len(content.encode())))
        if not check and old != content:
            p.write_text(content, encoding='utf-8')
    print('articles:', len(arts))


if __name__ == '__main__':
    main()
