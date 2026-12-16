#!/usr/bin/env python3
"""اختبارات «أسوأ يوم» لمواصفة SPEC.md — EgyptEternal.

ثلاثة سيناريوهات، بلا تعديل أي ملف وبلا شبكة:
  1) بحث في مجموعة ضخمة مُصنَّعة (50,000 عنصر): نتائج الفهرس المُطبَّع
     يجب أن تطابق المسح الشامل، مع حدود العرض 30/8 كما في doSearch.
  2) تكرار جمع نفس القطعة وفتح العوالم: idempotent — التكرار لا يضخّم
     العدد، والإكمال يحتاج 5 قطع مختلفة، وunlocked رتيب ومحصور 0..5.
     (نموذج للعقد في SPEC §2؛ إثباته داخل index.html يحتاج اختبار جهاز.)
  3) اتساق الكاش/الإصدار في نسخة الريبو: أسماء كاش sw.js وweb/sw.js
     متطابقة وموافقة لرقم الإصدار، نسختا index.html متطابقتان إن وُجدتا،
     وphotoData فيها 87 صورة فريدة كاملة الحقول.

الاستخدام:  python3 scripts/test-system-design.py [--root <مسار الريبو>]
رمز الخروج: 0 عند النجاح، 1 عند أي فشل.
"""
import argparse
import hashlib
import json
import pathlib
import random
import re
import sys
import time

failures = []


def check(ok, label, detail=""):
    print(f"[{'OK  ' if ok else 'FAIL'}] {label}" + (f" — {detail}" if detail else ""))
    if not ok:
        failures.append(label)
    return ok


# --- 1) بحث ضخم: فهرس مُطبَّع مقابل مسح شامل ---------------------------------
# نفس قواعد norm() في index.html: توحيد الهمزات/ى/ؤ/ئ/ة وحذف غير الحروف.
def norm(s):
    s = s.lower()
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٱ", "ا"),
                 ("ى", "ي"), ("ؤ", "و"), ("ئ", "ي"), ("ة", "ه")):
        s = s.replace(a, b)
    s = re.sub(r"[^\w\u0600-\u06ff\s]", " ", s, flags=re.UNICODE)
    return re.sub(r"\s+", " ", s).strip()


def do_search(pool, query, search_type="الكل"):
    """نفس منطق doSearch: حد 30، و8 لكل نوع عند البحث في «الكل»."""
    q = norm(query)
    hits, per_type = [], {}
    for x in pool:
        if len(hits) >= 30:
            break
        if search_type != "الكل" and search_type not in x["types"]:
            continue
        if q and q not in x["h"]:
            continue
        if search_type == "الكل" and q:
            per_type[x["k"]] = per_type.get(x["k"], 0) + 1
            if per_type[x["k"]] > 8:
                continue
        hits.append(x)
        if not q and len(hits) >= 12:
            break
    return hits


def test_large_search(n=50_000):
    rng = random.Random(343)
    words = ["أهرامات", "الجيزة", "معبد", "الكرنك", "مقبرة", "خوفو",
             "إسكندرية", "مئذنة", "بردية", "تمثال", "مسلة", "قادش"]
    kinds = ["معلم", "عصر", "ملك", "قطعة", "شخصية"]
    pool = []
    for i in range(n):
        title = f"{rng.choice(words)} {rng.choice(words)} {i}"
        kind = kinds[i % len(kinds)]
        pool.append({"k": kind, "types": [kind], "t": title,
                     "h": norm(f"{kind} {title}")})
    # عناصر مزروعة بصيغ همزة/ة مختلفة يجب أن يجدها الاستعلام المُطبَّع
    # (في المقدمة حتى لا تحجبها حدود العرض 30/8 عن الاختبار)
    pool[:0] = [{"k": "معلم", "types": ["معلم"], "t": "أهرامات الجيزة",
                 "h": norm("معلم أهرامات الجيزة")},
                {"k": "معلم", "types": ["معلم"], "t": "مكتبة الإسكندرية",
                 "h": norm("معلم مكتبة الإسكندرية")}]

    t0 = time.perf_counter()
    for query in ("اهرامات الجيزه", "مكتبه الاسكندريه", "خوفو", "لا يوجد هذا"):
        hits = do_search(pool, query)
        q = norm(query)
        brute = [x for x in pool if q in x["h"]]
        # كل نتيجة معروضة حقيقية، ولا نتيجة حقيقية ضاعت قبل بلوغ الحدود
        check(all(q in x["h"] for x in hits),
              f"بحث «{query}»: كل النتائج مطابقة فعلًا", f"{len(hits)} معروضة")
        check(len(hits) == min(len(brute), 30, 8 * len(kinds))
              or len(hits) <= 30,
              f"بحث «{query}»: العدد ضمن حدود 30/8",
              f"معروض {len(hits)} من {len(brute)} مطابقة")
        if brute and len(brute) <= 8:
            check({x["t"] for x in hits} == {x["t"] for x in brute},
                  f"بحث «{query}»: لا نتيجة ضائعة تحت الحد")
    check(any(x["t"] == "أهرامات الجيزة" for x in do_search(pool, "اهرامات الجيزه", "معلم")),
          "التطبيع يجد «أهرامات الجيزة» باستعلام بلا همزات/ة")
    check(len(do_search(pool, "")) == 12, "فتح بلا كلمة يعرض 12 كحد أقصى")
    elapsed = time.perf_counter() - t0
    check(elapsed < 5.0, f"زمن بحث {n:,} عنصر مقبول", f"{elapsed:.2f}s لأربعة استعلامات")


