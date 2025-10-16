#!/usr/bin/env python3
"""
MarkItDown GUI 启动器
专门用于生成exe文件的GUI启动脚本，不显示控制台窗口
"""

import sys
import os
from pathlib import Path

def main():
    """GUI模式主入口"""
    try:
        # 添加当前目录到 Python 路径
        current_dir = Path(__file__).parent
        if str(current_dir) not in sys.path:
            sys.path.insert(0, str(current_dir))
        
        # 导入并启动GUI
        from gui_interface import run_gui
        
        # 启动GUI界面
        run_gui()
        
    except ImportError as e:
        import tkinter as tk
        from tkinter import messagebox
        
        # 创建隐藏的根窗口
        root = tk.Tk()
        root.withdraw()
        
        # 显示错误消息
        messagebox.showerror(
            "导入错误", 
            f"无法导入必要的模块: {e}\n\n请确保所有依赖包已正确安装。"
        )
        root.destroy()
        sys.exit(1)
        
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        
        # 创建隐藏的根窗口
        root = tk.Tk()
        root.withdraw()
        
        # 显示错误消息
        messagebox.showerror(
            "启动错误", 
            f"GUI启动失败: {e}\n\n请检查程序配置。"
        )
        root.destroy()
        sys.exit(1)

if __name__ == "__main__":
    main()
