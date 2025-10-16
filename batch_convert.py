#!/usr/bin/env python3
"""
MarkItDown 批量文件转换器
支持批量转换文件夹中的多个文件
"""

import argparse
import sys
import os
from pathlib import Path
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
import concurrent.futures
from threading import Lock

try:
    from markitdown import MarkItDown
    from colorama import init, Fore, Style
    from tqdm import tqdm
except ImportError as e:
    print(f"导入错误: {e}")
    print("请先运行 'python install.py' 安装依赖")
    sys.exit(1)

# 初始化 colorama
init(autoreset=True)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('batch_convert.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BatchConverter:
    """批量转换器类"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化批量转换器"""
        self.config = config or {}
        self.supported_formats = {
            '.pdf', '.docx', '.doc', '.pptx', '.ppt', 
            '.xlsx', '.xls', '.csv', '.html', '.htm',
            '.txt', '.json', '.xml', '.zip', '.epub',
            '.jpg', '.jpeg', '.png', '.gif', '.bmp',
            '.wav', '.mp3'
        }
        
        # 统计信息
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
        
        # 插件配置
        enable_plugins = self.config.get('enable_plugins', False)
        kwargs['enable_plugins'] = enable_plugins
        
        return MarkItDown(**kwargs)
    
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
    
    def is_supported_format(self, file_path: Path) -> bool:
        """检查文件格式是否支持"""
        return file_path.suffix.lower() in self.supported_formats
    
    def convert_single_file(self, input_path: Path, output_dir: Path, 
                          preserve_structure: bool = True) -> bool:
        """转换单个文件"""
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
                f.write(self._generate_metadata_header(input_path))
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
    
    def _generate_metadata_header(self, input_path: Path) -> str:
        """生成 Markdown 元数据头部"""
        metadata = {
            'source_file': str(input_path),
            'converted_at': datetime.now().isoformat(),
            'file_size': input_path.stat().st_size,
            'converter': 'Microsoft MarkItDown (Batch)'
        }
        
        header = "---\n"
        for key, value in metadata.items():
            header += f"{key}: {value}\n"
        header += "---\n\n"
        
        return header
    
    def convert_batch(self, input_path: Path, output_dir: Path, 
                     max_workers: int = 4, recursive: bool = True,
                     preserve_structure: bool = True) -> Dict[str, Any]:
        """批量转换文件"""
        
        self.stats['start_time'] = datetime.now()
        
        # 查找文件
        print(f"{Fore.CYAN}正在扫描文件...")
        files = self.find_files(input_path, recursive)
        self.stats['total_files'] = len(files)
        
        if not files:
            print(f"{Fore.YELLOW}未找到支持的文件")
            return self.stats
        
        print(f"{Fore.GREEN}找到 {len(files)} 个支持的文件")
        
        # 创建输出目录
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 并行转换
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交任务
            futures = {
                executor.submit(self.convert_single_file, file_path, output_dir, preserve_structure): file_path
                for file_path in files
            }
            
            # 显示进度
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
        
        self.stats['end_time'] = datetime.now()
        return self.stats
    
    def generate_report(self, output_dir: Path) -> None:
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
        
        print(f"{Fore.CYAN}转换报告已保存: {report_path}")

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

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Microsoft MarkItDown 批量文件转换器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python batch_convert.py documents/ -o output/
  python batch_convert.py file.pdf -o output/ --workers 8
  python batch_convert.py folder/ -o output/ --no-recursive
  python batch_convert.py folder/ -o output/ --flat --overwrite
        """
    )
    
    # 输入输出参数
    parser.add_argument('input_path', type=Path, 
                       help='输入文件或文件夹路径')
    parser.add_argument('-o', '--output', type=Path, required=True,
                       help='输出文件夹路径')
    
    # 转换选项
    parser.add_argument('--workers', type=int, default=4,
                       help='并行工作线程数（默认: 4）')
    parser.add_argument('--no-recursive', action='store_true',
                       help='不递归处理子文件夹')
    parser.add_argument('--flat', action='store_true',
                       help='平铺输出，不保持目录结构')
    parser.add_argument('--overwrite', action='store_true',
                       help='覆盖已存在的输出文件')
    
    # 配置参数
    parser.add_argument('--config', type=Path, 
                       help='配置文件路径')
    parser.add_argument('--azure-endpoint', type=str,
                       help='Azure Document Intelligence 端点')
    parser.add_argument('--enable-plugins', action='store_true',
                       help='启用第三方插件')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='详细输出')
    
    args = parser.parse_args()
    
    # 设置日志级别
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # 检查输入路径
    if not args.input_path.exists():
        print(f"{Fore.RED}错误: 输入路径不存在: {args.input_path}")
        sys.exit(1)
    
    # 加载配置
    config = load_config(args.config)
    
    # 命令行参数覆盖配置文件
    if args.azure_endpoint:
        config['use_azure_doc_intel'] = True
        config['azure_doc_intel_endpoint'] = args.azure_endpoint
    
    if args.enable_plugins:
        config['enable_plugins'] = True
    
    if args.overwrite:
        config['overwrite'] = True
    
    # 创建批量转换器
    converter = BatchConverter(config)
    
    # 执行批量转换
    print(f"{Fore.CYAN}开始批量转换...")
    print(f"输入: {args.input_path}")
    print(f"输出: {args.output}")
    print(f"工作线程: {args.workers}")
    print(f"递归处理: {not args.no_recursive}")
    print(f"保持结构: {not args.flat}")
    
    stats = converter.convert_batch(
        input_path=args.input_path,
        output_dir=args.output,
        max_workers=args.workers,
        recursive=not args.no_recursive,
        preserve_structure=not args.flat
    )
    
    # 生成报告
    converter.generate_report(args.output)
    
    # 显示结果
    print(f"\n{Fore.CYAN}=" * 60)
    print(f"{Fore.CYAN}批量转换完成！")
    print(f"{Fore.CYAN}=" * 60)
    print(f"{Fore.GREEN}✓ 成功转换: {stats['successful']} 个文件")
    if stats['failed'] > 0:
        print(f"{Fore.RED}✗ 转换失败: {stats['failed']} 个文件")
    if stats['skipped'] > 0:
        print(f"{Fore.YELLOW}⊘ 跳过文件: {stats['skipped']} 个文件")
    
    duration = stats['end_time'] - stats['start_time']
    print(f"{Fore.CYAN}总耗时: {duration}")
    
    if stats['failed'] > 0:
        print(f"\n{Fore.YELLOW}请查看日志文件了解失败详情: batch_convert.log")
        sys.exit(1)

if __name__ == "__main__":
    main()
