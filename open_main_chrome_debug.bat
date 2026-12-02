@echo off
chcp 65001 >nul
echo ========================================================
echo   PiranCenter Dedicated Instagram Chrome (Port 9223)
echo ========================================================
echo.
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9223 --remote-allow-origins=* --no-first-run --no-default-browser-check --user-data-dir="C:\Users\Admin\chrome-instagram-profile" "https://www.instagram.com/accounts/login/"
echo.
echo پنجره اختصاصی اینستاگرام پیج @piran.center روی پورت 9223 باز شد.
timeout /t 3 >nul
