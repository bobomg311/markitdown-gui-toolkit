#!/usr/bin/env python3
"""
MarkItDown 快速启动脚本
提供简单的交互式界面来使用转换功能
"""

import sys
import os
from pathlib import Path
from typing import Optional

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
except ImportError:
    # 如果没有 colorama，使用空的颜色代码
    class Fore:
        GREEN = RED = YELLOW = CYAN = ""
    class Style:
        RESET_ALL = ""

def print_banner():
    """显示欢迎横幅"""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                    MarkItDown 文件转换工具                    ║
║                   基于微软开源 MarkItDown                     ║
╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}

{Fore.GREEN}支持格式:{Style.RESET_ALL} PDF, Word, Excel, PowerPoint, 图像, 音频等
{Fore.GREEN}功能特性:{Style.RESET_ALL} 单文件转换, 批量处理, URL转换, 插件支持
"""
    print(banner)

def check_installation():
    """检查安装状态"""
    try:
        import markitdown
        print(f"{Fore.GREEN}✓ MarkItDown 已安装 (版本: {markitdown.__version__}){Style.RESET_ALL}")
        return True
    except ImportError:
        print(f"{Fore.RED}✗ MarkItDown 未安装{Style.RESET_ALL}")
        return False

def install_dependencies():
    """安装依赖"""
    print(f"{Fore.YELLOW}正在安装 MarkItDown...{Style.RESET_ALL}")
    
    install_script = Path(__file__).parent / "install.py"
    if install_script.exists():
        os.system(f"python {install_script}")
    else:
        os.system("pip install 'markitdown[all]'")
    
    return check_installation()

def get_file_input() -> Optional[Path]:
    """获取用户输入的文件路径"""
    while True:
        file_input = input(f"\n{Fore.CYAN}请输入文件路径 (或 'q' 退出): {Style.RESET_ALL}").strip()
        
        if file_input.lower() == 'q':
            return None
        
        if not file_input:
            print(f"{Fore.YELLOW}请输入有效的文件路径{Style.RESET_ALL}")
            continue
        
        # 处理引号
        file_input = file_input.strip('"\'')
        file_path = Path(file_input)
        
        if not file_path.exists():
            print(f"{Fore.RED}文件不存在: {file_path}{Style.RESET_ALL}")
            continue
        
        if file_path.is_dir():
            return file_path
        
        # 检查文件格式
        supported_formats = {
            '.pdf', '.docx', '.doc', '.pptx', '.ppt', 
            '.xlsx', '.xls', '.csv', '.html', '.htm',
            '.txt', '.json', '.xml', '.zip', '.epub',
            '.jpg', '.jpeg', '.png', '.gif', '.bmp',
            '.wav', '.mp3'
        }
        
        if file_path.suffix.lower() not in supported_formats:
            print(f"{Fore.YELLOW}警告: 文件格式 {file_path.suffix} 可能不被支持{Style.RESET_ALL}")
            confirm = input(f"{Fore.CYAN}是否继续? (y/N): {Style.RESET_ALL}").strip().lower()
            if confirm not in ['y', 'yes']:
                continue
        
        return file_path

def get_output_path(input_path: Path) -> Path:
    """获取输出路径"""
    if input_path.is_dir():
        default_output = input_path.parent / f"{input_path.name}_markdown"
    else:
        default_output = input_path.with_suffix('.md')
    
    output_input = input(f"\n{Fore.CYAN}输出路径 (默认: {default_output}): {Style.RESET_ALL}").strip()
    
    if not output_input:
        return default_output
    
    return Path(output_input.strip('"\''))

def convert_single_file():
    """单文件转换模式"""
    print(f"\n{Fore.CYAN}=== 单文件转换模式 ==={Style.RESET_ALL}")
    
    input_path = get_file_input()
    if input_path is None:
        return
    
    if input_path.is_dir():
        print(f"{Fore.YELLOW}检测到文件夹，建议使用批量转换模式{Style.RESET_ALL}")
        return
    
    output_path = get_output_path(input_path)
    
    print(f"\n{Fore.CYAN}开始转换...{Style.RESET_ALL}")
    print(f"输入: {input_path}")
    print(f"输出: {output_path}")
    
    # 执行转换
    converter_script = Path(__file__).parent / "converter.py"
    cmd = f'python "{converter_script}" "{input_path}" -o "{output_path}"'
    
    result = os.system(cmd)
    
    if result == 0:
        print(f"\n{Fore.GREEN}✓ 转换完成！{Style.RESET_ALL}")
        print(f"输出文件: {output_path}")
    else:
        print(f"\n{Fore.RED}✗ 转换失败{Style.RESET_ALL}")

def convert_batch():
    """批量转换模式"""
    print(f"\n{Fore.CYAN}=== 批量转换模式 ==={Style.RESET_ALL}")
    
    input_path = get_file_input()
    if input_path is None:
        return
    
    if not input_path.is_dir():
        print(f"{Fore.YELLOW}单个文件建议使用单文件转换模式{Style.RESET_ALL}")
        confirm = input(f"{Fore.CYAN}是否继续批量转换? (y/N): {Style.RESET_ALL}").strip().lower()
        if confirm not in ['y', 'yes']:
            return
    
    output_path = get_output_path(input_path)
    
    # 获取额外选项
    print(f"\n{Fore.CYAN}批量转换选项:{Style.RESET_ALL}")
    
    workers = input(f"并行线程数 (默认: 4): ").strip()
    workers = int(workers) if workers.isdigit() else 4
    
    recursive = input(f"递归处理子文件夹? (Y/n): ").strip().lower()
    recursive_flag = "" if recursive in ['', 'y', 'yes'] else "--no-recursive"
    
    flat = input(f"平铺输出 (不保持目录结构)? (y/N): ").strip().lower()
    flat_flag = "--flat" if flat in ['y', 'yes'] else ""
    
    overwrite = input(f"覆盖已存在文件? (y/N): ").strip().lower()
    overwrite_flag = "--overwrite" if overwrite in ['y', 'yes'] else ""
    
    print(f"\n{Fore.CYAN}开始批量转换...{Style.RESET_ALL}")
    print(f"输入: {input_path}")
    print(f"输出: {output_path}")
    print(f"线程数: {workers}")
    
    # 执行批量转换
    batch_script = Path(__file__).parent / "batch_convert.py"
    cmd = f'python "{batch_script}" "{input_path}" -o "{output_path}" --workers {workers} {recursive_flag} {flat_flag} {overwrite_flag}'.strip()
    
    result = os.system(cmd)
    
    if result == 0:
        print(f"\n{Fore.GREEN}✓ 批量转换完成！{Style.RESET_ALL}")
        print(f"输出目录: {output_path}")
    else:
        print(f"\n{Fore.RED}✗ 批量转换失败{Style.RESET_ALL}")

def convert_url():
    """URL 转换模式"""
    print(f"\n{Fore.CYAN}=== URL 转换模式 ==={Style.RESET_ALL}")
    
    url = input(f"{Fore.CYAN}请输入 URL (或 'q' 退出): {Style.RESET_ALL}").strip()
    
    if url.lower() == 'q':
        return
    
    if not url.startswith(('http://', 'https://')):
        print(f"{Fore.RED}请输入有效的 URL (以 http:// 或 https:// 开头){Style.RESET_ALL}")
        return
    
    output_name = input(f"{Fore.CYAN}输出文件名 (默认: url_content.md): {Style.RESET_ALL}").strip()
    if not output_name:
        output_name = "url_content.md"
    
    if not output_name.endswith('.md'):
        output_name += '.md'
    
    output_path = Path(output_name)
    
    print(f"\n{Fore.CYAN}开始转换 URL...{Style.RESET_ALL}")
    print(f"URL: {url}")
    print(f"输出: {output_path}")
    
    # 执行 URL 转换
    converter_script = Path(__file__).parent / "converter.py"
    cmd = f'python "{converter_script}" --url "{url}" -o "{output_path}"'
    
    result = os.system(cmd)
    
    if result == 0:
        print(f"\n{Fore.GREEN}✓ URL 转换完成！{Style.RESET_ALL}")
        print(f"输出文件: {output_path}")
    else:
        print(f"\n{Fore.RED}✗ URL 转换失败{Style.RESET_ALL}")

def run_tests():
    """运行测试"""
    print(f"\n{Fore.CYAN}=== 运行功能测试 ==={Style.RESET_ALL}")
    
    test_script = Path(__file__).parent / "examples" / "test_converter.py"
    
    if not test_script.exists():
        print(f"{Fore.RED}测试脚本不存在: {test_script}{Style.RESET_ALL}")
        return
    
    print(f"运行测试脚本: {test_script}")
    result = os.system(f'python "{test_script}"')
    
    if result == 0:
        print(f"\n{Fore.GREEN}✓ 测试完成{Style.RESET_ALL}")
    else:
        print(f"\n{Fore.RED}✗ 测试失败{Style.RESET_ALL}")

def show_help():
    """显示帮助信息"""
    help_text = f"""
{Fore.CYAN}=== 使用帮助 ==={Style.RESET_ALL}

