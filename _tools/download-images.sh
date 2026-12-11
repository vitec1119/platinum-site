#!/usr/bin/env bash
# Завантажує всі картинки сайту з Wix у папку images/ (macOS / Linux).
# Запуск з кореня репозиторію:  bash _tools/download-images.sh
set -u
cd "$(dirname "$0")/.."
mkdir -p images
ok=0; fail=0
while IFS=$'\t' read -r url name; do
  [ -z "$url" ] && continue
  if [ -s "images/$name" ]; then ok=$((ok+1)); continue; fi
  if curl -fsSL --retry 3 -o "images/$name" "$url"; then
    ok=$((ok+1)); echo "✓ $name"
  else
    fail=$((fail+1)); echo "✗ не вдалося: $name"; rm -f "images/$name"
  fi
done < _tools/image-list.txt
echo "Готово: $ok завантажено, $fail з помилкою."
