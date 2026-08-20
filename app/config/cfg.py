"""全局配置管理（仿 Ghost Downloader 的 app/config/cfg.py 风格）。

配置持久化到 %APPDATA%/LibreOfficeTransfer/config.json，
这样项目目录保持干净，也不会因为被 OneDrive 同步而到处写文件。
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

APP_NAME = "LibreOfficeTransfer"


def default_config_dir() -> Path:
    """配置目录：Windows 用 %APPDATA%，其他系统用 ~/.config。"""
    if os.name == "nt" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / APP_NAME
    return Path.home() / ".config" / APP_NAME


class Config:
    """简单的 JSON 配置读写，带默认值合并。"""

    DEFAULTS: dict[str, Any] = {
        # LibreOffice 可执行文件路径；留空表示自动探测
        "sofficePath": "",
        # 转换时是否覆盖已存在的同名目标文件
        "overwrite": True,
        # 单文件转换超时（秒）
        "timeoutSeconds": 120,
        # 界面语言："zh" / "en"；空 = 尚未选择（首次启动询问）
        "lang": "",
    }

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (default_config_dir() / "config.json")
        self._data: dict[str, Any] = dict(self.DEFAULTS)
        self.load()

    # ---- 读写 ----
    def load(self) -> None:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                stored = json.load(f)
            if isinstance(stored, dict):
                self._data = {**self.DEFAULTS, **stored}
        except (FileNotFoundError, json.JSONDecodeError):
            # 没有配置文件或文件损坏时用默认值
            self._data = dict(self.DEFAULTS)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value


# 全局单例：整个程序共享同一份配置
cfg = Config()
