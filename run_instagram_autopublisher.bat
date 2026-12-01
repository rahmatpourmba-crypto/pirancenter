@echo off
chcp 65001 >nul
cd /d "C:\Users\Admin\Desktop\PiranCenter"
echo ========================================================
echo   PiranCenter Live Chrome Instagram Auto-Publisher
echo ========================================================
echo.
set /p COUNT="تعداد آگهی برای انتشار در این نوبت (پیش‌فرض 3): "
if "%COUNT%"=="" set COUNT=3
set /p INTERVAL="فاصله زمانی بین پست‌ها به دقیقه (پیش‌فرض 15): "
if "%INTERVAL%"=="" set INTERVAL=15
echo.
python instagram_chrome_autopublisher.py --count %COUNT% --interval %INTERVAL%
echo.
pause
