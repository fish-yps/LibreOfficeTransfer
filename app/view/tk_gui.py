# -*- coding: utf-8 -*-
"""tkinter 主界面：选择文件 -> 批量转换 -> 输出到原文件所在目录。

- 毛玻璃：multi_timer 同款 SetWindowCompositionAttribute(Acrylic)
- 纯黑配色，全圆角控件，界面零彩色
- 中英文：首次启动询问语言并记住（%APPDATA% 配置），设置里可切换（即时生效）
"""
from __future__ import annotations

import os
import queue
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from app.config.cfg import cfg
from app.i18n import tr
from app.models.pack import FeaturePack
from app.platform.libreoffice import find_soffice
from app.platform.windows_effects import enable_glass, system_transparency_enabled
from features.odt_pack.error_catalog import ConvertError

# ---- 纯黑配色 ----
BG = "#000000"
SURFACE = "#141414"
SURFACE_LIGHT = "#222222"
FG = "#f0f0f0"
FG_MUTED = "#9a9a9a"
BORDER = "#2a2a2a"
GLASS_BTN = "#171717"
SEL_BG = "#3a3a3a"
BAR_FILL = "#7a7a7a"

FONT_TITLE = ("Microsoft YaHei UI", 14, "bold")
FONT_LABEL = ("Microsoft YaHei UI", 9)
FONT_LIST = ("Microsoft YaHei UI", 10)
FONT_LOG = ("Consolas", 9)


def _lighten(hexc, f=0.25):
    hexc = hexc.lstrip("#")
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    r = min(255, int(r + (255 - r) * f))
    g = min(255, int(g + (255 - g) * f))
    b = min(255, int(b + (255 - b) * f))
    return f"#{r:02x}{g:02x}{b:02x}"


