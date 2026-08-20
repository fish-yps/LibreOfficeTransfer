"""odt_pack 的默认配置（仿 Ghost Downloader 每个 pack 自带 config.py 的风格）。

注意：这里的值只是"出厂默认"。用户在 GUI 设置里改过的值会存到
全局配置（app/config/cfg.py）并优先使用。
"""
from __future__ import annotations

# 支持的转换矩阵：源扩展名 -> 目标扩展名
FORMAT_MAP: dict[str, str] = {
    ".odt": ".docx",   # 文本文档 -> Word
    ".ods": ".xlsx",   # 电子表格 -> Excel
    ".odp": ".pptx",   # 演示文稿 -> PowerPoint
}

# 默认行为
DEFAULT_OVERWRITE = True          # 转换时覆盖已存在的同名目标文件
DEFAULT_TIMEOUT_SECONDS = 120     # 单个文件转换超时（秒）
