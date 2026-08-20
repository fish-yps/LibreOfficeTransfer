# -*- coding: utf-8 -*-
"""中英文案表（仿 multi_timer 的 TEXTS + tr 结构）。"""

TEXTS = {
    # ---- 主窗口 ----
    "subtitle": {
        "zh": "把 LibreOffice 文档转成 Office 格式，输出到原文件所在目录",
        "en": "Convert LibreOffice documents to Office format, saved next to the originals",
    },
    "pick": {"zh": "选择文件…", "en": "Choose Files…"},
    "clear": {"zh": "清空列表", "en": "Clear List"},
    "clear_log": {"zh": "清日志", "en": "Clear Log"},
    "settings": {"zh": "设置…", "en": "Settings…"},
    "convert": {"zh": "开始转换", "en": "Convert"},
    "fmt_hint": {"zh": "{desc}  ·  输出到原目录", "en": "{desc}  ·  saved to source folder"},
    "status_ready": {"zh": "LibreOffice 已就绪：{path}", "en": "LibreOffice ready: {path}"},
    "status_no_soffice": {
        "zh": "未检测到 LibreOffice，请安装或到「设置」里指定路径",
        "en": "LibreOffice not found. Install it or set the path in Settings.",
    },
    "glass_hint": {
        "zh": "提示：系统「透明效果」可能已关闭（设置 → 个性化 → 颜色）",
        "en": "Hint: system transparency effect may be off (Settings → Personalization → Colors)",
    },
    # ---- 日志 ----
    "log_start": {"zh": "开始转换 {n} 个文件，LibreOffice: {path}",
                  "en": "Converting {n} file(s), LibreOffice: {path}"},
    "log_skip": {"zh": "跳过  {name}：不支持的格式", "en": "Skipped {name}: unsupported format"},
    "log_ok": {"zh": "成功  {name}  ->  {dst}", "en": "OK  {name}  ->  {dst}"},
    "log_fail": {"zh": "失败  {name}：{err}", "en": "Failed {name}: {err}"},
    "log_done": {"zh": "全部完成：成功 {ok} 个，失败 {failed} 个，跳过 {skipped} 个。",
                 "en": "Done: {ok} ok, {failed} failed, {skipped} skipped."},
    "log_glass_ok": {"zh": "毛玻璃已应用", "en": "Acrylic applied"},
    "log_glass_fail": {"zh": "毛玻璃未生效：Acrylic 调用失败", "en": "Acrylic failed to apply"},
    "log_glass_exc": {"zh": "毛玻璃调用异常：{e}", "en": "Acrylic error: {e}"},
    "log_settings_saved": {"zh": "设置已保存。", "en": "Settings saved."},
    "status_done": {"zh": "完成：成功 {ok} / 失败 {failed} / 跳过 {skipped}",
                    "en": "Done: {ok} ok / {failed} failed / {skipped} skipped"},
    # ---- 消息框 ----
    "msg_no_files_title": {"zh": "提示", "en": "Notice"},
    "msg_no_files": {"zh": "请先选择要转换的文件。", "en": "Please choose files first."},
    "msg_no_soffice_title": {"zh": "找不到 LibreOffice", "en": "LibreOffice Not Found"},
    "msg_no_soffice": {
        "zh": "本机没有检测到 LibreOffice，无法执行转换。\n\n1. 到 https://www.libreoffice.org/download 安装\n2. 装好后重开程序；或点「设置」手动指定 soffice.exe 路径",
        "en": "LibreOffice was not detected, so conversion cannot run.\n\n1. Install it from https://www.libreoffice.org/download\n2. Restart the app, or set the soffice.exe path in Settings.",
    },
    "msg_no_pack_title": {"zh": "错误", "en": "Error"},
    "msg_no_pack": {"zh": "没有加载到任何转换插件（features/）。", "en": "No conversion plugins loaded (features/)."},
    "msg_done_title": {"zh": "转换完成", "en": "Conversion Done"},
    "msg_done_body": {"zh": "成功 {ok} 个，失败 {failed} 个。详见日志。",
                      "en": "{ok} succeeded, {failed} failed. See the log."},
    # ---- 设置 ----
    "settings_title": {"zh": "设置", "en": "Settings"},
    "set_path_label": {"zh": "LibreOffice 路径（留空自动探测）",
                       "en": "LibreOffice path (leave empty to auto-detect)"},
    "set_browse": {"zh": "浏览…", "en": "Browse…"},
    "set_overwrite": {"zh": "转换时覆盖已存在的同名目标文件", "en": "Overwrite existing files"},
    "set_timeout": {"zh": "转换超时", "en": "Timeout"},
    "set_seconds": {"zh": "秒", "en": "sec"},
    "set_lang_label": {"zh": "语言", "en": "Language"},
    "set_save": {"zh": "保存", "en": "Save"},
    "set_cancel": {"zh": "取消", "en": "Cancel"},
    # ---- 语言选择框 ----
    "choose_lang_title": {"zh": "选择语言", "en": "Choose Language"},
    "choose_lang_hint": {"zh": "请选择界面语言", "en": "Choose your language"},
    "lang_zh": {"zh": "中文", "en": "Chinese"},
    "lang_en": {"zh": "English", "en": "English"},
}


def tr(lang: str, key: str, **fmt) -> str:
    """按语言取文案，支持 {占位符} 格式化。"""
    entry = TEXTS.get(key, {})
    text = entry.get(lang) or entry.get("zh") or key
    if fmt:
        try:
            return text.format(**fmt)
        except (KeyError, IndexError):
            return text
    return text
