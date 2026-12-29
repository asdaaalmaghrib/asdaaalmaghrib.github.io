#!/usr/bin/env python3
"""تمريرة قواعد التصميم على موقع أصداء المغرب (29 دجنبر 2026).

تطبّق قواعد الويب العربي RTL الست عشرة المستخلصة من مستودعات GitHub،
من غير تغيير الهوية (كحلي #14283C، عنابي #9D2638، عاجي #E9E5DC، أبيض،
بلا ذهبي ولا أخضر، RTL، هاتف أولا) ومن غير حذف أي محتوى منشور.

idempotent: تشغيله مرتين لا يضاعف شيئا.

الاستخدام: python3 tools/apply_design_rules.py
"""
import re
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS_FILES = ['site2.css', 'site3.css']
LOGICAL_CSS = ['site2.css', 'site3.css', 'data/data.css']

MARK_START = '/* ===== قواعد التصميم (29 دجنبر 2026) ===== */'
MARK_END = '/* ===== نهاية قواعد التصميم ===== */'

FONT_IMPORT = ("@import url('https://fonts.googleapis.com/css2?"
               "family=Alexandria:wght@400;600;700&display=swap');\n")

RULES_CSS = MARK_START + """
/* المرجع: قواعد الويب العربي RTL الست عشرة. لا تغيير في الهوية المعتمدة. */
:root{
  --font-head:'Alexandria','IBM Plex Sans Arabic',system-ui,sans-serif;
  --font-body:'IBM Plex Sans Arabic',system-ui,-apple-system,'Segoe UI',sans-serif;
  --ink-body:#22282e; --ink-soft:#4a545f; --ink-muted:#5c6672;
  --focus:#9D2638;
  --s1:4px; --s2:8px; --s3:12px; --s4:16px; --s5:24px; --s6:32px; --s7:48px;
}

/* (2) عائلتان فقط: Alexandria للعناوين، IBM Plex Sans Arabic للنص، بلا serif */
body,.site-frame,.article-body,.article-para,.article-lead,.article-byline,
.article-sources,.sources-list,.article-summary ul,.article-toc ol,.site-card p,
.site-hero p,.card-meta,.card-section,.hero-meta,.about-list,.method-items,
.article-figure figcaption,.related-card,.article-correction,.archive-list,
.d-note,.d-table,.data-notes p,.data-notes li,.d-source,.d-period,.d-unit,
.article-kicker,.article-type{
  font-family:var(--font-body);
}
h1,h2,h3,h4,.brand,.site-logo,.article-title,.article-h2,.section-head h1,
.sec-head h2,.site-card h3,.site-card h2.card-h,.site-hero h1,.opinion h3,
.sources-title,.method-title,.about-h2,.footer-logo,.footer-h,.d-card-title,
.data-hero h1,.data-notes h2,.d-big{
  font-family:var(--font-head);
}

/* (3) الجسم 16-18px، ارتفاع السطر 1.7-1.9، ولا نص وظيفي تحت 12px */
body{font-size:17px;line-height:1.8;color:var(--ink-body)}
.article-para{font-size:17px;line-height:1.9;color:var(--ink-body)}
.article-lead{font-size:17.5px;line-height:1.85;color:#26303a}
.site-hero p,.site-card p,.card p{font-size:15px;line-height:1.8}
.article-byline,.article-kicker,.card-section,.card-meta,.hero-meta,.meta,
.arch-sec .d,.footer-rights,.site-footer,.topbar,.d-source,.d-period,
.d-table caption,.d-unit{font-size:12.5px}
.ref{font-size:12px}
.latest a{font-size:14px}
.latest .lbl,.topbar,.card-section,.article-byline{letter-spacing:0}

/* (4) عمود قراءة بين 65 و75 محرفا: 580px عند 17px تعطي نحو 72 محرفا */
.article-body{max-width:580px}
.article-body .article-para,.article-body .article-lead{max-width:none}

/* (5) تباين: نص الجسم 4.5:1، والعناوين والحدود 3:1، والرمادي من صبغة اللوحة */
.site-masthead{background:#fff;border-bottom:1px solid #e2ddd0}
.site-logo{color:#14283C}
.site-logo span{color:#9D2638}
.side .num{color:#9D2638;-webkit-text-stroke:0}
.opinion .lbl,.footer-fb a,.footer-h{color:#E9E5DC}
.card-section{color:#9D2638}
.card-meta,.hero-meta,.article-byline,.meta,.arch-sec .d,.footer-rights{color:var(--ink-muted)}
.article-figure figcaption{color:var(--ink-soft)}
.article-sources,.sources-list{color:#33404d}
.d-card{border-color:#cfc9b9}

/* (6) لا تدرج ولا توهج؛ الشدة من الوزن والحجم */
.site-card,.site-card:hover{box-shadow:none;background:#fff}
.site-hero::before{display:none}
.site-masthead{background-image:none}

/* (7) h1 واحد يحمل معنى الخبر، والنص التمهيدي الصغير تحته لا فوقه */
.article-kicker{margin:12px 0 6px}
.article-type{margin:0 0 12px}
.article-type-badge{
  display:inline-block;background:#14283C;color:#fff;font-size:12px;font-weight:600;
  padding:3px 10px;border-radius:6px;white-space:nowrap;
}

/* (8) سلّم مسافات 4/8/12/16/24/32، والمسافة فوق العنوان ضعف ما تحته */
.article-h2{margin:32px 0 12px;font-weight:600}
.article-h3,.article-body h3{margin:24px 0 8px}
.article-para{margin:0 0 16px}
.article-figure{margin:0 0 24px}
.sec-head{margin:48px 0 16px}
.site-grid{gap:16px}
.article-summary,.article-toc{margin:0 0 24px}

/* (9) حواف البطاقات 8-12px والأزرار 6-10px، بلا حبوب، والظل 0 2px 8px */
.article-figure,.article-summary,.article-toc,.article-sources,.article-correction,
.related-card,.site-card,.d-card{border-radius:10px}
.hero-badge,.article-type-badge,.d-badge{border-radius:6px}
.related-card,.site-card{box-shadow:none}

/* (10) تركيز ظاهر 2px بتباين 3:1، وحدود الحقول ثابتة السماكة */
a:focus,button:focus,input:focus,select:focus,textarea:focus{
  outline:2px solid var(--focus);outline-offset:2px
}
input,select,textarea{border:1px solid #6b7684;border-radius:8px}
input:focus,select:focus,textarea:focus{border-width:1px}
@supports selector(:focus-visible){
  a:focus,button:focus,input:focus,select:focus,textarea:focus{outline:none}
  a:focus-visible,button:focus-visible,input:focus-visible,
  select:focus-visible,textarea:focus-visible{
    outline:2px solid var(--focus);outline-offset:2px
  }
}

/* (11) انتقالات 100-200ms على اللون والشفافية والتحويل فقط */
a,.site-card,.related-card,.d-card,.site-nav a,.nav a{
  transition:color 150ms ease,border-color 150ms ease,background-color 150ms ease,opacity 150ms ease
}

/* (12) احترام تقليل الحركة، ولا محتوى يظهر بالجافاسكربت وحده */
@media (prefers-reduced-motion: reduce){
  *,*::before,*::after{
    animation-duration:.01ms !important;animation-iteration-count:1 !important;
    transition-duration:.01ms !important;scroll-behavior:auto !important
  }
}

/* (14) عزل اتجاه الأرقام داخل النص العربي */
bdi,[dir="ltr"],.num,.d-big{unicode-bidi:isolate}
.article-title,.article-byline,.article-para,.article-lead,.card-meta,.article-sources,
.sources-list li,.d-table td,.d-table th,.article-figure figcaption{
  unicode-bidi:plaintext
}
.d-table td,.d-table th{font-variant-numeric:lining-nums tabular-nums}

/* قوائم الأرشيف والبحث: كانت بلا أنماط فتتراكب العناوين والتواريخ */
.archive-list{list-style:none;margin:0;padding:0}
.archive-list li{padding:12px 0;border-bottom:1px solid #ece7da}
.archive-list li:last-child{border-bottom:0}
.archive-list li a{display:block;font-size:16px;line-height:1.7;font-weight:600;color:#14283C}
.archive-list li a:hover{color:#9D2638}
.archive-list .d{display:block;font-size:12.5px;line-height:1.7;color:var(--ink-muted);margin-top:4px}

/* (15) لا كسر لنص الأزرار وروابط التنقل */
.nav a,.site-nav a,.latest a,.latest .lbl,.hero-badge,.article-type-badge,
.sec-head a,.site-footer a,.article-kicker a{white-space:nowrap}

/* (16) حالات مصممة: مرور وتركيز، وبلا بطاقة داخل بطاقة */
.site-card:hover h3,.site-card:hover h2.card-h,.site-card:focus-visible h3{color:#9D2638}
.site-card:focus-visible,.related-card:focus-visible{outline:2px solid var(--focus);outline-offset:4px}
.site-card .site-card{display:none}

/* (1) خصائص منطقية في الترويسة والتنقل والشارات */
.site-header,.site-masthead,.site-nav,.site-topbar,.nav,.topbar{
  text-align:center
}
.site-nav,.nav .wrap{justify-content:center}

@media (max-width:700px){
  /* (15) تنقل الهاتف في صف واحد يتمرر أفقيا، بلا كسر كلمة */
  .site-nav,.nav .wrap{
    display:flex;flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;white-space:nowrap;
    justify-content:flex-start;gap:0 18px;padding:0 14px;min-height:46px;
    scrollbar-width:none;-ms-overflow-style:none;overscroll-behavior-x:contain
  }
  .site-nav::-webkit-scrollbar,.nav .wrap::-webkit-scrollbar{display:none;height:0}
  .site-nav a,.nav a{
    flex:0 0 auto;display:inline-flex;align-items:center;min-height:44px;
    padding:0 2px;font-size:14px;white-space:nowrap
  }
  .site-nav,.nav .wrap{
    mask-image:linear-gradient(to left,transparent 0,#000 14px,#000 calc(100% - 14px),transparent 100%);
    -webkit-mask-image:linear-gradient(to left,transparent 0,#000 14px,#000 calc(100% - 14px),transparent 100%)
  }
  .latest .wrap{
    mask-image:linear-gradient(to left,transparent 0,#000 16px,#000 calc(100% - 16px),transparent 100%);
    -webkit-mask-image:linear-gradient(to left,transparent 0,#000 16px,#000 calc(100% - 16px),transparent 100%)
  }
  .site-masthead{padding:10px 14px 8px}
  .article-body{padding:16px 14px 24px}
  .article-kicker{margin:10px 0 6px}
  .article-title{font-size:24px;line-height:1.45}
  .article-lead{font-size:16.5px;line-height:1.85}
  .article-para{font-size:17px;line-height:1.9}
  .article-h2{font-size:20px;margin:24px 0 8px}
}
@media (max-width:420px){
  .article-title{font-size:22px}
  .site-nav a,.nav a{font-size:13.5px}
}
""" + MARK_END + "\n"