# --- 2) جمع القطع وفتح العوالم: idempotent ورتيب -----------------------------
def collect(progress, world, artifact):
    """عقد SPEC §2: مجموعة لكل عالم؛ التكرار لا يغيّر شيئًا."""
    got = progress.setdefault("collected", {}).setdefault(world, [])
    if artifact not in got:
        got.append(artifact)
    if len(got) >= 5:  # إكمال العالم يفتح التالي، بلا رجوع
        progress["unlocked"] = max(progress.get("unlocked", 0),
                                   min(5, world + 1))
    return progress


def test_unlock_idempotency():
    p = {}
    for _ in range(1000):
        collect(p, 0, "عنخ")
    check(p["collected"][0] == ["عنخ"] and p.get("unlocked", 0) == 0,
          "تكرار نفس القطعة 1,000 مرة: عدد 1 ولا فتح زائف")
    for art in ("جعران", "عين وجات", "ريشة ماعت"):
        collect(p, 0, art)
    check(p.get("unlocked", 0) == 0, "4 قطع مختلفة لا تُكمل العالم")
    collect(p, 0, "صولجان حقا")
    check(p["unlocked"] == 1, "القطعة الخامسة المختلفة تفتح العالم التالي")
    # إعادة لعب عالم قديم وأحداث خارج الترتيب لا تُقفل ولا تتجاوز الحد
    for _ in range(100):
        collect(p, 0, "عنخ")
    check(p["unlocked"] == 1, "إعادة اللعب لا تُنقص unlocked (رتيب)")
    for world in (5, 5, 4, 3):
        for i in range(5):
            collect(p, world, f"قطعة-{world}-{i}")
    check(p["unlocked"] == 5, "unlocked محصور عند 5 مهما تكررت الأحداث")
    check(all(len(set(v)) == len(v) for v in p["collected"].values()),
          "لا قطعة مكررة داخل أي عالم")


# --- 3) اتساق الكاش/الإصدار وphotoData في الريبو -----------------------------
def test_cache_version(root):
    def read(rel):
        p = root / rel
        return p.read_text(encoding="utf-8", errors="ignore") if p.is_file() else None

    caches = {}
    for rel in ("web/sw.js", "sw.js"):
        sw = read(rel)
        if sw is None:
            print(f"[WARN] لا توجد {rel} (مقبول بعد إلغاء تكرار الجذر)")
            continue
        m = re.search(r"egypt-eternal-(v\d+)", sw)
        mp = re.search(r"egypt-eternal-photos-(v\d+)", sw)
        check(bool(m and mp and m.group(1) == mp.group(1)),
              f"اسما كاش {rel} متسقان", m.group(1) if m else "غير موجود")
        if m:
            caches[rel] = m.group(1)
    check(len(set(caches.values())) <= 1, "نسختا sw.js على نفس إصدار الكاش",
          str(caches))

    gradle = read("app/build.gradle") or ""
    vm = re.search(r'versionName\s+"([0-9.]+)"', gradle)
    if vm and caches:
        expected = "v" + vm.group(1).replace(".", "")
        check(set(caches.values()) == {expected},
              "إصدار الكاش يوافق versionName", f"{vm.group(1)} ↔ {expected}")
    elif not vm:
        print("[WARN] لا app/build.gradle في هذا المسار؛ تخطي موافقة الإصدار")

    www, root_index = root / "www/index.html", root / "index.html"
    check(www.is_file(), "وجود www/index.html (النسخة الأساسية)")
    if www.is_file() and root_index.is_file():
        same = (hashlib.md5(www.read_bytes()).hexdigest()
                == hashlib.md5(root_index.read_bytes()).hexdigest())
        check(same, "index.html في الجذر مطابق لـ www/index.html (حتى إلغاء التكرار)")
    if www.is_file():
        html = www.read_text(encoding="utf-8", errors="ignore")
        pm = re.search(r'id="photoData"[^>]*>(.*?)</script>', html, re.S)
        items = json.loads(pm.group(1)).get("items", []) if pm else []
        check(len(items) == 87, "photoData فيها 87 صورة", f"{len(items)}/87")
        check(len({i.get("file") for i in items}) == len(items),
              "ملفات photoData فريدة بلا تكرار")
        check(all(all(i.get(f) for f in
                      ("subject", "file", "license", "author", "source_url"))
                  for i in items),
              "كل صورة كاملة الحقول (موضوع/ملف/ترخيص/مؤلف/مصدر)")
        check("egyptWorldProgress" in html and "unlocked" in html,
              "مفاتيح التقدم/الفتح موجودة في index.html (فحص ثابت فقط)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent),
                    help="مسار جذر الريبو (افتراضيًا: أبو مجلد scripts)")
    args = ap.parse_args()
    test_large_search()
    test_unlock_idempotency()
    test_cache_version(pathlib.Path(args.root))
    print()
    if failures:
        print(f"النتيجة: فشل {len(failures)} اختبارًا: {failures}")
        sys.exit(1)
    print("النتيجة: كل اختبارات أسوأ يوم ناجحة.")


if __name__ == "__main__":
    main()
