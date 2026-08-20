"""LibreOffice 可执行文件（soffice.exe）探测 —— Windows 桌面应用专用。

查找顺序：
  1. 用户手动配置的路径（设置里填的）
  2. Windows 注册表（App Paths、LibreOffice UNO 安装键，覆盖自定义安装位置）
  3. 常见安装位置（Program Files）
  4. PATH 里的 soffice.exe
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path


def _from_registry() -> str | None:
    """从注册表找 soffice.exe（自定义安装位置也能找到）。"""
    if os.name != "nt":
        return None
    try:
        import winreg
    except ImportError:
        return None

    # (根键, 子键, 取值名)：App Paths 的默认值就是 exe 全路径
    candidates = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\soffice.exe", None),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\soffice.exe", None),
        # 老版本 LibreOffice 把安装目录写在 UNO 键的 InstallPath 里
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\LibreOffice\UNO", "InstallPath"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\LibreOffice\UNO", "InstallPath"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\LibreOffice\UNO", "InstallPath"),
    ]
    for hkey, subkey, value_name in candidates:
        try:
            with winreg.OpenKey(hkey, subkey) as key:
                if value_name is None:
                    exe, _ = winreg.QueryValueEx(key, "")
                else:
                    install_dir, _ = winreg.QueryValueEx(key, value_name)
                    exe = str(Path(install_dir) / "program" / "soffice.exe")
            if Path(exe).is_file():
                return exe
        except OSError:
            continue
    return None


def _common_locations() -> list[Path]:
    """Windows 常见安装位置。"""
    roots = [
        os.environ.get("ProgramFiles", r"C:\Program Files"),
        os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
    ]
    return [
        Path(root) / "LibreOffice" / "program" / "soffice.exe"
        for root in roots
    ]


def find_soffice(manual: str = "") -> str | None:
    """返回可用的 soffice 路径；找不到返回 None。"""
    if manual:
        p = Path(manual).expanduser()
        if p.is_file():
            return str(p)

    exe = _from_registry()
    if exe:
        return exe

    for cand in _common_locations():
        if cand.is_file():
            return str(cand)

    for name in ("soffice.exe", "soffice"):
        found = shutil.which(name)
        if found:
            return found
    return None
