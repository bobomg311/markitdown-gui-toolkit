#!/usr/bin/env python3
"""
MarkItDown 工具安装脚本
自动安装 Microsoft MarkItDown 及其依赖
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description=""):
    """运行命令并处理错误"""
    print(f"正在执行: {description}")
    print(f"命令: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"✓ {description} 成功")
        if result.stdout:
            print(f"输出: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} 失败")
        print(f"错误: {e.stderr}")
        return False

def check_python_version():
    """检查 Python 版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f"✗ Python 版本过低: {version.major}.{version.minor}")
        print("MarkItDown 需要 Python 3.10 或更高版本")
        return False
    
    print(f"✓ Python 版本检查通过: {version.major}.{version.minor}.{version.micro}")
    return True

def install_dependencies():
    """安装依赖包"""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print(f"✗ 找不到 requirements.txt 文件: {requirements_file}")
        return False
    
    # 升级 pip
    if not run_command([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                      "升级 pip"):
        return False
    
    # 安装依赖
    if not run_command([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], 
                      "安装 MarkItDown 依赖"):
        return False
    
    return True

def verify_installation():
    """验证安装是否成功"""
    try:
        import markitdown
        print(f"✓ MarkItDown 安装成功，版本: {markitdown.__version__}")
        
        # 测试基本功能
        from markitdown import MarkItDown
        md = MarkItDown()
        print("✓ MarkItDown 基本功能测试通过")
        
        return True
    except ImportError as e:
        print(f"✗ MarkItDown 导入失败: {e}")
        return False

def create_virtual_env():
    """创建虚拟环境（可选）"""
    venv_path = Path(__file__).parent / ".venv"
    
    if venv_path.exists():
        print(f"虚拟环境已存在: {venv_path}")
        return True
    
    response = input("是否创建虚拟环境？(y/N): ").strip().lower()
    if response in ['y', 'yes']:
        if run_command([sys.executable, "-m", "venv", str(venv_path)], 
                      "创建虚拟环境"):
            print(f"✓ 虚拟环境已创建: {venv_path}")
            print("激活虚拟环境:")
            if os.name == 'nt':  # Windows
                print(f"  {venv_path}\\Scripts\\activate")
            else:  # Unix/Linux/macOS
                print(f"  source {venv_path}/bin/activate")
            return True
    
    return True

def main():
    """主安装流程"""
    print("=" * 60)
    print("Microsoft MarkItDown 工具安装程序")
    print("=" * 60)
    
    # 检查 Python 版本
    if not check_python_version():
        sys.exit(1)
    
    # 可选：创建虚拟环境
    create_virtual_env()
    
    # 安装依赖
    if not install_dependencies():
        print("\n安装失败，请检查错误信息")
        sys.exit(1)
    
    # 验证安装
    if not verify_installation():
        print("\n安装验证失败")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✓ MarkItDown 安装完成！")
    print("=" * 60)
    print("\n使用方法:")
    print("1. 单文件转换: python converter.py input.pdf")
    print("2. 批量转换: python batch_convert.py input_folder/")
    print("3. 命令行工具: markitdown input.pdf -o output.md")
    print("\n详细使用说明请查看 README.md")

if __name__ == "__main__":
    main()
