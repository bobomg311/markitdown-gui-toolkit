#!/usr/bin/env python3
"""
MarkItDown 文件转换器
支持 PDF, Word, Excel, PowerPoint 等格式转换为 Markdown
"""

import argparse
import sys
import os
from pathlib import Path
import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any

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
        logging.FileHandler('converter.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MarkdownConverter:
    """Markdown 转换器类"""
    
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
    
    def convert_file(self, input_path: Path, output_path: Optional[Path] = None) -> bool:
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
            with tqdm(desc=f"转换 {input_path.name}", unit="file") as pbar:
                result = self.md.convert(str(input_path))
                pbar.update(1)
            
            # 保存结果
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                # 添加元数据头部
                f.write(self._generate_metadata_header(input_path))
                f.write(result.text_content)
            
            logger.info(f"转换完成: {output_path}")
            print(f"{Fore.GREEN}✓ 转换成功: {input_path.name} -> {output_path.name}")
            
            return True
            
        except Exception as e:
            logger.error(f"转换失败 {input_path}: {e}")
            print(f"{Fore.RED}✗ 转换失败: {input_path.name} - {e}")
            return False
    
    def _generate_metadata_header(self, input_path: Path) -> str:
        """生成 Markdown 元数据头部"""
        metadata = {
            'source_file': str(input_path),
            'converted_at': datetime.now().isoformat(),
            'file_size': input_path.stat().st_size,
            'converter': 'Microsoft MarkItDown'
        }
        
        header = "---\n"
        for key, value in metadata.items():
            header += f"{key}: {value}\n"
        header += "---\n\n"
        
        return header
    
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
            print(f"{Fore.GREEN}✓ URL 转换成功: {url}")
            
            return True
            
        except Exception as e:
            logger.error(f"URL 转换失败 {url}: {e}")
            print(f"{Fore.RED}✗ URL 转换失败: {url} - {e}")
            return False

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
        description="Microsoft MarkItDown 文件转换器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
支持的文件格式:
  文档: PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS
  网页: HTML, HTM
  文本: TXT, CSV, JSON, XML
  图像: JPG, JPEG, PNG, GIF, BMP
  音频: WAV, MP3
  其他: ZIP, EPUB

使用示例:
  python converter.py document.pdf
  python converter.py presentation.pptx -o output.md
  python converter.py --url https://www.youtube.com/watch?v=xxx
  python converter.py file.pdf --config custom_config.json
        """
    )
    
    # 输入参数
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('input_file', nargs='?', type=Path, 
                           help='要转换的输入文件')
    input_group.add_argument('--url', type=str, 
                           help='要转换的 URL（如 YouTube 视频）')
    
    # 输出参数
    parser.add_argument('-o', '--output', type=Path, 
                       help='输出文件路径（默认为输入文件名.md）')
    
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
    
    # 加载配置
    config = load_config(args.config)
    
    # 命令行参数覆盖配置文件
    if args.azure_endpoint:
        config['use_azure_doc_intel'] = True
        config['azure_doc_intel_endpoint'] = args.azure_endpoint
    
    if args.enable_plugins:
        config['enable_plugins'] = True
    
    # 创建转换器
    converter = MarkdownConverter(config)
    
    # 执行转换
    success = False
    
    if args.url:
        # URL 转换
        output_path = args.output or Path(f"url_content_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
        success = converter.convert_url(args.url, output_path)
    else:
        # 文件转换
        success = converter.convert_file(args.input_file, args.output)
    
    if success:
        print(f"\n{Fore.GREEN}🎉 转换完成！")
    else:
        print(f"\n{Fore.RED}❌ 转换失败，请查看日志了解详情")
        sys.exit(1)

if __name__ == "__main__":
    main()