# عناصر البيانات الوصفية: الفاصل النقطي ممنوع (قاعدة 15)
META_CLASSES = ('article-byline', 'article-kicker', 'card-section', 'card-meta',
                'hero-meta', 'meta', 'd-source', 'by')
META_RE = re.compile(
    r'<(?P<tag>[a-z0-9]+)(?P<attrs>[^>]*class="(?:%s)[^"]*"[^>]*)>(?P<inner>.*?)</(?P=tag)>'
    % '|'.join(META_CLASSES), re.S)

BADGE_RE = re.compile(r'<span class="badge-type"[^>]*>(.*?)</span>', re.S)
SPAN_D_RE = re.compile(r'(<span class="d">)(.*?)(</span>)', re.S)
EYEBROW_RE = re.compile(
    r'(<article\b[^>]*class="article-body"[^>]*>)(?P<pre>.*?)(?P<h1><h1\b[^>]*>.*?</h1>)', re.S)
EYE_ITEM = re.compile(
    r'\s*(?:<p class="article-kicker">.*?</p>|<div class="card-section">.*?</div>'
    r'|<p class="article-type">.*?</p>)', re.S)

HTML_GLOBS = ['*.html', 'articles/*.html', 'sections/*.html', 'archive/*.html', 'data/*.html']

