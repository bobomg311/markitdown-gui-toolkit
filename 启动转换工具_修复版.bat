@echo off
chcp 65001 >nul
title MarkItDown 统一文件转换工具
echo ==========================================
echo    MarkItDown 统一转换工具启动器
echo ==========================================
echo.

REM 检查虚拟环境
if not exist ".venv\Scripts\python.exe" (
    echo 虚拟环境不存在，正在创建...
    python -m venv .venv
    if errorlevel 1 (
        echo 创建虚拟环境失败！
        pause
        exit /b 1
    )
    
    echo 安装依赖包...
    call .venv\Scripts\activate.bat
    python install.py
    if errorlevel 1 (
        echo 安装依赖失败！
        pause
        exit /b 1
    )
    call deactivate
)

REM 激活虚拟环境并运行
echo 激活虚拟环境...
call .venv\Scripts\activate.bat

echo 检查依赖包...
python -c "import markitdown; print('依赖包检查通过')" 2>nul
if errorlevel 1 (
    echo 依赖包缺失，正在安装...
    python install.py
    if errorlevel 1 (
        echo 安装依赖失败！
        pause
        exit /b 1
    )
)

echo 启动转换工具...
python unified_converter.py

if errorlevel 1 (
    echo.
    echo 程序执行出错！
    pause
)

call deactivate
echo.
echo 按任意键退出...
pause >nul
