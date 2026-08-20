"""LibreOffice 命令行转换器。

核心命令：
    soffice --headless -env:UserInstallation=<独立配置目录>
            --convert-to docx --outdir <输出目录> <源文件>

关键坑：soffice 是"单实例"程序 —— 如果用户已经开着 LibreOffice 的
图形界面，再调命令行它会把请求转发给那个 GUI 实例然后挂起等待。
解决办法是每次转换都指定一个独立的 -env:UserInstallation 用户配置目录，
让 headless 进程完全独立，不跟 GUI 抢实例。
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import quote

from app.config.cfg import cfg
from app.platform.libreoffice import find_soffice

from .config import DEFAULT_OVERWRITE, DEFAULT_TIMEOUT_SECONDS
from .error_catalog import (
    CONVERT_FAILED,
    CONVERT_TIMEOUT,
    OUTPUT_EXISTS,
    OUTPUT_MISSING,
    SOFFICE_NOT_FOUND,
    SOURCE_NOT_FOUND,
    ConvertError,
)

# Windows 下让子进程不弹黑色控制台窗口
CREATE_NO_WINDOW = 0x08000000


def to_file_uri(path: Path) -> str:
    """把本地路径转成 LibreOffice 认识的 file:// URI（支持中文和空格）。"""
    p = str(path).replace("\\", "/")
    if not p.startswith("/"):
        p = "/" + p
    return "file://" + quote(p, safe="/:")  # 冒号和斜杠不编码（盘符 C:/ 必须保留）


class OdtConverter:
    """把一个 LibreOffice 文档转换为 Office 格式，输出到源文件所在目录。"""

    def __init__(
        self,
        soffice_path: str | None = None,
        overwrite: bool | None = None,
        timeout: int | None = None,
    ) -> None:
        # 优先级：显式参数 > 全局配置 > pack 默认值
        self.soffice = soffice_path or find_soffice(cfg.get("sofficePath", ""))
        self.overwrite = cfg.get("overwrite", DEFAULT_OVERWRITE) if overwrite is None else overwrite
        self.timeout = cfg.get("timeoutSeconds", DEFAULT_TIMEOUT_SECONDS) if timeout is None else timeout

    # ---- 对外接口 ----
    def check_available(self) -> str:
        """确认 LibreOffice 可用，返回 soffice 路径；不可用抛 ConvertError。"""
        if not self.soffice or not Path(self.soffice).is_file():
            raise ConvertError(
                SOFFICE_NOT_FOUND,
                "未找到 LibreOffice。请先到 libreoffice.org 安装，"
                "或在「设置」里手动指定 soffice.exe 的路径。",
            )
        return self.soffice

    def convert(self, src: Path, target_ext: str) -> Path:
        """转换单个文件，返回生成的目标文件路径。失败抛 ConvertError。"""
        src = Path(src).resolve()
        if not src.is_file():
            raise ConvertError(SOURCE_NOT_FOUND, f"源文件不存在：{src}")

        # 目标永远输出到「源文件所在目录」（用户的核心需求）
        out_dir = src.parent
        dst = out_dir / (src.stem + target_ext)

        if dst.exists() and not self.overwrite:
            raise ConvertError(OUTPUT_EXISTS, f"目标文件已存在且未开启覆盖：{dst.name}")

        soffice = self.check_available()

        # 独立用户配置目录，避免和已打开的 LibreOffice GUI 实例冲突
        profile_dir = Path(tempfile.gettempdir()) / (
            f"lo_profile_{os.getpid()}_{int(time.time() * 1000)}"
        )

        cmd = [
            soffice,
            "--headless",
            f"-env:UserInstallation={to_file_uri(profile_dir)}",
            "--convert-to", target_ext.lstrip("."),
            "--outdir", str(out_dir),
            str(src),
        ]

        creationflags = CREATE_NO_WINDOW if os.name == "nt" else 0
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.timeout,
                creationflags=creationflags,
            )
        except subprocess.TimeoutExpired:
            raise ConvertError(CONVERT_TIMEOUT, f"转换超时（{self.timeout}s）：{src.name}")
        finally:
            # 清理临时 profile；Windows 上文件可能短暂被占用，失败就算了
            shutil.rmtree(profile_dir, ignore_errors=True)

        if proc.returncode != 0:
            tail = (proc.stderr or proc.stdout or "").strip()[-400:]
            raise ConvertError(CONVERT_FAILED, f"LibreOffice 返回错误码 {proc.returncode}：{tail}")

        if not dst.exists():
            raise ConvertError(OUTPUT_MISSING, f"转换结束但没有生成 {dst.name}")

        return dst