LOGICAL_SUBS = [
    (r'(?<![\w-])margin-left\s*:', 'margin-inline-start:'),
    (r'(?<![\w-])margin-right\s*:', 'margin-inline-end:'),
    (r'(?<![\w-])padding-left\s*:', 'padding-inline-start:'),
    (r'(?<![\w-])padding-right\s*:', 'padding-inline-end:'),
    (r'(?<![\w-])border-left(-[a-z]+)?\s*:', lambda m: 'border-inline-start' + (m.group(1) or '') + ':'),
    (r'(?<![\w-])border-right(-[a-z]+)?\s*:', lambda m: 'border-inline-end' + (m.group(1) or '') + ':'),
    (r'(?<![\w-])left\s*:', 'inset-inline-start:'),
    (r'(?<![\w-])right\s*:', 'inset-inline-end:'),
    (r'text-align\s*:\s*left', 'text-align:start'),
    (r'text-align\s*:\s*right', 'text-align:end'),
    (r'float\s*:\s*left', 'float:inline-start'),
    (r'float\s*:\s*right', 'float:inline-end'),
]


def read(p):
    return p.read_text(encoding='utf-8')


def write(p, t):
    p.write_text(t, encoding='utf-8')


def css_logical(t):
    n = 0
    for pat, rep in LOGICAL_SUBS:
        t, k = re.subn(pat, rep, t)
        n += k
    return t, n


