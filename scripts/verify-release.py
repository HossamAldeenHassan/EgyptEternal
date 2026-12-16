#!/usr/bin/env python3
"""فحص إصدار EgyptEternal 3.4.3 قبل الرفع/النشر.

يتحقق من: اتساق الإصدار، الصور 87 في assets (ونسخة الجذر إن وُجدت)،
وجود www/index.html (وتطابق نسخة الجذر معها إن وُجدت)،
غياب المسارات المطلقة والنصوص المؤقتة في مستندات الإصدار، واكتمال LICENSES.
ويطبع تقرير جرد للملفات المكررة دون حذف أو تعديل أي ملف.

الاستخدام:  python3 scripts/verify-release.py
رمز الخروج: 0 عند النجاح، 1 عند وجود أي فشل.
"""
import collections
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPECTED_VERSION = "3.4.3"
EXPECTED_SW = "v344"
EXPECTED_PHOTOS = 87

failures = []
warnings = []


def check(ok, label, detail=""):
    mark = "OK  " if ok else "FAIL"
    print(f"[{mark}] {label}" + (f" — {detail}" if detail else ""))
    if not ok:
        failures.append(label + (f": {detail}" if detail else ""))
    return ok


def read(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8", errors="ignore") if p.is_file() else ""


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


# --- 1) اتساق الإصدار -------------------------------------------------------
gradle = read("app/build.gradle")
m = re.search(r'versionName\s+"([^"]+)"', gradle)
version = m.group(1) if m else None
check(version == EXPECTED_VERSION, "versionName في app/build.gradle",
      f"المتوقع {EXPECTED_VERSION}، الموجود {version!r}")

# web/sw.js هي النسخة الأساسية (تُنشر عبر pages.yml)؛ sw.js في الجذر
# لازمة فقط لو Pages مضبوطة على Deploy from branch، فتُفحص إن وُجدت.
for rel in ("web/sw.js", "sw.js"):
    if rel == "sw.js" and not (ROOT / rel).is_file():
        warnings.append("لا توجد sw.js في الجذر (مقبول بعد التحويل إلى Pages عبر Actions)")
        continue
    sw = read(rel)
    check(f"egypt-eternal-{EXPECTED_SW}" in sw and f"egypt-eternal-photos-{EXPECTED_SW}" in sw,
          f"نسخة الكاش في {rel}", f"المتوقع egypt-eternal-{EXPECTED_SW}")

for rel in ("README.md", "PRIVACY.md", "privacy.html", "STORE-LISTING.md",
            ".github/workflows/build.yml"):
    check(EXPECTED_VERSION in read(rel), f"ذكر الإصدار {EXPECTED_VERSION} في {rel}")

# --- 2) الصور 87 وبياناتها --------------------------------------------------
# النسخة الأساسية: app/src/main/assets/photos (يقرأها APK، وينسخها
# web/build-site.sh إلى _site/photos عند نشر Pages عبر Actions).
# نسخة الجذر photos/ لازمة فقط مع Deploy from branch؛ إن وُجدت يجب أن تطابق.
root_photos = sorted((ROOT / "photos").glob("*.webp"))
asset_photos = sorted((ROOT / "app/src/main/assets/photos").glob("*.webp"))
check(len(asset_photos) == EXPECTED_PHOTOS, "صور assets",
      f"{len(asset_photos)}/{EXPECTED_PHOTOS}")
if root_photos:
    check(len(root_photos) == EXPECTED_PHOTOS, "صور الجذر photos/",
          f"{len(root_photos)}/{EXPECTED_PHOTOS}")
    check([p.name for p in root_photos] == [p.name for p in asset_photos],
          "أسماء الصور متطابقة بين الجذر وassets")
    check(all(md5(a) == md5(b) for a, b in zip(root_photos, asset_photos)),
          "محتوى الصور متطابق بين الجذر وassets")
else:
    warnings.append("لا توجد photos/ في الجذر (مقبول بعد التحويل إلى Pages عبر Actions)")

# www/index.html هي الأساسية (ينسخها build.yml إلى assets وbuild-site.sh إلى _site)
index = read("www/index.html") or read("index.html")
pm = re.search(r'id="photoData"[^>]*>(.*?)</script>', index, re.S)
items = []
if pm:
    try:
        items = json.loads(pm.group(1)).get("items", [])
    except json.JSONDecodeError as e:
        check(False, "تحليل photoData JSON", str(e))
check(len(items) == EXPECTED_PHOTOS, "عناصر photoData", f"{len(items)}/{EXPECTED_PHOTOS}")
missing = [i.get("file") for i in items
           if not all(i.get(f) for f in ("subject", "file", "license", "author", "source_url"))]
check(not missing, "اكتمال حقول كل صورة (موضوع/ملف/ترخيص/مؤلف/مصدر)",
      f"ناقص: {missing}" if missing else "")
absent = [i["file"] for i in items
          if not (ROOT / "app/src/main/assets" / i["file"]).is_file()
          or (root_photos and not (ROOT / i["file"]).is_file())]
check(not absent, "كل ملفات photoData موجودة في assets (والجذر إن وُجد)",
      f"غائب: {absent}" if absent else "")

licenses = read("LICENSES.md")
not_in_licenses = [i["file"] for i in items
                   if i["file"] not in licenses or i["source_url"] not in licenses]
check(not not_in_licenses, "LICENSES.md يوثق كل الصور الـ87 بالمصدر",
      f"غير موثق: {not_in_licenses}" if not_in_licenses else "")

# --- 3) تطابق index ---------------------------------------------------------
www_index = ROOT / "www/index.html"
check(www_index.is_file(), "وجود www/index.html (النسخة الأساسية)")
if (ROOT / "index.html").is_file() and www_index.is_file():
    check(md5(ROOT / "index.html") == md5(www_index),
          "index.html في الجذر مطابق لـ www/index.html")
elif www_index.is_file():
    warnings.append("لا توجد index.html في الجذر (مقبول بعد التحويل إلى Pages عبر Actions)")

# --- 4) مسارات مطلقة ---------------------------------------------------------
abs_re = re.compile(r'''(?:src|href)\s*=\s*["']/(?!/)|url\(\s*["']?/(?!/)''')
for rel in ("www/index.html", "index.html", "privacy.html"):
    if not (ROOT / rel).is_file():
        continue
    hits = abs_re.findall(read(rel))
    check(not hits, f"لا مسارات أصول مطلقة في {rel}",
          f"{len(hits)} مسار مطلق" if hits else "")

# --- 5) نصوص مؤقتة في مستندات الإصدار ---------------------------------------
placeholder_re = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b|Lorem ipsum|\{\{[^}]*\}\}", re.I)
for rel in ("README.md", "LICENSES.md", "PRIVACY.md", "privacy.html",
            "STORE-LISTING.md", "SIGNING.md"):
    hits = placeholder_re.findall(read(rel))
    check(not hits, f"لا نصوص مؤقتة في {rel}", f"{hits}" if hits else "")
    check(bool(read(rel).strip()), f"وجود {rel}")

