#!/usr/bin/env python3
"""
MarkItDown 命令行接口模块
提供命令行参数解析和处理
"""

import argparse
import sys
import logging
from pathlib import Path
from datetime import datetime

try:
    from core_converter import UnifiedConverter, load_config
    from colorama import init, Fore, Style
except ImportError as e:
    print(f"导入错误: {e}")
    print("请先运行 'python install.py' 安装依赖")
    sys.exit(1)

# 初始化 colorama
init(autoreset=True)

def setup_logging(verbose: bool = False):
    """设置日志"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('unified_converter.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def run_single_conversion(args, config):
    """运行单文件转换"""
    converter = UnifiedConverter(config)
    
    input_path = args.input_file
    output_path = args.output
    
    print(f"{Fore.CYAN}开始单文件转换...")
    print(f"输入: {input_path}")
    print(f"输出: {output_path}")
    
    success = converter.convert_single_file(input_path, output_path)
    
    if success:
        print(f"{Fore.GREEN}✓ 转换成功: {input_path.name} -> {output_path.name}")
        print(f"\n{Fore.GREEN}🎉 转换完成！")
        return True
    else:
        print(f"{Fore.RED}✗ 转换失败: {input_path.name}")
        print(f"\n{Fore.RED}❌ 转换失败，请查看日志了解详情")
        return False

def run_url_conversion(args, config):
    """运行URL转换"""
    converter = UnifiedConverter(config)
    
    url = args.url
    output_path = args.output or Path(f"url_content_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
    
    print(f"{Fore.CYAN}开始URL转换...")
    print(f"URL: {url}")
    print(f"输出: {output_path}")
    
    success = converter.convert_url(url, output_path)
    
    if success:
        print(f"{Fore.GREEN}✓ URL转换成功")
        print(f"\n{Fore.GREEN}🎉 转换完成！")
        return True
    else:
        print(f"{Fore.RED}✗ URL转换失败")
        print(f"\n{Fore.RED}❌ 转换失败，请查看日志了解详情")
        return False

def run_batch_conversion(args, config):
    """运行批量转换"""
    converter = UnifiedConverter(config)
    
    input_path = args.input_path
    output_dir = args.output
    
    print(f"{Fore.CYAN}开始批量转换...")
    print(f"输入: {input_path}")
    print(f"输出: {output_dir}")
    print(f"工作线程: {args.workers}")
    print(f"递归处理: {not args.no_recursive}")
    print(f"保持结构: {not args.flat}")
    
    stats = converter.convert_batch(
        input_path=input_path,
        output_dir=output_dir,
        max_workers=args.workers,
        recursive=not args.no_recursive,
        preserve_structure=not args.flat,
        show_progress=True
    )
    
    # 生成报告
    report_path = converter.generate_report(output_dir)
    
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
    print(f"{Fore.CYAN}转换报告: {report_path}")
    
    success = stats['successful'] > 0
    if not success and stats['failed'] > 0:
        print(f"\n{Fore.YELLOW}请查看日志文件了解失败详情: unified_converter.log")
        return False
    
    return True

def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="Microsoft MarkItDown 统一文件转换器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
转换模式:
  单文件转换: python unified_converter.py single input.pdf -o output.md
  批量转换:   python unified_converter.py batch documents/ -o output/
  URL转换:    python unified_converter.py url --url https://example.com

支持的文件格式:
  文档: PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS
  网页: HTML, HTM
  文本: TXT, CSV, JSON, XML
  图像: JPG, JPEG, PNG, GIF, BMP
  音频: WAV, MP3
  其他: ZIP, EPUB

使用示例:
  python unified_converter.py single document.pdf
  python unified_converter.py batch documents/ -o output/ --workers 8
  python unified_converter.py url --url "https://www.youtube.com/watch?v=xxx"
        """
    )
    
    # 添加模式选择
    subparsers = parser.add_subparsers(dest='mode', help='转换模式')
    
    # 单文件转换模式
    single_parser = subparsers.add_parser('single', help='单文件转换')
    single_parser.add_argument('input_file', type=Path, help='要转换的输入文件')
    single_parser.add_argument('-o', '--output', type=Path, help='输出文件路径（默认为输入文件名.md）')
    
    # 批量转换模式
    batch_parser = subparsers.add_parser('batch', help='批量转换')
    batch_parser.add_argument('input_path', type=Path, help='输入文件或文件夹路径')
    batch_parser.add_argument('-o', '--output', type=Path, required=True, help='输出文件夹路径')
    batch_parser.add_argument('--workers', type=int, default=4, help='并行工作线程数（默认: 4）')
    batch_parser.add_argument('--no-recursive', action='store_true', help='不递归处理子文件夹')
    batch_parser.add_argument('--flat', action='store_true', help='平铺输出，不保持目录结构')
    batch_parser.add_argument('--overwrite', action='store_true', help='覆盖已存在的输出文件')
    
    # URL转换模式
    url_parser = subparsers.add_parser('url', help='URL转换')
    url_parser.add_argument('--url', type=str, required=True, help='要转换的 URL（如 YouTube 视频）')
    url_parser.add_argument('-o', '--output', type=Path, help='输出文件路径')
    
    # 通用配置参数
    for subparser in [single_parser, batch_parser, url_parser]:
        subparser.add_argument('--config', type=Path, help='配置文件路径')
        subparser.add_argument('--azure-endpoint', type=str, help='Azure Document Intelligence 端点')
        subparser.add_argument('--enable-plugins', action='store_true', help='启用第三方插件')
        subparser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    
    return parser

def run_cli():
    """运行命令行界面"""
    parser = create_parser()
    args = parser.parse_args()
    
    # 如果没有指定模式，显示帮助
    if not args.mode:
        parser.print_help()
        return
    
    # 设置日志
    setup_logging(args.verbose)
    
    # 加载配置
    config = load_config(args.config)
    
    # 命令行参数覆盖配置文件
    if hasattr(args, 'azure_endpoint') and args.azure_endpoint:
        config['use_azure_doc_intel'] = True
        config['azure_doc_intel_endpoint'] = args.azure_endpoint
    
    if hasattr(args, 'enable_plugins') and args.enable_plugins:
        config['enable_plugins'] = True
    
    if hasattr(args, 'overwrite') and args.overwrite:
        config['overwrite'] = True
    
    # 根据模式执行相应的转换
    success = False
    
    try:
        if args.mode == 'single':
            # 检查输入文件
            if not args.input_file.exists():
                print(f"{Fore.RED}错误: 输入文件不存在: {args.input_file}")
                sys.exit(1)
            
            # 设置默认输出路径
            if not args.output:
                args.output = args.input_file.with_suffix('.md')
            
            success = run_single_conversion(args, config)
        
        elif args.mode == 'batch':
            # 检查输入路径
            if not args.input_path.exists():
                print(f"{Fore.RED}错误: 输入路径不存在: {args.input_path}")
                sys.exit(1)
            
            success = run_batch_conversion(args, config)
        
        elif args.mode == 'url':
            success = run_url_conversion(args, config)
    
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"{Fore.RED}程序异常: {e}")
        sys.exit(1)
    
    # 退出码
    sys.exit(0 if success else 1)
