# -*- coding: utf-8 -*-
"""LibreOfficeTransfer 入口（tkinter 版）。

运行方式：python main.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def main() -> int:
    from app.config.cfg import cfg
    from app.models.pack import PackRegistry
    from app.view.tk_gui import MainWindow, choose_language

    registry = PackRegistry(PROJECT_ROOT / "features")
    packs = registry.discover()
    if not packs:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Error", "No conversion plugins loaded (features/).", parent=root)
        root.destroy()
        return 1

    # 首次启动询问语言，之后记住（设置里可切换）
    lang = cfg.get("lang", "")
    if lang not in ("zh", "en"):
        lang = choose_language()
        cfg.set("lang", lang)
        cfg.save()

    window = MainWindow(packs, lang=lang)
    window.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