# --- 6) سير عمل البناء: صور 87 وتحذير debug ---------------------------------
build = read(".github/workflows/build.yml")
check("-ne 87" in build, "build.yml يفحص 87 صورة")
for secret in ("KEYSTORE_BASE64", "KEYSTORE_PASSWORD", "KEY_ALIAS", "KEY_PASSWORD"):
    check(secret in build, f"build.yml يذكر السر {secret}")
check("::warning" in build and "debug" in build,
      "build.yml يحذّر ويبني debug عند غياب الأسرار (لا يفشل)")

# --- 7) تقرير جرد التكرار (دون حذف) -----------------------------------------
print("\n--- تقرير الملفات المكررة (جرد فقط، لا حذف) ---")
skip_dirs = {".git", "_site", "dist", "build", ".gradle", "__pycache__"}
by_hash = collections.defaultdict(list)
for p in sorted(ROOT.rglob("*")):
    if p.is_file() and not (set(p.relative_to(ROOT).parts) & skip_dirs):
        by_hash[(p.stat().st_size, md5(p))].append(p.relative_to(ROOT))
dup_groups = {k: v for k, v in by_hash.items() if len(v) > 1}
wasted = sum(size * (len(paths) - 1) for (size, _), paths in dup_groups.items())
for (size, _), paths in sorted(dup_groups.items(), key=lambda kv: -kv[0][0] * (len(kv[1]) - 1)):
    print(f"  {size:>9,} بايت × {len(paths)}: " + " = ".join(str(p) for p in paths))
print(f"  المجموع: {len(dup_groups)} مجموعة مكررة، "
      f"{sum(len(v) for v in dup_groups.values())} ملفًا، "
      f"مساحة مكررة {wasted:,} بايت ({wasted / 1048576:.2f} MiB).")
print("  ملاحظة: خطة إلغاء التكرار في docs/DEDUP-PERF-DESIGN.md؛ هذا التقرير للجرد فقط.")
if dup_groups:
    warnings.append(f"{len(dup_groups)} مجموعة ملفات مكررة (انظر docs/DEDUP-PERF-DESIGN.md)")

# --- الخلاصة -----------------------------------------------------------------
print()
for w in warnings:
    print(f"[WARN] {w}")
if failures:
    print(f"النتيجة: فشل {len(failures)} فحصًا:")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)
print("النتيجة: كل فحوص الإصدار ناجحة.")
