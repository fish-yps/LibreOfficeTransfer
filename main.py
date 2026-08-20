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
    from app.models.pack import PackRegistry
    from app.view.tk_gui import MainWindow

    registry = PackRegistry(PROJECT_ROOT / "features")
    packs = registry.discover()
    if not packs:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("错误", "features/ 下没有加载到任何转换插件，程序无法工作。", parent=root)
        root.destroy()
        return 1

    window = MainWindow(packs)
    window.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