def _round_rect(canvas, x1, y1, x2, y2, r, **kw):
    r = max(1, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


# ---------------------------------------------------------------------------
# 首次启动语言选择框
# ---------------------------------------------------------------------------
def choose_language() -> str:
    """弹出语言选择框（仿 multi_timer），返回 'zh' 或 'en'。"""
    import queue as _q

    root = tk.Tk()
    root.title("LibreOfficeTransfer")
    root.configure(bg=BG)
    root.resizable(False, False)
    w, h = 360, 180
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

    result = _q.Queue()

    def pick(lang):
        result.put(lang)
        root.destroy()

    tk.Label(root, text="LibreOfficeTransfer", font=FONT_TITLE, bg=BG, fg=FG
             ).pack(pady=(26, 2))
    tk.Label(root, text=tr("en", "choose_lang_hint"), font=FONT_LABEL, bg=BG, fg=FG_MUTED
             ).pack(pady=(0, 14))

    btns = tk.Frame(root, bg=BG)
    btns.pack()
    RoundButton(btns, "中文", lambda: pick("zh"), GLASS_BTN, FG, bold=True,
                width=100, height=34, radius=10).pack(side="left", padx=8)
    RoundButton(btns, "English", lambda: pick("en"), GLASS_BTN, FG, bold=True,
                width=100, height=34, radius=10).pack(side="left", padx=8)

    if os.environ.get("LOT_SELFTEST"):
        root.after(400, lambda: pick("zh"))  # 自检模式自动选中文

    root.mainloop()
    return result.get() if not result.empty() else "zh"


# ---------------------------------------------------------------------------
# 圆角组件
# ---------------------------------------------------------------------------
class RoundButton(tk.Canvas):
    def __init__(self, master, text, command, bg, fg, bold=False,
                 width=90, height=30, radius=9):
        super().__init__(master, bg=master["bg"], highlightthickness=0, bd=0,
                         width=width, height=height, cursor="hand2")
        self._text, self._command = text, command
        self._bg, self._fg = bg, fg
        self._bold, self._bw, self._bh, self._br = bold, width, height, radius
        self._enabled = True
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", lambda e: self._paint(_lighten(self._bg, 0.22)))
        self.bind("<Leave>", lambda e: self._paint(self._bg))
        self._paint(self._bg)

    def _on_click(self, _event):
        if self._enabled:
            self._command()

    def _paint(self, bg):
        self.delete("all")
        _round_rect(self, 1, 1, self._bw - 1, self._bh - 1, self._br, fill=bg, outline="")
        self.create_text(self._bw / 2, self._bh / 2, text=self._text, fill=self._fg,
                         font=("Microsoft YaHei UI", 10, "bold" if self._bold else "normal"))

    def set_text(self, text):
        self._text = text
        self._paint(self._bg)

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        self._paint(self._bg if enabled else "#252525")
        self.configure(cursor="hand2" if enabled else "arrow")


class RoundFrame(tk.Canvas):
    def __init__(self, master, fill=SURFACE, radius=10, height=None):
        super().__init__(master, bg=master["bg"], highlightthickness=0, bd=0)
        self._fill, self._radius = fill, radius
        self._widget, self._pad = None, 4
        if height:
            self.configure(height=height)
        self.bind("<Configure>", self._redraw)

    def embed(self, widget) -> None:
        self._widget = widget
        self._redraw()

    def _redraw(self, _e=None):
        w, h = self.winfo_width(), self.winfo_height()
        if w <= 2 or h <= 2:
            return
        self.delete("all")
        _round_rect(self, 1, 1, w - 1, h - 1, self._radius, fill=self._fill, outline="")
        if self._widget is not None:
            self.create_window(
                self._pad + 1, self._pad + 1, window=self._widget, anchor="nw",
                width=max(10, w - 2 * (self._pad + 1)),
                height=max(10, h - 2 * (self._pad + 1)),
            )


class RoundEntry(tk.Canvas):
    def __init__(self, master, textvariable=None, width=200, height=28,
                 radius=8, font=FONT_LABEL):
        super().__init__(master, bg=master["bg"], highlightthickness=0, bd=0,
                         width=width, height=height)
        self.entry = tk.Entry(self, textvariable=textvariable, bg=SURFACE, fg=FG,
                              insertbackground=FG, relief="flat", bd=0,
                              highlightthickness=0, font=font)
        self._radius, self._pad = radius, 6
        self.bind("<Configure>", self._redraw)
        self._redraw()

    def _redraw(self, _e=None):
        w, h = self.winfo_width(), self.winfo_height()
        if w <= 2 or h <= 2:
            return
        self.delete("all")
        _round_rect(self, 1, 1, w - 1, h - 1, self._radius, fill=SURFACE, outline="")
        self.create_window(self._pad + 2, h // 2, window=self.entry, anchor="w",
                           width=max(20, w - 2 * (self._pad + 2)))


class RoundProgress(tk.Canvas):
    def __init__(self, master, height=8, radius=4):
        super().__init__(master, bg=master["bg"], highlightthickness=0, bd=0, height=height)
        self._radius, self._value, self._max = radius, 0, 1
        self.bind("<Configure>", lambda e: self._redraw())

    def set_max(self, m: int) -> None:
        self._max = max(1, m)
        self._redraw()

    def set_value(self, v: int) -> None:
        self._value = v
        self._redraw()

    def _redraw(self, _e=None):
        w, h = self.winfo_width(), self.winfo_height()
        if w <= 2 or h <= 2:
            return
        self.delete("all")
        _round_rect(self, 1, 1, w - 1, h - 1, self._radius, fill=SURFACE, outline="")
        ratio = min(1.0, self._value / self._max)
        fw = max(4, int((w - 2) * ratio))
        if fw > 2:
            _round_rect(self, 1, 1, 1 + fw, h - 1, self._radius, fill=BAR_FILL, outline="")


# ---------------------------------------------------------------------------
# 后台转换线程
# ---------------------------------------------------------------------------
class ConvertWorker(threading.Thread):
    def __init__(self, files, pack, overwrite, timeout, lang, out_q):
        super().__init__(daemon=True)
        self.files, self.pack = files, pack
        self.overwrite, self.timeout = overwrite, timeout
        self.lang, self.out_q = lang, out_q

    def run(self):
        converter = self.pack.converter(overwrite=self.overwrite, timeout=self.timeout)
        ok = failed = skipped = 0
        total = len(self.files)
        for i, src in enumerate(self.files, 1):
            self.out_q.put(("progress", i, total, src.name))
            target_ext = self.pack.target_ext_for(src)
            if target_ext is None:
                skipped += 1
                self.out_q.put(("log", tr(self.lang, "log_skip", name=src.name)))
                continue
            try:
                dst = converter.convert(src, target_ext)
                ok += 1
                self.out_q.put(("log", tr(self.lang, "log_ok", name=src.name, dst=dst.name)))
            except ConvertError as exc:
                failed += 1
                self.out_q.put(("log", tr(self.lang, "log_fail", name=src.name, err=exc)))
            except Exception as exc:
                failed += 1
                self.out_q.put(("log", tr(self.lang, "log_fail", name=src.name, err=exc)))
        self.out_q.put(("done", ok, failed, skipped))


# ---------------------------------------------------------------------------
# 设置对话框
# ---------------------------------------------------------------------------
class SettingsDialog(tk.Toplevel):
    def __init__(self, master, lang, on_lang_changed):
        super().__init__(master)
        self.lang = lang
        self.on_lang_changed = on_lang_changed
        self.title(tr(lang, "settings_title"))
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        # 语言（即时生效）
        tk.Label(self, text=tr(lang, "set_lang_label"), bg=BG, fg=FG_MUTED,
                 font=FONT_LABEL).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 4))
        lang_row = tk.Frame(self, bg=BG)
        lang_row.grid(row=1, column=0, columnspan=3, sticky="w", padx=16)
        self.zh_btn = RoundButton(lang_row, "中文", lambda: self._pick("zh"), GLASS_BTN, FG,
                                  width=76, height=28, radius=8)
        self.zh_btn.pack(side="left")
        self.en_btn = RoundButton(lang_row, "English", lambda: self._pick("en"), GLASS_BTN, FG,
                                  width=76, height=28, radius=8)
        self.en_btn.pack(side="left", padx=(8, 0))
        self._highlight_lang()

        tk.Label(self, text=tr(lang, "set_path_label"), bg=BG, fg=FG_MUTED,
                 font=FONT_LABEL).grid(row=2, column=0, columnspan=3, sticky="w",
                                       padx=16, pady=(14, 6))
        self.path_var = tk.StringVar(value=cfg.get("sofficePath", ""))
        path_entry = RoundEntry(self, textvariable=self.path_var, width=250)
        path_entry.grid(row=3, column=0, columnspan=2, sticky="ew", padx=(16, 0))
        browse = RoundButton(self, tr(lang, "set_browse"), self._browse, GLASS_BTN, FG,
                             width=64, height=28)
        browse.grid(row=3, column=2, padx=(8, 16))
        self.columnconfigure(0, weight=1)

        self.overwrite_var = tk.BooleanVar(value=bool(cfg.get("overwrite", True)))
        tk.Checkbutton(self, text=tr(lang, "set_overwrite"),
                       variable=self.overwrite_var, indicatoron=False,
                       bg=BG, fg=FG, selectcolor=SURFACE, activebackground=BG,
                       activeforeground=FG, font=FONT_LABEL, bd=0, highlightthickness=0
                       ).grid(row=4, column=0, columnspan=3, sticky="w", padx=16, pady=(12, 4))

        row5 = tk.Frame(self, bg=BG)
        row5.grid(row=5, column=0, columnspan=3, sticky="w", padx=16)
        tk.Label(row5, text=tr(lang, "set_timeout"), bg=BG, fg=FG, font=FONT_LABEL).pack(side="left")
        self.timeout_var = tk.IntVar(value=int(cfg.get("timeoutSeconds", 120)))
        RoundEntry(row5, textvariable=self.timeout_var, width=70, height=26
                   ).pack(side="left", padx=(8, 0))
        tk.Label(row5, text=tr(lang, "set_seconds"), bg=BG, fg=FG_MUTED, font=FONT_LABEL
                 ).pack(side="left", padx=(6, 0))

        btns = tk.Frame(self, bg=BG)
        btns.grid(row=6, column=0, columnspan=3, pady=(16, 14))
        RoundButton(btns, tr(lang, "set_save"), self._save, GLASS_BTN, FG, bold=True,
                    width=84, height=30).pack(side="left", padx=6)
        RoundButton(btns, tr(lang, "set_cancel"), self.destroy, GLASS_BTN, FG,
                    width=84, height=30).pack(side="left", padx=6)

        self.bind("<Escape>", lambda e: self.destroy())

    def _pick(self, lang):
        self.lang = lang
        self.on_lang_changed(lang)
        self._highlight_lang()
        self.title(tr(lang, "settings_title"))

    def _highlight_lang(self):
        cur = self.lang
        self.zh_btn.set_text("中文")
        self.en_btn.set_text("English")
        # 当前语言按钮提亮
        if cur == "zh":
            self.zh_btn._bg = SURFACE_LIGHT
            self.en_btn._bg = GLASS_BTN
        else:
            self.en_btn._bg = SURFACE_LIGHT
            self.zh_btn._bg = GLASS_BTN
        self.zh_btn._paint(self.zh_btn._bg)
        self.en_btn._paint(self.en_btn._bg)

    def _browse(self):
        path = filedialog.askopenfilename(title="soffice.exe",
                                          filetypes=[("Program", "*.exe"), ("All files", "*.*")],
                                          parent=self)
        if path:
            self.path_var.set(path)

    def _save(self):
        cfg.set("sofficePath", self.path_var.get().strip())
        cfg.set("overwrite", self.overwrite_var.get())
        try:
            timeout = int(self.timeout_var.get())
        except (tk.TclError, ValueError):
            timeout = 120
        cfg.set("timeoutSeconds", timeout)
        cfg.set("lang", self.lang)
        cfg.save()
        self.destroy()


