# MarkItDown 文件转换工具

基于微软开源的 [MarkItDown](https://github.com/microsoft/markitdown) 工具的集成方案，支持将 PDF、Word、Excel、PowerPoint 等多种格式转换为 Markdown。

## 🚀 快速开始

### 1. 安装依赖

```bash
# 运行自动安装脚本
python install.py

# 或手动安装
pip install -r requirements.txt
```

### 2. 基本使用

```bash
# 转换单个文件
python converter.py document.pdf

# 指定输出文件
python converter.py presentation.pptx -o output.md

# 批量转换文件夹
python batch_convert.py documents/ -o output/

# 转换 YouTube 视频（需要额外配置）
python converter.py --url "https://www.youtube.com/watch?v=xxx"
```

## 📁 项目结构

```
tomarkdown/
├── install.py              # 自动安装脚本
├── converter.py            # 单文件转换器
├── batch_convert.py        # 批量转换器
├── config.json            # 配置文件
├── requirements.txt       # 依赖列表
├── README.md             # 使用说明
├── examples/             # 示例文件
└── tests/               # 测试文件
```

## 🎯 支持的文件格式

### 文档格式
- **PDF**: `.pdf`
- **Word**: `.docx`, `.doc`
- **PowerPoint**: `.pptx`, `.ppt`
- **Excel**: `.xlsx`, `.xls`

### 网页和文本
- **HTML**: `.html`, `.htm`
- **文本**: `.txt`, `.csv`, `.json`, `.xml`

### 多媒体
- **图像**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`
- **音频**: `.wav`, `.mp3`（需要语音转录功能）

### 其他
- **压缩包**: `.zip`
- **电子书**: `.epub`
- **YouTube**: 视频链接

## ⚙️ 配置选项

### 基本配置

编辑 `config.json` 文件来自定义转换行为：

```json
{
  "general": {
    "enable_plugins": false,
    "overwrite": false,
    "preserve_metadata": true
  },
  "batch_processing": {
    "max_workers": 4,
    "recursive": true,
    "preserve_structure": true
  }
}
```

### Azure Document Intelligence

对于更高质量的 PDF 转换，可以配置 Azure Document Intelligence：

```json
{
  "azure_document_intelligence": {
    "use_azure_doc_intel": true,
    "azure_doc_intel_endpoint": "https://your-endpoint.cognitiveservices.azure.com/"
  }
}
```

### LLM 图像描述

启用 LLM 为图像生成描述：

```json
{
  "llm_integration": {
    "use_llm_for_images": true,
    "llm_model": "gpt-4o",
    "llm_prompt": "Describe this image in detail."
  }
}
```

## 🔧 命令行工具

### converter.py - 单文件转换

```bash
# 基本用法
python converter.py input.pdf

# 完整参数
python converter.py input.pdf \
  --output output.md \
  --config custom_config.json \
  --azure-endpoint "https://your-endpoint.cognitiveservices.azure.com/" \
  --enable-plugins \
  --verbose
```

### batch_convert.py - 批量转换

```bash
# 基本用法
python batch_convert.py documents/ -o output/

# 完整参数
python batch_convert.py documents/ \
  --output output/ \
  --workers 8 \
  --no-recursive \
  --flat \
  --overwrite \
  --verbose
```

**参数说明：**
- `--workers`: 并行处理线程数
- `--no-recursive`: 不递归处理子文件夹
- `--flat`: 平铺输出，不保持目录结构
- `--overwrite`: 覆盖已存在的文件

## 📊 输出格式

转换后的 Markdown 文件包含：

1. **元数据头部**（YAML 格式）：
   ```yaml
   ---
   source_file: /path/to/original/file.pdf
   converted_at: 2024-01-01T12:00:00
   file_size: 1024000
   converter: Microsoft MarkItDown
   ---
   ```

2. **转换后的内容**：保持原文档的结构，包括标题、列表、表格、链接等

## 🔍 高级功能

### 1. 插件支持

MarkItDown 支持第三方插件扩展功能：

```bash
# 列出已安装的插件
markitdown --list-plugins

# 启用插件转换
python converter.py input.pdf --enable-plugins
```

### 2. URL 转换

支持直接转换网页内容和 YouTube 视频：

```bash
# 转换网页
python converter.py --url "https://example.com"

# 转换 YouTube 视频（需要安装 youtube-transcription 依赖）
python converter.py --url "https://www.youtube.com/watch?v=xxx"
```

### 3. 音频转录

支持音频文件的语音转录：

```bash
# 需要安装音频转录依赖
pip install 'markitdown[audio-transcription]'

# 转换音频文件
python converter.py audio.wav
```

## 🛠️ 故障排除

### 常见问题

1. **Python 版本错误**
   ```
   错误: MarkItDown 需要 Python 3.10 或更高版本
   解决: 升级 Python 版本
   ```

2. **依赖安装失败**
   ```bash
   # 使用国内镜像源
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
   ```

3. **PDF 转换质量差**
   ```
   解决: 配置 Azure Document Intelligence 或启用 OCR 功能
   ```

4. **内存不足**
   ```bash
   # 减少并行工作线程数
   python batch_convert.py documents/ -o output/ --workers 2
   ```

### 日志文件

- 单文件转换日志：`converter.log`
- 批量转换日志：`batch_convert.log`

## 📈 性能优化

### 批量处理优化

1. **调整工作线程数**：
   ```bash
   # CPU 密集型任务，建议设置为 CPU 核心数
   python batch_convert.py documents/ -o output/ --workers 8
   ```

2. **使用 SSD 存储**：提高 I/O 性能

3. **内存管理**：处理大文件时适当减少并行度

### 转换质量优化

1. **PDF 优化**：使用 Azure Document Intelligence
2. **图像优化**：启用 LLM 图像描述
3. **音频优化**：使用高质量的语音转录服务

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发环境设置

```bash
# 克隆项目
git clone <repository-url>
cd tomarkdown

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装开发依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt  # 如果有开发依赖
```

## 📄 许可证

本项目基于 MIT 许可证开源。

## 🔗 相关链接

- [Microsoft MarkItDown](https://github.com/microsoft/markitdown) - 原始项目
- [Azure Document Intelligence](https://azure.microsoft.com/services/cognitive-services/form-recognizer/) - 文档智能服务
- [OpenAI API](https://openai.com/api/) - LLM 服务

---

**注意**: 本工具主要用于文本分析和 LLM 处理，输出的 Markdown 可能不适合直接用于高保真度的文档展示。
