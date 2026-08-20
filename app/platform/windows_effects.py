# -*- coding: utf-8 -*-
"""Windows 毛玻璃（Acrylic）效果 —— tkinter 版（multi_timer 同款方案）。

机制：SetWindowCompositionAttribute(WCA_ACCENT_POLICY, ACCENT_ENABLE_ACRYLICBLURBEHIND)
让 DWM 接管窗口背景，把窗口背后的桌面模糊后铺一层玻璃色。
与 multi_timer 的 enable_glass() 完全一致，已在 Win11 上验证可用。
"""
from __future__ import annotations

import os
from ctypes import byref, c_int, c_size_t, c_void_p, addressof, sizeof, Structure

# WCA 属性 19 = ACCENT_POLICY；state=4 = ACCENT_ENABLE_ACRYLICBLURBEHIND
WCA_ACCENT = 19
ACCENT_ENABLE_ACRYLICBLURBEHIND = 4
# 玻璃着色 ARGB(alpha=0x99, R=0x08, G=0x08, B=0x08) —— 纯黑半透明
GLASS_COLOR = 0x99080808


class _AccentPolicy(Structure):
    _fields_ = [
        ("AccentState", c_int),
        ("AccentFlags", c_int),
        ("GradientColor", c_int),
        ("AnimationId", c_int),
    ]


class _WindowCompositionAttributeData(Structure):
    _fields_ = [
        ("Attribute", c_int),
        ("Data", c_void_p),
        ("SizeOfData", c_size_t),
    ]


def enable_glass(hwnd: int, color: int = GLASS_COLOR) -> bool:
    """给窗口启用 Acrylic 毛玻璃背景（multi_timer 同款）。

    注意：SetWindowCompositionAttribute 是未文档化 API，Win11 上经常
    返回 0（FALSE）但效果已实际应用（用户实测验证过）。所以这里不拿
    返回值判断成败，只要调用没有抛异常就算成功。
    """
    if os.name != "nt" or not hwnd:
        return False
    try:
        from ctypes import windll
        accent = _AccentPolicy()
        accent.AccentState = ACCENT_ENABLE_ACRYLICBLURBEHIND
        accent.AccentFlags = 2  # 绘制所有方向
        accent.GradientColor = color
        data = _WindowCompositionAttributeData(
            WCA_ACCENT,
            c_void_p(addressof(accent)),
            sizeof(accent),
        )
        windll.user32.SetWindowCompositionAttribute(c_void_p(hwnd), byref(data))
        return True
    except Exception:
        return False


def system_transparency_enabled() -> bool:
    """检查系统「透明效果」开关。读不到就当开启。"""
    if os.name != "nt":
        return False
    try:
        import winreg
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        ) as key:
            val, _ = winreg.QueryValueEx(key, "EnableTransparency")
            return bool(val)
    except OSError:
        return True
