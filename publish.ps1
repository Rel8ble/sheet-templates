# Rebuild the site from the catalog, push it, and ping IndexNow (Bing, Yandex, etc).
Set-Location $PSScriptRoot
python build_site.py
git add -A
git commit -q -m "Update template pages" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q
Start-Sleep -Seconds 60
$key = (Get-Content indexnow-key.txt -Raw).Trim()
[string[]]$urls = (Get-Content urls.txt) | ForEach-Object { "$_" }
$body = @{ host = "rel8ble.github.io"; key = $key; keyLocation = "https://rel8ble.github.io/sheet-templates/$key.txt"; urlList = $urls } | ConvertTo-Json
try { $r = Invoke-WebRequest -Uri "https://api.indexnow.org/indexnow" -Method Post -Body ([Text.Encoding]::UTF8.GetBytes($body)) -ContentType "application/json; charset=utf-8" -UseBasicParsing; "IndexNow: $($r.StatusCode) for $($urls.Count) urls" } catch { "IndexNow error: $($_.Exception.Message)" }
