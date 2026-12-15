#!/usr/bin/env python3
"""ضبط datePublished وdateModified في JSON-LD لكل مقال في articles/.

القاعدة:
- datePublished = التاريخ الظاهر في الصفحة (من قيمة datePublished الحالية)
  + ساعة أول كوميت أضاف الملف، مع فارق التوقيت كما هو في الكوميت.
- dateModified = تاريخ آخر كوميت لمس الملف.

الصيغة الناتجة ISO 8601 كاملة، مثل 2026-12-03T23:26:09+00:00، وهي ما يطلبه
Rich Results Test. السكريبت لا يخترع وقتاً: إن غاب تاريخ الكوميت يترك الملف
ويبلغ عنه.
"""
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT / "articles"
BLOCK = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
DATE_ONLY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def git(args):
    return subprocess.run(["git", "-C", str(ROOT)] + args, capture_output=True, text=True).stdout.strip()


def iso_added(rel):
    out = git(["log", "--diff-filter=A", "--format=%aI", "--follow", "--", rel]).splitlines()
    return out[-1] if out else ""


def iso_last(rel):
    out = git(["log", "-1", "--format=%aI", "--", rel]).splitlines()
    return out[0] if out else ""


def main():
    rows, changed, flagged = [], 0, []
    for f in sorted(ART.glob("*.html")):
        rel = str(f.relative_to(ROOT))
        text = f.read_text(encoding="utf-8")
        added, last = iso_added(rel), iso_last(rel)
        blocks = [b for b in BLOCK.finditer(text) if "NewsArticle" in b.group(2)]
        if not blocks:
            flagged.append((f.name, "no NewsArticle block"))
            continue
        if not added or not last:
            flagged.append((f.name, "no commit date"))
            continue
        b = blocks[0]
        block = b.group(2)
        obj = json.loads(block)
        old_pub = str(obj.get("datePublished", ""))
        old_mod = str(obj.get("dateModified", ""))
        day = old_pub[:10] if DATE_ONLY.match(old_pub[:10]) else added[:10]
        pub = day + "T" + added[11:]
        mod = last
        new = re.sub(r'("datePublished"\s*:\s*)"[^"]*"', r'\1"%s"' % pub, block, count=1)
        if '"dateModified"' in new:
            new = re.sub(r'("dateModified"\s*:\s*)"[^"]*"', r'\1"%s"' % mod, new, count=1)
        else:
            new = re.sub(r'("datePublished"\s*:\s*"%s")' % re.escape(pub), r'\1, "dateModified": "%s"' % mod, new, count=1)
        json.loads(new)
        if new != block:
            f.write_text(text[: b.start(2)] + new + text[b.end(2):], encoding="utf-8")
            changed += 1
        rows.append((f.name, old_pub, pub, old_mod, mod))

    print(f"articles={len(rows)} changed={changed} flagged={len(flagged)}")
    for name, why in flagged:
        print(f"  ! {name}: {why}")
    with open("/tmp/report_dates.md", "w", encoding="utf-8") as out:
        out.write(f"# JSON-LD dates\n\nchanged {changed} of {len(rows)}\n\n| file | old datePublished | new | old dateModified | new |\n|---|---|---|---|---|\n")
        for r in rows:
            out.write("| " + " | ".join(str(x) for x in r) + " |\n")
        out.write("\n## flagged\n\n")
        for name, why in flagged:
            out.write(f"- {name}: {why}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
