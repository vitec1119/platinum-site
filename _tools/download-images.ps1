# Завантажує всі картинки сайту з Wix у папку images\ (Windows PowerShell).
# Запуск з кореня репозиторію:  powershell -ExecutionPolicy Bypass -File _tools\download-images.ps1
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
New-Item -ItemType Directory -Force -Path "images" | Out-Null
$ok = 0; $fail = 0
Get-Content "_tools\image-list.txt" -Encoding UTF8 | ForEach-Object {
  if (-not $_) { return }
  $parts = $_ -split "`t"
  $url = $parts[0]; $name = $parts[1]
  $out = Join-Path "images" $name
  if ((Test-Path $out) -and ((Get-Item $out).Length -gt 0)) { $ok++; return }
  try {
    Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing
    $ok++; Write-Host "OK  $name"
  } catch {
    $fail++; Write-Host "ПОМИЛКА  $name"
    if (Test-Path $out) { Remove-Item $out }
  }
}
Write-Host "Готово: $ok завантажено, $fail з помилкою."
