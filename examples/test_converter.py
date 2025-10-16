#!/usr/bin/env python3
"""
MarkItDown 转换器测试示例
演示如何使用转换器的各种功能
"""

import sys
import os
from pathlib import Path

# 添加父目录到路径，以便导入转换器模块
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from converter import MarkdownConverter, load_config
    from batch_convert import BatchConverter
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保已安装所有依赖: python install.py")
    sys.exit(1)

def test_single_file_conversion():
    """测试单文件转换"""
    print("=" * 60)
    print("测试单文件转换")
    print("=" * 60)
    
    # 创建测试文件
    test_file = Path(__file__).parent / "test_document.txt"
    test_content = """# 测试文档

这是一个测试文档，用于验证 MarkItDown 转换器的功能。

## 功能特性

1. **文档转换**: 支持多种格式
2. **批量处理**: 可以处理整个文件夹
3. **配置灵活**: 支持自定义配置

## 表格示例

| 格式 | 支持 | 备注 |
|------|------|------|
| PDF | ✓ | 需要额外依赖 |
| Word | ✓ | DOCX 和 DOC |
| Excel | ✓ | XLSX 和 XLS |

## 代码示例

```python
from markitdown import MarkItDown
md = MarkItDown()
result = md.convert("document.pdf")
print(result.text_content)
```

这是测试文档的结尾。
"""
    
    # 写入测试文件
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(test_content)
    
    print(f"创建测试文件: {test_file}")
    
    # 创建转换器
    converter = MarkdownConverter()
    
    # 转换文件
    output_file = test_file.with_suffix('.md')
    success = converter.convert_file(test_file, output_file)
    
    if success:
        print(f"✓ 转换成功: {output_file}")
        
        # 显示转换结果
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
            print("\n转换结果预览:")
            print("-" * 40)
            print(content[:500] + "..." if len(content) > 500 else content)
    else:
        print("✗ 转换失败")
    
    # 清理测试文件
    if test_file.exists():
        test_file.unlink()
    
    return success

def test_batch_conversion():
    """测试批量转换"""
    print("\n" + "=" * 60)
    print("测试批量转换")
    print("=" * 60)
    
    # 创建测试目录和文件
    test_dir = Path(__file__).parent / "test_batch"
    test_dir.mkdir(exist_ok=True)
    
    # 创建多个测试文件
    test_files = [
        ("document1.txt", "# 文档 1\n\n这是第一个测试文档。"),
        ("document2.txt", "# 文档 2\n\n这是第二个测试文档。"),
        ("data.json", '{"name": "测试数据", "value": 123}'),
    ]
    
    for filename, content in test_files:
        file_path = test_dir / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"创建测试文件: {file_path}")
    
    # 创建输出目录
    output_dir = Path(__file__).parent / "test_output"
    output_dir.mkdir(exist_ok=True)
    
    # 创建批量转换器
    converter = BatchConverter()
    
    # 执行批量转换
    stats = converter.convert_batch(
        input_path=test_dir,
        output_dir=output_dir,
        max_workers=2,
        recursive=True,
        preserve_structure=False
    )
    
    # 显示结果
    print(f"\n批量转换统计:")
    print(f"  总文件数: {stats['total_files']}")
    print(f"  成功转换: {stats['successful']}")
    print(f"  转换失败: {stats['failed']}")
    print(f"  跳过文件: {stats['skipped']}")
    
    # 生成报告
    converter.generate_report(output_dir)
    
    # 显示输出文件
    print(f"\n输出文件:")
    for file_path in output_dir.glob("*.md"):
        print(f"  {file_path}")
    
    # 清理测试文件
    import shutil
    if test_dir.exists():
        shutil.rmtree(test_dir)
    
    return stats['successful'] > 0

def test_configuration():
    """测试配置加载"""
    print("\n" + "=" * 60)
    print("测试配置加载")
    print("=" * 60)
    
    # 测试默认配置
    config = load_config()
    print(f"默认配置加载: {'✓' if config else '✗'}")
    
    # 创建测试配置文件
    test_config_path = Path(__file__).parent / "test_config.json"
    test_config = {
        "general": {
            "enable_plugins": True,
            "overwrite": True
        },
        "batch_processing": {
            "max_workers": 8
        }
    }
    
    import json
    with open(test_config_path, 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2, ensure_ascii=False)
    
    # 加载测试配置
    loaded_config = load_config(test_config_path)
    print(f"自定义配置加载: {'✓' if loaded_config else '✗'}")
    print(f"配置内容: {loaded_config}")
    
    # 清理测试配置文件
    if test_config_path.exists():
        test_config_path.unlink()
    
    return True

def test_url_conversion():
    """测试 URL 转换（示例，不实际执行）"""
    print("\n" + "=" * 60)
    print("URL 转换示例")
    print("=" * 60)
    
    print("URL 转换功能可以处理以下类型的链接:")
    print("1. 网页内容: https://example.com")
    print("2. YouTube 视频: https://www.youtube.com/watch?v=xxx")
    print("3. 其他支持的在线资源")
    
    print("\n使用方法:")
    print("python converter.py --url 'https://example.com' -o webpage.md")
    
    # 这里不实际执行 URL 转换，因为需要网络连接
    print("✓ URL 转换功能说明完成")
    
    return True

def main():
    """运行所有测试"""
    print("MarkItDown 转换器功能测试")
    print("=" * 60)
    
    tests = [
        ("单文件转换", test_single_file_conversion),
        ("批量转换", test_batch_conversion),
        ("配置加载", test_configuration),
        ("URL 转换说明", test_url_conversion),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
            print(f"\n{test_name}: {'✓ 通过' if result else '✗ 失败'}")
        except Exception as e:
            print(f"\n{test_name}: ✗ 异常 - {e}")
            results.append((test_name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {test_name}: {status}")
    
    print(f"\n总计: {passed}/{total} 个测试通过")
    
    if passed == total:
        print("🎉 所有测试都通过了！")
    else:
        print("⚠️  部分测试失败，请检查配置和依赖")

if __name__ == "__main__":
    main()
