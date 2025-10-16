#!/usr/bin/env python3
"""
MarkItDown GUI 界面模块
提供图形用户界面
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
from pathlib import Path
from datetime import datetime
import logging
import queue

try:
    from core_converter import UnifiedConverter, load_config
    from colorama import Fore
except ImportError as e:
    print(f"导入错误: {e}")
    raise

class ConverterGUI:
    """MarkItDown GUI 界面"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("MarkItDown 文件转换工具")
        self.root.geometry("800x600")
        
        # 配置和转换器
        self.config = load_config()
        self.converter = None
        
        # 日志队列
        self.log_queue = queue.Queue()
        
        # 创建界面
        self.create_widgets()
        
        # 设置日志处理
        self.setup_logging()
        
        # 启动日志更新
        self.update_log_display()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 模式选择
        mode_frame = ttk.LabelFrame(main_frame, text="转换模式", padding="5")
        mode_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.mode_var = tk.StringVar(value="single")
        ttk.Radiobutton(mode_frame, text="单文件转换", variable=self.mode_var, 
                       value="single", command=self.on_mode_change).grid(row=0, column=0, padx=(0, 20))
        ttk.Radiobutton(mode_frame, text="批量转换", variable=self.mode_var, 
                       value="batch", command=self.on_mode_change).grid(row=0, column=1, padx=(0, 20))
        ttk.Radiobutton(mode_frame, text="URL转换", variable=self.mode_var, 
                       value="url", command=self.on_mode_change).grid(row=0, column=2)
        
        # 输入区域
        input_frame = ttk.LabelFrame(main_frame, text="输入", padding="5")
        input_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(1, weight=1)
        
        ttk.Label(input_frame, text="输入路径:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.input_var = tk.StringVar()
        self.input_entry = ttk.Entry(input_frame, textvariable=self.input_var)
        self.input_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        self.browse_btn = ttk.Button(input_frame, text="浏览", command=self.browse_input)
        self.browse_btn.grid(row=0, column=2)
        
        # 输出区域
        output_frame = ttk.LabelFrame(main_frame, text="输出", padding="5")
        output_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="输出路径:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.output_var = tk.StringVar()
        ttk.Entry(output_frame, textvariable=self.output_var).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(output_frame, text="浏览", command=self.browse_output).grid(row=0, column=2)
        
        # 批量转换选项
        self.batch_frame = ttk.LabelFrame(main_frame, text="批量转换选项", padding="5")
        self.batch_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.batch_frame.columnconfigure(1, weight=1)
        
        ttk.Label(self.batch_frame, text="并行线程数:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.workers_var = tk.StringVar(value="4")
        ttk.Entry(self.batch_frame, textvariable=self.workers_var, width=10).grid(row=0, column=1, sticky=tk.W)
        
        self.recursive_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.batch_frame, text="递归处理子文件夹", 
                       variable=self.recursive_var).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))
        
        self.preserve_structure_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.batch_frame, text="保持目录结构", 
                       variable=self.preserve_structure_var).grid(row=2, column=0, columnspan=2, sticky=tk.W)
        
        self.overwrite_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.batch_frame, text="覆盖已存在文件", 
                       variable=self.overwrite_var).grid(row=3, column=0, columnspan=2, sticky=tk.W)
        
        # 高级选项
        advanced_frame = ttk.LabelFrame(main_frame, text="高级选项", padding="5")
        advanced_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.azure_var = tk.BooleanVar()
        ttk.Checkbutton(advanced_frame, text="启用 Azure Document Intelligence", 
                       variable=self.azure_var).grid(row=0, column=0, sticky=tk.W)
        
        self.plugins_var = tk.BooleanVar()
        ttk.Checkbutton(advanced_frame, text="启用第三方插件", 
                       variable=self.plugins_var).grid(row=1, column=0, sticky=tk.W)
        
        # 控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=(0, 10))
        
        self.convert_btn = ttk.Button(button_frame, text="开始转换", command=self.start_conversion)
        self.convert_btn.grid(row=0, column=0, padx=(0, 10))
        
        ttk.Button(button_frame, text="清空日志", command=self.clear_log).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(button_frame, text="退出", command=self.root.quit).grid(row=0, column=2)
        
        # 进度条
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 日志显示
        log_frame = ttk.LabelFrame(main_frame, text="转换日志", padding="5")
        log_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, state=tk.DISABLED)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 初始化界面状态
        self.on_mode_change()
    
    def on_mode_change(self):
        """模式切换时的界面更新"""
        mode = self.mode_var.get()
        
        if mode == "batch":
            # 显示批量转换选项
            self.batch_frame.grid()
        else:
            # 隐藏批量转换选项
            self.batch_frame.grid_remove()
    
    def browse_input(self):
        """浏览输入文件/文件夹"""
        mode = self.mode_var.get()
        
        if mode == "single":
            filename = filedialog.askopenfilename(
                title="选择要转换的文件",
                filetypes=[
                    ("所有支持格式", "*.pdf;*.docx;*.doc;*.pptx;*.ppt;*.xlsx;*.xls;*.csv;*.html;*.htm;*.txt;*.json;*.xml;*.zip;*.epub;*.jpg;*.jpeg;*.png;*.gif;*.bmp;*.wav;*.mp3"),
                    ("PDF文件", "*.pdf"),
                    ("Word文档", "*.docx;*.doc"),
                    ("PowerPoint", "*.pptx;*.ppt"),
                    ("Excel文件", "*.xlsx;*.xls"),
                    ("所有文件", "*.*")
                ]
            )
            if filename:
                self.input_var.set(filename)
                # 自动设置输出路径
                if not self.output_var.get():
                    output_path = Path(filename).with_suffix('.md')
                    self.output_var.set(str(output_path))
        
        elif mode == "batch":
            dirname = filedialog.askdirectory(title="选择要转换的文件夹")
            if dirname:
                self.input_var.set(dirname)
                # 自动设置输出路径
                if not self.output_var.get():
                    output_path = Path(dirname).parent / f"{Path(dirname).name}_markdown"
                    self.output_var.set(str(output_path))
    
    def browse_output(self):
        """浏览输出路径"""
        mode = self.mode_var.get()
        
        if mode == "single":
            filename = filedialog.asksaveasfilename(
                title="保存转换结果",
                defaultextension=".md",
                filetypes=[("Markdown文件", "*.md"), ("所有文件", "*.*")]
            )
            if filename:
                self.output_var.set(filename)
        else:
            dirname = filedialog.askdirectory(title="选择输出文件夹")
            if dirname:
                self.output_var.set(dirname)
    
    def setup_logging(self):
        """设置日志处理"""
        # 创建自定义日志处理器
        handler = QueueHandler(self.log_queue)
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        
        # 添加到根日志记录器
        logging.getLogger().addHandler(handler)
        logging.getLogger().setLevel(logging.INFO)
    
    def update_log_display(self):
        """更新日志显示"""
        try:
            while True:
                record = self.log_queue.get_nowait()
                self.log_text.config(state=tk.NORMAL)
                self.log_text.insert(tk.END, record + '\n')
                self.log_text.see(tk.END)
                self.log_text.config(state=tk.DISABLED)
        except queue.Empty:
            pass
        
        # 每100ms检查一次
        self.root.after(100, self.update_log_display)
    
    def clear_log(self):
        """清空日志"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def log_message(self, message):
        """添加日志消息"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.log_queue.put(f"{timestamp} - INFO - {message}")
    
    def start_conversion(self):
        """开始转换（在后台线程中执行）"""
        # 验证输入
        if not self.input_var.get():
            messagebox.showerror("错误", "请选择输入文件或文件夹")
            return
        
        if not self.output_var.get():
            messagebox.showerror("错误", "请选择输出路径")
            return
        
        # 禁用转换按钮，显示进度条
        self.convert_btn.config(state=tk.DISABLED)
        self.progress.start()
        
        # 在后台线程中执行转换
        thread = threading.Thread(target=self.perform_conversion)
        thread.daemon = True
        thread.start()
    
    def perform_conversion(self):
        """执行转换（后台线程）"""
        try:
            # 准备配置
            config = self.config.copy()
            config['use_azure_doc_intel'] = self.azure_var.get()
            config['enable_plugins'] = self.plugins_var.get()
            config['overwrite'] = self.overwrite_var.get()
            
            # 创建转换器
            self.converter = UnifiedConverter(config)
            
            mode = self.mode_var.get()
            input_path = Path(self.input_var.get())
            output_path = Path(self.output_var.get())
            
            self.log_message(f"开始{mode}转换...")
            self.log_message(f"输入: {input_path}")
            self.log_message(f"输出: {output_path}")
            
            success = False
            
            if mode == "single":
                success = self.converter.convert_single_file(input_path, output_path)
                if success:
                    self.log_message("✓ 单文件转换完成")
                else:
                    self.log_message("✗ 单文件转换失败")
            
            elif mode == "batch":
                workers = int(self.workers_var.get()) if self.workers_var.get().isdigit() else 4
                recursive = self.recursive_var.get()
                preserve_structure = self.preserve_structure_var.get()
                
                stats = self.converter.convert_batch(
                    input_path=input_path,
                    output_dir=output_path,
                    max_workers=workers,
                    recursive=recursive,
                    preserve_structure=preserve_structure,
                    show_progress=False  # GUI中不显示命令行进度条
                )
                
                # 生成报告
                report_path = self.converter.generate_report(output_path)
                
                self.log_message("=" * 40)
                self.log_message("批量转换完成！")
                self.log_message("=" * 40)
                self.log_message(f"✓ 成功转换: {stats['successful']} 个文件")
                if stats['failed'] > 0:
                    self.log_message(f"✗ 转换失败: {stats['failed']} 个文件")
                if stats['skipped'] > 0:
                    self.log_message(f"⊘ 跳过文件: {stats['skipped']} 个文件")
                
                duration = stats['end_time'] - stats['start_time']
                self.log_message(f"总耗时: {duration}")
                self.log_message(f"转换报告: {report_path}")
                
                success = stats['successful'] > 0
            
            elif mode == "url":
                url = self.input_var.get()
                success = self.converter.convert_url(url, output_path)
                if success:
                    self.log_message("✓ URL转换完成")
                else:
                    self.log_message("✗ URL转换失败")
            
            # 显示结果
            if success:
                self.root.after(0, lambda: messagebox.showinfo("完成", "转换完成！"))
            else:
                self.root.after(0, lambda: messagebox.showerror("失败", "转换失败，请查看日志"))
        
        except Exception as e:
            self.log_message(f"转换过程中出现错误: {e}")
            self.root.after(0, lambda: messagebox.showerror("错误", f"转换过程中出现错误: {e}"))
        
        finally:
            # 恢复界面状态
            self.root.after(0, self.conversion_finished)
    
    def conversion_finished(self):
        """转换完成后的界面恢复"""
        self.progress.stop()
        self.convert_btn.config(state=tk.NORMAL)
    
    def run(self):
        """运行GUI"""
        self.root.mainloop()

class QueueHandler(logging.Handler):
    """自定义日志处理器，将日志消息放入队列"""
    
    def __init__(self, log_queue):
        super().__init__()
        self.log_queue = log_queue
    
    def emit(self, record):
        self.log_queue.put(self.format(record))

def run_gui():
    """启动GUI界面"""
    app = ConverterGUI()
    app.run()