# ---------------------------------------------------------------------------
# 主窗口
# ---------------------------------------------------------------------------
class MainWindow(tk.Tk):
    def __init__(self, packs: list[FeaturePack], lang: str = "zh") -> None:
        super().__init__()
        self.packs = packs
        self.lang = lang if lang in ("zh", "en") else "zh"
        self.files: list[str] = []
        self.worker: ConvertWorker | None = None
        self.out_q: queue.Queue | None = None
        self._i18n: list = []  # (widget, key, is_button)

        self.title("LibreOfficeTransfer")
        self.configure(bg=BG)
        self.geometry("760x600")
        self.minsize(640, 480)

        icon = self._asset_path("LibreOfficeTransfer.ico")
        if icon.is_file():
            try:
                self.iconbitmap(default=str(icon))
            except Exception:
                pass

        self._build()
        self._update_status()
        self.after(300, self._enable_glass)

        if os.environ.get("LOT_SELFTEST"):
            self.after(1500, self.destroy)

    @staticmethod
    def _asset_path(name: str) -> Path:
        root = Path(__file__).resolve().parent.parent.parent
        return root / "app" / "assets" / name

    # ---- 界面 ----
    def _build(self):
        lang = self.lang
        self._reg(tk.Label(self, text="LibreOfficeTransfer", font=FONT_TITLE, bg=BG, fg=FG),
                  None).pack(anchor="w", padx=16, pady=(12, 2))
        self._reg(tk.Label(self, text=tr(lang, "subtitle"), font=FONT_LABEL, bg=BG, fg=FG_MUTED),
                  "subtitle").pack(anchor="w", padx=16, pady=(0, 8))

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=16)
        self.pick_btn = self._reg(RoundButton(row, tr(lang, "pick"), self._choose, GLASS_BTN, FG, width=96),
                                  "pick", button=True)
        self.pick_btn.pack(side="left")
        self.clear_btn = self._reg(RoundButton(row, tr(lang, "clear"), self._clear, GLASS_BTN, FG, width=84),
                                   "clear", button=True)
        self.clear_btn.pack(side="left", padx=(8, 0))
        self.clear_log_btn = self._reg(RoundButton(row, tr(lang, "clear_log"), self._clear_log,
                                                   GLASS_BTN, FG, width=72),
                                       "clear_log", button=True)
        self.clear_log_btn.pack(side="right", padx=(0, 8))
        self.settings_btn = self._reg(RoundButton(row, tr(lang, "settings"), self._open_settings,
                                                  GLASS_BTN, FG, width=76),
                                      "settings", button=True)
        self.settings_btn.pack(side="right")

        # 文件列表（圆角框 + 右侧深色细滚动条）
        list_area = tk.Frame(self, bg=BG)
        list_area.pack(fill="both", expand=True, padx=16, pady=(10, 8))
        self.list_round = RoundFrame(list_area, radius=10)
        self.list_round.pack(side="left", fill="both", expand=True)
        self.listbox = tk.Listbox(self.list_round, bg=SURFACE, fg=FG,
                                  selectbackground=SEL_BG, selectforeground="#ffffff",
                                  relief="flat", bd=0, highlightthickness=0,
                                  font=FONT_LIST, activestyle="none")
        self.list_round.embed(self.listbox)
        sb = tk.Scrollbar(list_area, orient="vertical", command=self.listbox.yview,
                          bg=BG, troughcolor=BG, activebackground=SURFACE_LIGHT,
                          bd=0, highlightthickness=0)
        self.listbox.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")

        # 日志（圆角框 + 右侧滑动条）
        log_area = tk.Frame(self, bg=BG)
        log_area.pack(fill="x", padx=16, pady=(0, 8))
        log_round = RoundFrame(log_area, radius=10, height=150)
        log_round.pack(side="left", fill="both", expand=True)
        self.log = tk.Text(log_round, bg=SURFACE, fg=FG_MUTED, font=FONT_LOG,
                           relief="flat", bd=0, highlightthickness=0,
                           state="disabled", wrap="word")
        log_round.embed(self.log)
        sb_log = tk.Scrollbar(log_area, orient="vertical", command=self.log.yview,
                              bg=BG, troughcolor=BG, activebackground=SURFACE_LIGHT,
                              bd=0, highlightthickness=0)
        self.log.configure(yscrollcommand=sb_log.set)
        sb_log.pack(side="right", fill="y")

        bottom = tk.Frame(self, bg=BG)
        bottom.pack(fill="x", padx=16, pady=(4, 6))
        self._desc = "、".join(f"{s}→{d}" for p in self.packs for s, d in p.formatMap.items())
        self.fmt_label = self._reg(tk.Label(bottom, text=tr(lang, "fmt_hint", desc=self._desc),
                                            font=FONT_LABEL, bg=BG, fg=FG_MUTED), "fmt_hint")
        self.fmt_label.pack(side="left")
        self.convert_btn = self._reg(RoundButton(bottom, tr(lang, "convert"), self._start,
                                                 GLASS_BTN, FG, bold=True, width=112, height=34, radius=10),
                                     "convert", button=True)
        self.convert_btn.pack(side="right")

        self.progress = RoundProgress(self, height=8, radius=4)
        self.progress.pack(fill="x", padx=16, pady=(0, 6))

        self.status = tk.Label(self, text="", font=FONT_LABEL, bg=BG, fg=FG_MUTED, anchor="w")
        self.status.pack(fill="x", padx=16, pady=(0, 10))

    def _reg(self, widget, key, button=False):
        """登记需要随语言切换刷新的控件。"""
        if key:
            self._i18n.append((widget, key, button))
        return widget

    # ---- 语言切换（即时生效） ----
    def _apply_language(self):
        for widget, key, button in self._i18n:
            text = tr(self.lang, key, desc=self._desc) if key == "fmt_hint" else tr(self.lang, key)
            if button:
                widget.set_text(text)
            else:
                widget.configure(text=text)
        self._update_status()

    def _set_lang(self, lang: str) -> None:
        self.lang = lang if lang in ("zh", "en") else self.lang
        self._apply_language()

    # ---- 毛玻璃 ----
    def _enable_glass(self):
        try:
            ok = enable_glass(int(self.winfo_id()))
            if ok:
                self._log(tr(self.lang, "log_glass_ok"))
            else:
                self._log(tr(self.lang, "log_glass_fail"))
                if not system_transparency_enabled():
                    self._log(tr(self.lang, "glass_hint"))
        except Exception as exc:
            self._log(tr(self.lang, "log_glass_exc", e=exc))

    def _log(self, msg: str) -> None:
        self.log.configure(state="normal")
        self.log.insert("end", f"[{time.strftime('%H:%M:%S')}] {msg}\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    # ---- 文件 ----
    def _choose(self):
        paths = filedialog.askopenfilenames(
            title="LibreOfficeTransfer",
            filetypes=[("LibreOffice", "*.odt *.ods *.odp"), ("All files", "*.*")],
        )
        for p in paths:
            if p not in self.files:
                self.files.append(p)
                self.listbox.insert("end", Path(p).name)
        self._update_status()

    def _clear(self):
        self.files.clear()
        self.listbox.delete(0, "end")

    def _clear_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    # ---- 转换 ----
    def _start(self):
        lang = self.lang
        if self.worker is not None and self.worker.is_alive():
            return
        if not self.files:
            messagebox.showinfo(tr(lang, "msg_no_files_title"), tr(lang, "msg_no_files"), parent=self)
            return
        soffice = find_soffice(cfg.get("sofficePath", ""))
        if not soffice:
            messagebox.showwarning(tr(lang, "msg_no_soffice_title"), tr(lang, "msg_no_soffice"),
                                   parent=self)
            return
        pack = self.packs[0] if self.packs else None
        if pack is None:
            messagebox.showerror(tr(lang, "msg_no_pack_title"), tr(lang, "msg_no_pack"), parent=self)
            return

        self._set_buttons_enabled(False)
        self.progress.set_max(len(self.files))
        self.progress.set_value(0)
        self._log(tr(lang, "log_start", n=len(self.files), path=soffice))

        self.out_q = queue.Queue()
        self.worker = ConvertWorker(
            list(self.files), pack,
            overwrite=bool(cfg.get("overwrite", True)),
            timeout=int(cfg.get("timeoutSeconds", 120)),
            lang=lang,
            out_q=self.out_q,
        )
        self.worker.start()
        self.after(100, self._poll)

    def _poll(self):
        lang = self.lang
        if self.out_q is None:
            return
        try:
            while True:
                item = self.out_q.get_nowait()
                kind = item[0]
                if kind == "log":
                    self._log(item[1])
                elif kind == "progress":
                    _, i, total, name = item
                    self.progress.set_value(i)
                    self.status.configure(text=f"[{i}/{total}] {name}")
                elif kind == "done":
                    _, ok, failed, skipped = item
                    self._log(tr(lang, "log_done", ok=ok, failed=failed, skipped=skipped))
                    self.status.configure(text=tr(lang, "status_done", ok=ok, failed=failed,
                                                  skipped=skipped))
                    self._set_buttons_enabled(True)
                    if failed:
                        messagebox.showwarning(tr(lang, "msg_done_title"),
                                               tr(lang, "msg_done_body", ok=ok, failed=failed),
                                               parent=self)
                    return
        except queue.Empty:
            pass
        self.after(100, self._poll)

    def _set_buttons_enabled(self, enabled: bool) -> None:
        for b in (self.pick_btn, self.clear_btn, self.clear_log_btn,
                  self.settings_btn, self.convert_btn):
            b.set_enabled(enabled)

    def _open_settings(self):
        SettingsDialog(self, self.lang, self._set_lang)
        self._update_status()
        self._log(tr(self.lang, "log_settings_saved"))

    def _update_status(self):
        soffice = find_soffice(cfg.get("sofficePath", ""))
        if soffice:
            self.status.configure(text=tr(self.lang, "status_ready", path=soffice))
        else:
            self.status.configure(text=tr(self.lang, "status_no_soffice"))