def css_rules(t):
    """يضيف @import الخط ويُلحق كتلة القواعد مرة واحدة."""
    changed = []
    if 'family=Alexandria' not in t:
        t = FONT_IMPORT + t
        changed.append('import')
    if MARK_START not in t:
        t = t.rstrip('\n') + '\n\n' + RULES_CSS
        changed.append('rules')
    return t, changed


def move_eyebrow(t):
    """ينقل شارة القسم ونوع المادة إلى ما بعد h1 (قاعدة 7)."""
    m = EYEBROW_RE.search(t)
    if not m:
        return t, False
    pre = m.group('pre')
    eyes = EYE_ITEM.findall(pre)
    if not eyes:
        return t, False
    rest = pre
    for e in eyes:
        rest = rest.replace(e, '', 1)
    if rest.strip():
        return t, False          # عنصر آخر قبل العنوان: لا نلمس
    new = m.group(1) + '\n' + m.group('h1') + ''.join(eyes)
    return t[:m.start()] + new + t[m.end():], True


def meta_separators(t):
    def fix(m):
        inner = m.group('inner').replace(' · ', '، ')
        return '<%s%s>%s</%s>' % (m.group('tag'), m.group('attrs'), inner, m.group('tag'))
    return META_RE.subn(fix, t)


def span_d_separators(t):
    return SPAN_D_RE.subn(lambda m: m.group(1) + m.group(2).replace(' · ', '، ') + m.group(3), t)


def badge_class(t):
    return BADGE_RE.subn(r'<span class="article-type-badge">\1</span>', t)


def drop_naskh(t):
    n = 0
    if 'Noto+Naskh+Arabic' in t:
        t, k = re.subn(r'&amp;family=Noto\+Naskh\+Arabic:wght@[0-9;]+', '', t)
        t, k2 = re.subn(r'&family=Noto\+Naskh\+Arabic:wght@[0-9;]+', '', t)
        n += k + k2
    if "'Noto Naskh Arabic'," in t:
        t, k = re.subn(r"'Noto Naskh Arabic',\s*", '', t)
        n += k
    return t, n


