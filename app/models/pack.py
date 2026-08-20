"""插件包（FeaturePack）注册机制，仿 Ghost Downloader 的 features/ 结构。

features/<pack_id>/manifest.toml 声明入口模块与类名，PackRegistry 扫描目录后
动态加载每个插件。主程序只认识「包」这个抽象，不认识具体插件 ——
以后要支持新格式，只要往 features/ 里加一个新目录，不用改框架代码。
"""
from __future__ import annotations

import importlib
import sys
import tomllib
from pathlib import Path
from typing import Any


class FeaturePack:
    """所有功能插件的基类。"""

    packId: str = ""
    name: str = ""
    description: str = ""
    version: str = ""

    # 支持的转换矩阵：源扩展名 -> 目标扩展名（如 ".odt" -> ".docx"）
    formatMap: dict[str, str] = {}

    def __init__(self, manifest: dict[str, Any] | None = None) -> None:
        manifest = manifest or {}
        self.name = manifest.get("name", self.name)
        self.description = manifest.get("description", self.description)
        self.version = manifest.get("version", self.version)

    def target_ext_for(self, src: Path) -> str | None:
        """根据源文件扩展名返回目标扩展名；不支持则返回 None。"""
        return self.formatMap.get(src.suffix.lower())

    def converter(self, **kwargs: Any):
        """返回一个执行转换的转换器实例。由具体插件实现。"""
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.packId!r} v{self.version}>"


class PackRegistry:
    """扫描并加载 features/ 下的所有插件包。"""

    def __init__(self, features_dir: Path) -> None:
        self.features_dir = Path(features_dir)
        self.packs: list[FeaturePack] = []
        self.pack_by_id: dict[str, FeaturePack] = {}

    def discover(self) -> list[FeaturePack]:
        """扫描 features/*/manifest.toml，逐个动态加载。"""
        root = self.features_dir.parent
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))

        for manifest_path in sorted(self.features_dir.glob("*/manifest.toml")):
            try:
                pack = self._load_pack(manifest_path)
                if pack is not None:
                    self.packs.append(pack)
                    self.pack_by_id[pack.packId] = pack
            except Exception as exc:  # 一个包坏了不影响其他包
                print(f"[PackRegistry] 加载 {manifest_path} 失败: {exc}", file=sys.stderr)
        return self.packs

    def _load_pack(self, manifest_path: Path) -> FeaturePack | None:
        with open(manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        pack_meta = manifest.get("pack", {})
        class_name = pack_meta.get("class", "")
        if not class_name:
            return None

        entry = pack_meta.get("entry", "pack.py")
        module_path = f"features.{manifest_path.parent.name}.{Path(entry).stem}"
        module = importlib.import_module(module_path)
        cls = getattr(module, class_name)
        return cls(manifest=pack_meta)
