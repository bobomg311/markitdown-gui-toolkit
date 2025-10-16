#!/usr/bin/env python3
"""
MarkItDown 统一转换器
支持 GUI 和命令行两种模式的文件转换工具

使用方法:
1. GUI 模式: python unified_converter.py
2. 命令行模式: python unified_converter.py single/batch/url [参数]

功能特性:
- 单文件转换: 支持 PDF, Word, Excel, PowerPoint 等格式
- 批量转换: 并行处理多个文件，支持递归扫描
- URL 转换: 支持网页内容和 YouTube 视频转换
- GUI 界面: 友好的图形用户界面
- 命令行: 完整的命令行参数支持
- 高级功能: Azure Document Intelligence, LLM 图像描述, 插件支持
"""

import sys
import os
from pathlib import Path

def main():
    """主入口函数"""
    
    # 检查是否有命令行参数
    if len(sys.argv) == 1:
        # 没有参数，启动 GUI 模式
        try:
            # 检查是否支持 GUI
            import tkinter as tk
            
            # 导入 GUI 模块
            from gui_interface import run_gui
            
            print("启动 GUI 模式...")
            run_gui()
            
        except ImportError as e:
            print(f"GUI 模式不可用: {e}")
            print("请安装 tkinter 或使用命令行模式")
            print("\n使用帮助:")
            print("python unified_converter.py single input.pdf")
            print("python unified_converter.py batch documents/ -o output/")
            print("python unified_converter.py url --url https://example.com")
            sys.exit(1)
        except Exception as e:
            print(f"GUI 启动失败: {e}")
            sys.exit(1)
    
    else:
        # 有参数，使用命令行模式
        try:
            from cli_interface import run_cli
            run_cli()
        except Exception as e:
            print(f"命令行模式执行失败: {e}")
            sys.exit(1)

if __name__ == "__main__":
    # 添加当前目录到 Python 路径
    current_dir = Path(__file__).parent
    if str(current_dir) not in sys.path:
        sys.path.insert(0, str(current_dir))
    
    main()
