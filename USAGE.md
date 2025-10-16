# MarkItDown 统一转换工具使用指南

## 🚀 快速开始

### 方法一：GUI 模式（推荐新手）
```bash
# 直接运行，启动图形界面
python unified_converter.py

# 或双击批处理文件
启动统一转换工具.bat
```

### 方法二：命令行模式（推荐高级用户）

#### 单文件转换
```bash
# 基本用法
python unified_converter.py single document.pdf

# 指定输出文件
python unified_converter.py single document.pdf -o output.md

# 启用高级功能
python unified_converter.py single document.pdf --azure-endpoint "https://your-endpoint.com/" --enable-plugins
```

#### 批量转换
```bash
# 基本用法
python unified_converter.py batch documents/ -o output/

# 高级选项
python unified_converter.py batch documents/ -o output/ \
  --workers 8 \
  --no-recursive \
  --flat \
  --overwrite \
  --verbose
```

#### URL 转换
```bash
# 转换网页
python unified_converter.py url --url "https://example.com"

# 转换 YouTube 视频
python unified_converter.py url --url "https://www.youtube.com/watch?v=xxx" -o video.md
```

## 📁 模块化架构

```
tomarkdown/
├── unified_converter.py      # 主入口文件
├── core_converter.py         # 核心转换功能
├── gui_interface.py          # GUI 界面模块
├── cli_interface.py          # 命令行接口模块
├── config.json              # 配置文件
└── 启动统一转换工具.bat      # Windows 启动脚本
```

## 🎯 功能特性

### 1. 双模式支持
- **GUI 模式**: 友好的图形界面，适合日常使用
- **命令行模式**: 完整的参数支持，适合自动化和批处理

### 2. 转换功能
- **单文件转换**: 转换单个文档
- **批量转换**: 并行处理多个文件
- **URL 转换**: 网页和视频内容转换

### 3. 高级功能
- **Azure Document Intelligence**: 提高 PDF 转换质量
- **LLM 图像描述**: 为图像生成文字描述
- **第三方插件**: 扩展功能支持

## ⚙️ 配置选项

编辑 `config.json` 自定义行为：

```json
{
  "general": {
    "enable_plugins": false,
    "overwrite": false
  },
  "azure_document_intelligence": {
    "use_azure_doc_intel": false,
    "azure_doc_intel_endpoint": ""
  },
  "batch_processing": {
    "max_workers": 4,
    "recursive": true,
    "preserve_structure": true
  }
}
```

## 🔧 命令行参数详解

### 通用参数
- `--config`: 指定配置文件路径
- `--azure-endpoint`: Azure Document Intelligence 端点
- `--enable-plugins`: 启用第三方插件
- `--verbose, -v`: 详细输出

### 批量转换专用参数
- `--workers`: 并行线程数（默认 4）
- `--no-recursive`: 不递归处理子文件夹
- `--flat`: 平铺输出，不保持目录结构
- `--overwrite`: 覆盖已存在文件

## 📊 支持的文件格式

| 类别 | 格式 | 扩展名 |
|------|------|--------|
| 文档 | PDF, Word | `.pdf`, `.docx`, `.doc` |
| 演示 | PowerPoint | `.pptx`, `.ppt` |
| 表格 | Excel, CSV | `.xlsx`, `.xls`, `.csv` |
| 网页 | HTML | `.html`, `.htm` |
| 文本 | 纯文本, JSON, XML | `.txt`, `.json`, `.xml` |
| 图像 | 常见格式 | `.jpg`, `.png`, `.gif`, `.bmp` |
| 音频 | 音频文件 | `.wav`, `.mp3` |
| 其他 | 压缩包, 电子书 | `.zip`, `.epub` |

## 🛠️ 故障排除

### 1. GUI 启动失败
```bash
# 检查 tkinter 是否安装
python -c "import tkinter; print('GUI 支持正常')"

# 如果失败，使用命令行模式
python unified_converter.py single your_file.pdf
```

### 2. 依赖问题
```bash
# 重新安装依赖
python install.py

# 或手动安装
pip install -r requirements_simple.txt
```

### 3. 转换失败
- 查看日志文件: `unified_converter.log`
- 使用 `--verbose` 参数获取详细信息
- 确认文件格式是否支持

## 📈 性能优化

### 批量转换优化
```bash
# 调整线程数（建议 = CPU 核心数）
python unified_converter.py batch docs/ -o output/ --workers 8

# 对于大量小文件，减少线程数避免开销
python unified_converter.py batch docs/ -o output/ --workers 2
```

### 内存优化
- 处理大文件时适当减少并行度
- 使用 SSD 存储提高 I/O 性能
- 关闭不必要的功能（如插件）

## 🔗 相关链接

- [Microsoft MarkItDown](https://github.com/microsoft/markitdown) - 原始项目
- [Azure Document Intelligence](https://azure.microsoft.com/services/cognitive-services/form-recognizer/)
- 详细文档：`README.md`

---

**提示**: 首次使用建议先尝试 GUI 模式，熟悉功能后再使用命令行模式进行自动化处理。
