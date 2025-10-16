#!/usr/bin/env python3
"""
MarkItDown 核心转换模块
包含单文件和批量转换的核心功能
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
import concurrent.futures
from threading import Lock

try:
    from markitdown import MarkItDown
    from colorama import init, Fore, Style
    from tqdm import tqdm
    # 导入PDF颜色修复模块
    from pdf_color_fix import apply_pdf_color_fixes
except ImportError as e:
    print(f"导入错误: {e}")
    print("请先运行 'python install.py' 安装依赖")
    raise

# 初始化 colorama
init(autoreset=True)

# 应用PDF颜色修复
apply_pdf_color_fixes()

logger = logging.getLogger(__name__)

class UnifiedConverter:
    """统一转换器类 - 支持单文件和批量转换"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化转换器"""
        self.config = config or {}
        self.supported_formats = {
            '.pdf', '.docx', '.doc', '.pptx', '.ppt', 
            '.xlsx', '.xls', '.csv', '.html', '.htm',
            '.txt', '.json', '.xml', '.zip', '.epub',
            '.jpg', '.jpeg', '.png', '.gif', '.bmp',
            '.wav', '.mp3'
        }
        
        # 批量转换统计信息
        self.stats = {
            'total_files': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'start_time': None,
            'end_time': None
        }
        
        # 线程锁
        self.stats_lock = Lock()
        
        # 初始化 MarkItDown
        self.md = self._init_markitdown()
    
    def _init_markitdown(self) -> MarkItDown:
        """初始化 MarkItDown 实例"""
        kwargs = {}
        
        # Azure Document Intelligence 配置
        if self.config.get('use_azure_doc_intel'):
            endpoint = self.config.get('azure_doc_intel_endpoint')
            if endpoint:
                kwargs['docintel_endpoint'] = endpoint
                logger.info("启用 Azure Document Intelligence")
        
        # LLM 配置（用于图像描述）
        if self.config.get('use_llm_for_images'):
            llm_client = self.config.get('llm_client')
            llm_model = self.config.get('llm_model', 'gpt-4o')
            if llm_client:
                kwargs['llm_client'] = llm_client
                kwargs['llm_model'] = llm_model
                logger.info(f"启用 LLM 图像描述: {llm_model}")
        
        # 插件配置
        enable_plugins = self.config.get('enable_plugins', False)
        kwargs['enable_plugins'] = enable_plugins
        
        return MarkItDown(**kwargs)
    
    def is_supported_format(self, file_path: Path) -> bool:
        """检查文件格式是否支持"""
        return file_path.suffix.lower() in self.supported_formats
    
    def _generate_metadata_header(self, input_path: Path, mode: str = "single") -> str:
        """生成 Markdown 元数据头部"""
        metadata = {
            'source_file': str(input_path),
            'converted_at': datetime.now().isoformat(),
            'file_size': input_path.stat().st_size,
            'converter': f'Microsoft MarkItDown ({mode})'
        }
        
        header = "---\n"
        for key, value in metadata.items():
            header += f"{key}: {value}\n"
        header += "---\n\n"
        
        return header
    
    # 单文件转换功能
    def convert_single_file(self, input_path: Path, output_path: Optional[Path] = None) -> bool:
        """转换单个文件"""
        if not input_path.exists():
            logger.error(f"输入文件不存在: {input_path}")
            return False
        
        if not self.is_supported_format(input_path):
            logger.error(f"不支持的文件格式: {input_path.suffix}")
            return False
        
        # 确定输出路径
        if output_path is None:
            output_path = input_path.with_suffix('.md')
        
        try:
            logger.info(f"开始转换: {input_path}")
            
            # 执行转换
            result = self.md.convert(str(input_path))
            
            # 保存结果
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                # 添加元数据头部
                f.write(self._generate_metadata_header(input_path, "single"))
                f.write(result.text_content)
            
            logger.info(f"转换完成: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"转换失败 {input_path}: {e}")
            return False
    
    def convert_url(self, url: str, output_path: Path) -> bool:
        """转换 URL（如 YouTube 视频）"""
        try:
            logger.info(f"开始转换 URL: {url}")
            
            result = self.md.convert(url)
            
            # 保存结果
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"# 来源: {url}\n\n")
                f.write(f"转换时间: {datetime.now().isoformat()}\n\n")
                f.write("---\n\n")
                f.write(result.text_content)
            
            logger.info(f"URL 转换完成: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"URL 转换失败 {url}: {e}")
            return False
    
    # 批量转换功能
    def find_files(self, input_path: Path, recursive: bool = True) -> List[Path]:
        """查找支持的文件"""
        files = []
        
        if input_path.is_file():
            if self.is_supported_format(input_path):
                files.append(input_path)
            else:
                logger.warning(f"不支持的文件格式: {input_path}")
        elif input_path.is_dir():
            pattern = "**/*" if recursive else "*"
            for file_path in input_path.glob(pattern):
                if file_path.is_file() and self.is_supported_format(file_path):
                    files.append(file_path)
        
        return sorted(files)
    
    def _convert_batch_file(self, input_path: Path, output_dir: Path, 
                          preserve_structure: bool = True) -> bool:
        """批量转换中的单个文件处理"""
        try:
            # 确定输出路径
            if preserve_structure:
                # 保持目录结构
                relative_path = input_path.relative_to(input_path.parents[len(input_path.parents)-1])
                output_path = output_dir / relative_path.with_suffix('.md')
            else:
                # 平铺到输出目录
                output_path = output_dir / f"{input_path.stem}.md"
            
            # 检查是否需要跳过
            if output_path.exists() and not self.config.get('overwrite', False):
                logger.info(f"跳过已存在的文件: {output_path}")
                with self.stats_lock:
                    self.stats['skipped'] += 1
                return True
            
            # 执行转换
            result = self.md.convert(str(input_path))
            
            # 保存结果
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                # 添加元数据头部
                f.write(self._generate_metadata_header(input_path, "batch"))
                f.write(result.text_content)
            
            logger.info(f"转换完成: {input_path} -> {output_path}")
            
            with self.stats_lock:
                self.stats['successful'] += 1
            
            return True
            
        except Exception as e:
            logger.error(f"转换失败 {input_path}: {e}")
            
            with self.stats_lock:
                self.stats['failed'] += 1
            
            return False
    
    def convert_batch(self, input_path: Path, output_dir: Path, 
                     max_workers: int = 4, recursive: bool = True,
                     preserve_structure: bool = True, 
                     show_progress: bool = True) -> Dict[str, Any]:
        """批量转换文件"""
        
        # 重置统计信息
        self.stats = {
            'total_files': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'start_time': datetime.now(),
            'end_time': None
        }
        
        # 查找文件
        if show_progress:
            print(f"{Fore.CYAN}正在扫描文件...")
        files = self.find_files(input_path, recursive)
        self.stats['total_files'] = len(files)
        
        if not files:
            if show_progress:
                print(f"{Fore.YELLOW}未找到支持的文件")
            return self.stats
        
        if show_progress:
            print(f"{Fore.GREEN}找到 {len(files)} 个支持的文件")
        
        # 创建输出目录
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 并行转换
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交任务
            futures = {
                executor.submit(self._convert_batch_file, file_path, output_dir, preserve_structure): file_path
                for file_path in files
            }
            
            # 显示进度
            if show_progress:
                with tqdm(total=len(files), desc="转换进度", unit="文件") as pbar:
                    for future in concurrent.futures.as_completed(futures):
                        file_path = futures[future]
                        try:
                            success = future.result()
                            if success:
                                pbar.set_postfix({"成功": self.stats['successful'], 
                                               "失败": self.stats['failed'],
                                               "跳过": self.stats['skipped']})
                        except Exception as e:
                            logger.error(f"处理文件时出错 {file_path}: {e}")
                            with self.stats_lock:
                                self.stats['failed'] += 1
                        
                        pbar.update(1)
            else:
                # 不显示进度条，静默处理
                for future in concurrent.futures.as_completed(futures):
                    file_path = futures[future]
                    try:
                        future.result()
                    except Exception as e:
                        logger.error(f"处理文件时出错 {file_path}: {e}")
                        with self.stats_lock:
                            self.stats['failed'] += 1
        
        self.stats['end_time'] = datetime.now()
        return self.stats
    
    def generate_report(self, output_dir: Path) -> str:
        """生成转换报告"""
        report_path = output_dir / "conversion_report.md"
        
        duration = self.stats['end_time'] - self.stats['start_time']
        
        report_content = f"""# 批量转换报告

## 转换统计

- **开始时间**: {self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}
- **结束时间**: {self.stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')}
- **总耗时**: {duration}
- **总文件数**: {self.stats['total_files']}
- **成功转换**: {self.stats['successful']}
- **转换失败**: {self.stats['failed']}
- **跳过文件**: {self.stats['skipped']}
- **成功率**: {(self.stats['successful'] / max(self.stats['total_files'], 1) * 100):.1f}%

## 配置信息

```json
{json.dumps(self.config, indent=2, ensure_ascii=False)}
```

## 支持的文件格式

{', '.join(sorted(self.supported_formats))}

---
*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return str(report_path)

def load_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    """加载配置文件"""
    if config_path is None:
        config_path = Path(__file__).parent / "config.json"
    
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"配置文件加载失败: {e}")
    
    return {}
