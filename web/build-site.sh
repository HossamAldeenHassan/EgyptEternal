#!/usr/bin/env bash
# ===== يبني مجلد الموقع اللي بيتنشر على GitHub Pages =====
# الصور موجودة في مكان واحد بس: app/src/main/assets/photos/
# (التطبيق بيقرأها من assets، والسكربت ده بينسخها جنب index.html في مجلد النشر،
#  والصفحة بتقرأ "photos/x.webp" بمسار نسبي فبتشتغل في الحالتين).
#
# الاستخدام:  bash web/build-site.sh [مجلد الخروج]   (الافتراضي: _site)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-_site}"

rm -rf "$OUT"
mkdir -p "$OUT/photos" "$OUT/icons"

cp www/index.html   "$OUT/index.html"
cp privacy.html     "$OUT/privacy.html"
cp web/manifest.json "$OUT/manifest.json"
cp web/sw.js         "$OUT/sw.js"
cp web/icons/icon-192.png web/icons/icon-512.png "$OUT/icons/"
cp app/src/main/assets/photos/*.webp "$OUT/photos/"

n=$(ls "$OUT"/photos/*.webp | wc -l)
if [ "$n" -ne 87 ]; then
  echo "خطأ: عدد الصور $n بدل 87" >&2
  exit 1
fi

: > "$OUT/.nojekyll"

echo "تم بناء $OUT — index.html $(du -h "$OUT/index.html" | cut -f1) و $n صورة"
