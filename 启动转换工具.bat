@echo off
chcp 65001 >nul
title MarkItDown 文件转换工具

echo.
echo ========================================
echo    MarkItDown 文件转换工具启动器
echo ========================================
echo.

cd /d "%~dp0"

if exist "quick_start.py" (
    echo 正在启动转换工具...
    python quick_start.py
) else (
    echo 错误: 找不到 quick_start.py 文件
    echo 请确保所有文件都在正确位置
)

echo.
echo 按任意键退出...
pause >nul
