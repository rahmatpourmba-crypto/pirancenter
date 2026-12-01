@echo off
chcp 65001 >nul
echo ========================================================
echo   Launching Main Chrome Profile on Debug Port 9223
echo ========================================================
echo.
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9223 --remote-allow-origins=* --user-data-dir="%LOCALAPPDATA%\Google\Chrome\User Data" "https://www.instagram.com/"
echo.
echo اگر کروم اصلی شما قبلاً باز بوده، لطفاً یک بار تمام پنجره‌های کروم عادی را ببندید
echo و سپس همین فایل را اجرا کنید تا تب اینستاگرام با پورت ۹۲۲۳ باز شود.
timeout /t 4 >nul
