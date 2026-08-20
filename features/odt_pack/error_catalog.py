"""错误码目录（仿 Ghost Downloader 的 error_catalog.py 风格）。

把 LibreOffice 转换中可能出现的失败归成一组稳定的错误码，
日志和 UI 都用错误码来区分原因，方便排查。
"""
from __future__ import annotations


class ConvertError(Exception):
    """转换失败。携带稳定错误码 code 和给人看的 message。"""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


# ---- 错误码常量 ----
SOFFICE_NOT_FOUND = "SOFFICE_NOT_FOUND"     # 找不到 LibreOffice 可执行文件
SOURCE_NOT_FOUND = "SOURCE_NOT_FOUND"       # 源文件不存在
OUTPUT_EXISTS = "OUTPUT_EXISTS"             # 目标文件已存在且未开启覆盖
CONVERT_TIMEOUT = "CONVERT_TIMEOUT"         # 转换超时
CONVERT_FAILED = "CONVERT_FAILED"           # 转换进程非零退出
OUTPUT_MISSING = "OUTPUT_MISSING"           # 转换结束但没生成目标文件
