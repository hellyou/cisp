@echo off
title CISP 刷题系统
cd /d "%~dp0"

echo  ========================================
echo    CISP 综合题库刷题系统
echo  ========================================
echo.

REM 尝试用 Python 启动 HTTP 服务器
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo  ✓ 检测到 Python，启动 HTTP 服务器...
    echo.
    echo  请在浏览器中访问: http://localhost:8899
    echo  按 Ctrl+C 停止服务器
    echo.
    start http://localhost:8899
    python -m http.server 8899
    pause
    exit /b
)

REM 尝试用 Node.js 启动
node --version >nul 2>&1
if %errorlevel% equ 0 (
    echo  ✓ 检测到 Node.js，启动 HTTP 服务器...
    npm install -g http-server >nul 2>&1
    echo.
    echo  请在浏览器中访问: http://localhost:8080
    echo.
    start http://localhost:8080
    npx http-server
    pause
    exit /b
)

REM 尝试用 PHP 启动
php --version >nul 2>&1
if %errorlevel% equ 0 (
    echo  ✓ 检测到 PHP，启动 HTTP 服务器...
    echo.
    echo  请在浏览器中访问: http://localhost:8000
    echo.
    start http://localhost:8000
    php -S localhost:8000
    pause
    exit /b
)

REM 以上都不行，提示用户
echo.
echo  ✗ 未检测到 Python、Node.js 或 PHP。
echo.
echo  请安装 Python，然后重新运行本脚本。
echo  下载: https://www.python.org/downloads/
echo.
pause
