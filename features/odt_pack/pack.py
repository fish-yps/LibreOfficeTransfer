"""odt_pack 插件：把 LibreOffice 文档批量转换为 Office 格式。

通过 manifest.toml 里的 class = "OdtPack" 被 PackRegistry 动态加载。
"""
from __future__ import annotations

from pathlib import Path

from app.models.pack import FeaturePack

from .config import DEFAULT_OVERWRITE, DEFAULT_TIMEOUT_SECONDS, FORMAT_MAP
from .converter import OdtConverter


class OdtPack(FeaturePack):
    packId = "odt"
    name = "LibreOffice 文档转换"
    description = (
        "把 LibreOffice 文档（odt/ods/odp）批量转换为 Office 格式"
        "（docx/xlsx/pptx），输出到原文件所在目录"
    )
    version = "1.0.0"

    # 支持的转换矩阵：源扩展名 -> 目标扩展名
    formatMap = dict(FORMAT_MAP)

    def converter(self, **kwargs) -> OdtConverter:
        """返回一个转换器实例（可传入覆盖默认行为的参数）。"""
        return OdtConverter(**kwargs)

    def describe(self) -> str:
        """给 UI 用的人类可读格式说明，如「.odt → .docx」。"""
        return "、".join(f"{src} → {dst}" for src, dst in self.formatMap.items())
