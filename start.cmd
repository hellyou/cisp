@echo off
title CISP 刷题系统
cd /d "%~dp0"
chcp 65001 >nul

echo  ========================================
echo    CISP 综合题库刷题系统
echo  ========================================
echo.

REM 检查 Python
where python >nul 2>&1
if %errorlevel% equ 0 (
    echo  [✓] 检测到 Python
    echo.
    echo  请在浏览器中打开: http://localhost:8899
    echo  按 Ctrl+C 关闭服务器
    echo.
    start "" "http://localhost:8899"
    python -m http.server 8899
    echo.
    pause
    exit /b
)

REM 检查 python3
where python3 >nul 2>&1
if %errorlevel% equ 0 (
    echo  [✓] 检测到 Python 3
    echo.
    echo  请在浏览器中打开: http://localhost:8899
    echo.
    start "" "http://localhost:8899"
    python3 -m http.server 8899
    pause
    exit /b
)

echo  [✗] 未检测到 Python
echo.
echo  方案一：安装 Python（推荐）
echo    下载: https://www.python.org/downloads/
echo.
echo  方案二：直接打开 index.html（部分功能可能受限）
echo.
start "" "index.html"
echo.
pause
