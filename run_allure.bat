@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo 清理旧的 Allure 结果...
if exist allure-results rmdir /s /q allure-results
if exist allure-report rmdir /s /q allure-report

echo.
echo 执行 pytest 并生成 allure-results...
.\.venv\Scripts\python.exe -m pytest --alluredir=allure-results

if errorlevel 1 (
    echo pytest 执行失败，请检查上面的错误信息。
    pause
    exit /b 1
)

echo.
echo 生成固定 Allure 报告目录 allure-report...
call allure generate allure-results -o allure-report --clean

if errorlevel 1 (
    echo Allure 报告生成失败。
    pause
    exit /b 1
)

echo.
echo 打开 Allure 报告...
call allure open allure-report --host 127.0.0.1 --port 8080

pause