{Fore.GREEN}1. 单文件转换{Style.RESET_ALL}
   - 选择一个文件进行转换
   - 支持 PDF, Word, Excel, PowerPoint 等格式
   - 输出为 Markdown 格式

{Fore.GREEN}2. 批量转换{Style.RESET_ALL}
   - 选择一个文件夹进行批量转换
   - 可以递归处理子文件夹
   - 支持并行处理提高速度

{Fore.GREEN}3. URL 转换{Style.RESET_ALL}
   - 转换网页内容或 YouTube 视频
   - 需要网络连接
   - 输出为 Markdown 格式

{Fore.GREEN}4. 功能测试{Style.RESET_ALL}
   - 运行内置测试验证功能
   - 检查安装和配置是否正确

{Fore.GREEN}支持的文件格式:{Style.RESET_ALL}
   PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS, CSV,
   HTML, HTM, TXT, JSON, XML, ZIP, EPUB,
   JPG, JPEG, PNG, GIF, BMP, WAV, MP3

{Fore.GREEN}高级功能:{Style.RESET_ALL}
   - Azure Document Intelligence 集成
   - LLM 图像描述
   - 第三方插件支持
   - 自定义配置文件

{Fore.GREEN}配置文件:{Style.RESET_ALL} config.json
{Fore.GREEN}日志文件:{Style.RESET_ALL} converter.log, batch_convert.log
{Fore.GREEN}详细文档:{Style.RESET_ALL} README.md
"""
    print(help_text)

def main():
    """主菜单"""
    print_banner()
    
    # 检查安装
    if not check_installation():
        print(f"\n{Fore.YELLOW}需要先安装 MarkItDown{Style.RESET_ALL}")
        install_choice = input(f"{Fore.CYAN}是否现在安装? (Y/n): {Style.RESET_ALL}").strip().lower()
        
        if install_choice in ['', 'y', 'yes']:
            if not install_dependencies():
                print(f"{Fore.RED}安装失败，请手动安装依赖{Style.RESET_ALL}")
                return
        else:
            print(f"{Fore.YELLOW}请先安装依赖: python install.py{Style.RESET_ALL}")
            return
    
    # 主菜单循环
    while True:
        menu = f"""
{Fore.CYAN}请选择操作:{Style.RESET_ALL}
{Fore.GREEN}1.{Style.RESET_ALL} 单文件转换
{Fore.GREEN}2.{Style.RESET_ALL} 批量转换
{Fore.GREEN}3.{Style.RESET_ALL} URL 转换
{Fore.GREEN}4.{Style.RESET_ALL} 功能测试
{Fore.GREEN}5.{Style.RESET_ALL} 帮助信息
{Fore.GREEN}0.{Style.RESET_ALL} 退出程序
"""
        print(menu)
        
        choice = input(f"{Fore.CYAN}请输入选项 (0-5): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            convert_single_file()
        elif choice == '2':
            convert_batch()
        elif choice == '3':
            convert_url()
        elif choice == '4':
            run_tests()
        elif choice == '5':
            show_help()
        elif choice == '0':
            print(f"\n{Fore.GREEN}感谢使用 MarkItDown 转换工具！{Style.RESET_ALL}")
            break
        else:
            print(f"{Fore.YELLOW}无效选项，请重新选择{Style.RESET_ALL}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}用户中断操作{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}程序异常: {e}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}请查看日志文件或联系技术支持{Style.RESET_ALL}")
