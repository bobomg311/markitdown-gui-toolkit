# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

# 获取当前目录
current_dir = Path.cwd()

a = Analysis(
    ['gui_launcher.py'],
    pathex=[str(current_dir)],
    binaries=[],
    datas=[
        ('config.json', '.'),
        ('README.md', '.'),
        ('USAGE.md', '.'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.scrolledtext',
        'markitdown',
        'colorama',
        'tqdm',
        'concurrent.futures',
        'threading',
        'queue',
        'logging',
        'json',
        'pathlib',
        'datetime',
        'mammoth',
        'beautifulsoup4',
        'requests',
        'PIL',
        'openpyxl',
        'python-pptx',
        'python-docx',
        'pandas',
        'onnxruntime',
        'numpy',
        'cv2',
        'skimage',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'scipy',
        'pytest',
        'setuptools',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MarkItDown文件转换工具',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 关键：设置为False以隐藏控制台窗口
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 可以添加图标文件路径
    version_file=None,
)