GEN_REPS = [
    ("parts = [x.strip() for x in strip_tags(cs.group(1)).split('·')]",
     "parts = [x.strip() for x in re.split(r'[·،]', strip_tags(cs.group(1)))]"),
    ("parts = [x.strip() for x in strip_tags(kick.group(1)).split('·')]",
     "parts = [x.strip() for x in re.split(r'[·،]', strip_tags(kick.group(1)))]"),
    ("%s · %s</span>", "%s، %s</span>"),
    ("a.d + ' · ' + a.s + ' · ' + a.k", "a.d + '، ' + a.s + '، ' + a.k"),
    ("""<article class="article-body">
<p class="article-kicker"><a href="../index.html">الأرشيف</a> · %(label)s</p>
<h1 class="article-title">أرشيف %(label)s: %(n)d مقالاً</h1>""",
     """<article class="article-body">
<h1 class="article-title">أرشيف %(label)s: %(n)d مقالاً</h1>
<p class="article-kicker"><a href="../index.html">الأرشيف</a>، %(label)s</p>"""),
    ("""<article class="article-body">
<p class="article-kicker">البحث</p>
<h1 class="article-title">ابحث في أرشيف أصداء المغرب</h1>""",
     """<article class="article-body">
<h1 class="article-title">ابحث في أرشيف أصداء المغرب</h1>
<p class="article-kicker">البحث</p>"""),
    ("border:1px solid #cfd8e3", "border:1px solid #6b7684"),
    ('<link rel="stylesheet" href="../site3.css">', '<link rel="stylesheet" href="../site2.css">'),
    ('<link rel="stylesheet" href="site3.css">', '<link rel="stylesheet" href="site2.css">'),
]


NOSCRIPT = ('<noscript><p style="margin:0 0 14px">البحث يعمل بالجافاسكربت في متصفحك. '
            'إن كان معطّلا فتصفّح الأرشيف من صفحاته الشهرية.</p></noscript>\n')


def add_noscript(t):
    if '<noscript>' in t:
        return t, 0
    old = '<ul class="archive-list" id="results"></ul>'
    if old in t:
        return t.replace(old, NOSCRIPT + old, 1), 1
    return t, 0


def patch_generator():
    """يحدّث مولّد الموقع وصفحة البحث بما يوافق القواعد (12 و15 و7 و10)."""
    n = 0
    for name in ['tools/build_site.py', 'search.html']:
        p = ROOT / name
        t = read(p)
        orig = t
        for old, new in GEN_REPS:
            if old in t:
                t = t.replace(old, new)
                n += 1
        t, k = add_noscript(t)
        n += k
        if t != orig:
            write(p, t)
    return n


def main():
    totals = dict(css_import=0, css_rules=0, logical=0, eyebrow=0, sep=0, badge=0, naskh=0, pages=0)
    for name in CSS_FILES:
        p = ROOT / name
        t = read(p)
        t, changed = css_rules(t)
        if 'import' in changed:
            totals['css_import'] += 1
        if 'rules' in changed:
            totals['css_rules'] += 1
        write(p, t)
    for name in LOGICAL_CSS:
        p = ROOT / name
        t, n = css_logical(read(p))
        write(p, t)
        totals['logical'] += n

    for pattern in HTML_GLOBS:
        for p in sorted(ROOT.glob(pattern)):
            t = read(p)
            orig = t
            t, moved = move_eyebrow(t)
            t, nb = badge_class(t)
            t, ns = meta_separators(t)
            t, nd = span_d_separators(t)
            ns += nd
            t, nn = drop_naskh(t)
            t = t.replace('أصداء المغرب · قراءة', 'أصداء المغرب، قراءة')
            t = t.replace('href="../site3.css"', 'href="../site2.css"')
            if t != orig:
                write(p, t)
                totals['pages'] += 1
            totals['eyebrow'] += 1 if moved else 0
            totals['badge'] += nb
            totals['sep'] += ns
            totals['naskh'] += nn

    print('CSS: import في %d ملفا، كتلة القواعد في %d ملفا' % (totals['css_import'], totals['css_rules']))
    print('خصائص منطقية محوّلة: %d' % totals['logical'])
    print('صفحات تغيّرت: %d' % totals['pages'])
    print('عناوين نُقل التمهيد تحتها: %d' % totals['eyebrow'])
    print('شارات نوع محوّلة إلى صنف: %d' % totals['badge'])
    print('بيانات وصفية بلا فاصل نقطي: %d' % totals['sep'])
    print('إزالة Noto Naskh: %d' % totals['naskh'])
    print('تحديثات المولّد وصفحة البحث: %d' % patch_generator())


if __name__ == '__main__':
    main()
