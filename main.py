import os

# Activation du compilateur JIT Python (3.13+) avant l'initialisation des modules
os.environ.setdefault("PYTHON_JIT", "1")
os.environ["SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS"] = "1"

import atexit
import configparser
import ctypes
import ctypes.wintypes
import importlib.util
import json
import math
import re
import shutil
import string
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any

from PyQt6.QtCore import (
    QAbstractAnimation,
    QDateTime,
    QEasingCurve,
    QEvent,
    QFileInfo,
    QFileSystemWatcher,
    QObject,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QRect,
    QSize,
    Qt,
    QThread,
    QTimer,
    QVariantAnimation,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QCursor,
    QFont,
    QIcon,
    QImage,
    QLinearGradient,
    QPainter,
    QPen,
    QPixmap,
    QTextCursor,
)
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFileDialog,
    QFileIconProvider,
    QFrame,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QStackedWidget,
    QTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYCAW_AVAILABLE = True
except Exception:
    PYCAW_AVAILABLE = False

try:
    import screen_brightness_control as sbc
    SBC_AVAILABLE = True
except Exception:
    SBC_AVAILABLE = False


NUMBA_AVAILABLE = importlib.util.find_spec("numba") is not None
MAX_ICON_CACHE_SIZE = 1500
ICON_CACHE: dict[str, QIcon] = {}

NOVA_OS_VERSION = "2.5.2"
UPDATE_BACKUP_DIR = Path.home() / ".novashell_backups"
CONFIG_FILE = Path.home() / ".novashell_config.json"
NOTES_FILE = Path.home() / ".novashell_notes.txt"
NOVASHELL_DESKTOP_DIR = Path.home() / "novashell~desktop"
NO_WINDOW_FLAG = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
RECYCLE_BIN_TOKEN = "__NOVASHELL_RECYCLE_BIN__"

DEFAULT_GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-4-neon",
    "gemini-4-carbon",
]

THEMES: dict[str, dict[str, str]] = {
    "Steam Big Picture": {
        "grad_1": "#0e141b",
        "grad_2": "#172230",
        "grad_3": "#0b1017",
        "panel_bg": "rgba(18, 26, 36, 0.96)",
        "card_bg": "rgba(33, 44, 59, 0.88)",
        "input_bg": "rgba(13, 19, 27, 0.92)",
        "border": "rgba(255, 255, 255, 0.14)",
        "accent": "#1a9fff",
        "accent_soft": "rgba(26, 159, 255, 0.25)",
        "focus_border": "#ffffff",
        "text": "#f1f5f9",
        "text_muted": "#94a3b8",
    },
    "Cyberpunk Neon": {
        "grad_1": "#090614",
        "grad_2": "#190d2e",
        "grad_3": "#070b19",
        "panel_bg": "rgba(17, 11, 31, 0.96)",
        "card_bg": "rgba(32, 20, 56, 0.88)",
        "input_bg": "rgba(12, 8, 22, 0.94)",
        "border": "rgba(236, 72, 153, 0.28)",
        "accent": "#f43f5e",
        "accent_soft": "rgba(244, 63, 94, 0.25)",
        "focus_border": "#38bdf8",
        "text": "#fdf2f8",
        "text_muted": "#c084fc",
    },
    "OLED Carbon": {
        "grad_1": "#050505",
        "grad_2": "#0d0f12",
        "grad_3": "#030303",
        "panel_bg": "rgba(12, 13, 16, 0.97)",
        "card_bg": "rgba(24, 27, 32, 0.90)",
        "input_bg": "rgba(8, 9, 11, 0.95)",
        "border": "rgba(255, 255, 255, 0.12)",
        "accent": "#38bdf8",
        "accent_soft": "rgba(56, 189, 248, 0.22)",
        "focus_border": "#ffffff",
        "text": "#f8fafc",
        "text_muted": "#9ca3af",
    },
    "PlayStation Flow": {
        "grad_1": "#04112b",
        "grad_2": "#0a2458",
        "grad_3": "#030a1c",
        "panel_bg": "rgba(8, 24, 58, 0.96)",
        "card_bg": "rgba(16, 42, 92, 0.88)",
        "input_bg": "rgba(5, 15, 38, 0.94)",
        "border": "rgba(96, 165, 250, 0.25)",
        "accent": "#3b82f6",
        "accent_soft": "rgba(59, 130, 246, 0.28)",
        "focus_border": "#93c5fd",
        "text": "#eff6ff",
        "text_muted": "#93c5fd",
    },
    "Xbox Velocity": {
        "grad_1": "#07140b",
        "grad_2": "#0f2917",
        "grad_3": "#050d07",
        "panel_bg": "rgba(12, 28, 17, 0.96)",
        "card_bg": "rgba(22, 48, 30, 0.88)",
        "input_bg": "rgba(8, 18, 11, 0.94)",
        "border": "rgba(34, 197, 94, 0.25)",
        "accent": "#22c55e",
        "accent_soft": "rgba(34, 197, 94, 0.25)",
        "focus_border": "#bbf7d0",
        "text": "#f0fdf4",
        "text_muted": "#86efac",
    },
    "Nordic Frost": {
        "grad_1": "#181e28",
        "grad_2": "#242e3d",
        "grad_3": "#141922",
        "panel_bg": "rgba(27, 34, 45, 0.96)",
        "card_bg": "rgba(42, 52, 68, 0.88)",
        "input_bg": "rgba(20, 25, 34, 0.94)",
        "border": "rgba(136, 192, 208, 0.25)",
        "accent": "#88c0d0",
        "accent_soft": "rgba(136, 192, 208, 0.24)",
        "focus_border": "#eceff4",
        "text": "#eceff4",
        "text_muted": "#a3be8c",
    },
}


def cache_icon(key: str, icon: QIcon) -> QIcon:
    """Met en cache une icône tout en bornant la consommation mémoire."""
    if not icon.isNull():
        if len(ICON_CACHE) >= MAX_ICON_CACHE_SIZE:
            for old_k in list(ICON_CACHE.keys())[: MAX_ICON_CACHE_SIZE // 4]:
                ICON_CACHE.pop(old_k, None)
        ICON_CACHE[key] = icon
    return icon


_SHARED_ICON_PROVIDER: QFileIconProvider | None = None


def shared_icon_provider() -> QFileIconProvider:
    """Un seul QFileIconProvider réutilisé."""
    global _SHARED_ICON_PROVIDER
    if _SHARED_ICON_PROVIDER is None:
        _SHARED_ICON_PROVIDER = QFileIconProvider()
    return _SHARED_ICON_PROVIDER


def stop_thread_safely(worker: QThread | None, timeout_ms: int = 800) -> None:
    """Arrête proprement un thread QThread en arrière-plan."""
    if worker is None:
        return
    try:
        if worker.isRunning():
            if hasattr(worker, "cancel"):
                worker.cancel()
            if hasattr(worker, "stop"):
                worker.stop()
            else:
                worker.quit()
                worker.wait(timeout_ms)
    except RuntimeError:
        pass


def ensure_novashell_desktop() -> Path:
    """Garantit l'existence du dossier bureau isolé ~/novashell~desktop."""
    NOVASHELL_DESKTOP_DIR.mkdir(parents=True, exist_ok=True)
    return NOVASHELL_DESKTOP_DIR


def get_jit_status_label() -> str:
    """Retourne l'état d'accélération JIT du runtime Python."""
    py_jit = os.environ.get("PYTHON_JIT", "0") == "1"
    sys_jit = getattr(sys, "_jit", None)
    jit_active = py_jit or (bool(sys_jit and sys_jit.is_enabled()))
    if NUMBA_AVAILABLE and jit_active:
        return "JIT : Python + Numba"
    if jit_active:
        return "JIT : Actif"
    if NUMBA_AVAILABLE:
        return "JIT : Numba"
    return "JIT : Standard"


# =====================================================================
# UTILITAIRES WINDOWS & CONFIGURATION CTYPES 64-BIT
# =====================================================================
_user32 = ctypes.windll.user32 if sys.platform == "win32" else None
_gdi32 = ctypes.windll.gdi32 if sys.platform == "win32" else None
_kernel32 = ctypes.windll.kernel32 if sys.platform == "win32" else None
_shell32 = ctypes.windll.shell32 if sys.platform == "win32" else None
_dwmapi = getattr(ctypes.windll, "dwmapi", None) if sys.platform == "win32" else None


def _configure_win32_ctypes() -> None:
    """Déclare explicitement les signatures 64-bit Win32 (HWND, HHOOK, HDC, WPARAM, LPARAM)."""
    if sys.platform != "win32" or _user32 is None or _kernel32 is None:
        return

    wt = ctypes.wintypes
    LRESULT = wt.LPARAM
    HHOOK = wt.HHOOK

    _user32.FindWindowW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
    _user32.FindWindowW.restype = wt.HWND

    _user32.FindWindowExW.argtypes = [wt.HWND, wt.HWND, wt.LPCWSTR, wt.LPCWSTR]
    _user32.FindWindowExW.restype = wt.HWND

    _user32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
    _user32.ShowWindow.restype = wt.BOOL

    _user32.GetForegroundWindow.argtypes = []
    _user32.GetForegroundWindow.restype = wt.HWND

    _user32.SetForegroundWindow.argtypes = [wt.HWND]
    _user32.SetForegroundWindow.restype = wt.BOOL

    _user32.BringWindowToTop.argtypes = [wt.HWND]
    _user32.BringWindowToTop.restype = wt.BOOL

    if hasattr(_user32, "SwitchToThisWindow"):
        _user32.SwitchToThisWindow.argtypes = [wt.HWND, wt.BOOL]
        _user32.SwitchToThisWindow.restype = None

    _user32.AllowSetForegroundWindow.argtypes = [wt.DWORD]
    _user32.AllowSetForegroundWindow.restype = wt.BOOL

    _user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
    _user32.GetWindowThreadProcessId.restype = wt.DWORD

    _user32.AttachThreadInput.argtypes = [wt.DWORD, wt.DWORD, wt.BOOL]
    _user32.AttachThreadInput.restype = wt.BOOL

    _user32.IsWindow.argtypes = [wt.HWND]
    _user32.IsWindow.restype = wt.BOOL

    _user32.IsIconic.argtypes = [wt.HWND]
    _user32.IsIconic.restype = wt.BOOL

    _user32.IsWindowVisible.argtypes = [wt.HWND]
    _user32.IsWindowVisible.restype = wt.BOOL

    _user32.GetWindowLongW.argtypes = [wt.HWND, ctypes.c_int]
    _user32.GetWindowLongW.restype = wt.LONG

    _user32.SetWindowLongW.argtypes = [wt.HWND, ctypes.c_int, wt.LONG]
    _user32.SetWindowLongW.restype = wt.LONG

    _user32.SetWindowPos.argtypes = [
        wt.HWND,
        wt.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wt.UINT,
    ]
    _user32.SetWindowPos.restype = wt.BOOL

    _user32.GetWindow.argtypes = [wt.HWND, wt.UINT]
    _user32.GetWindow.restype = wt.HWND

    _user32.GetWindowTextLengthW.argtypes = [wt.HWND]
    _user32.GetWindowTextLengthW.restype = ctypes.c_int

    _user32.GetWindowTextW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
    _user32.GetWindowTextW.restype = ctypes.c_int

    _user32.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
    _user32.GetClassNameW.restype = ctypes.c_int

    _user32.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
    _user32.GetWindowRect.restype = wt.BOOL

    _user32.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
    _user32.PostMessageW.restype = wt.BOOL

    _user32.PostThreadMessageW.argtypes = [wt.DWORD, wt.UINT, wt.WPARAM, wt.LPARAM]
    _user32.PostThreadMessageW.restype = wt.BOOL

    _user32.GetDC.argtypes = [wt.HWND]
    _user32.GetDC.restype = wt.HDC

    _user32.ReleaseDC.argtypes = [wt.HWND, wt.HDC]
    _user32.ReleaseDC.restype = ctypes.c_int

    if hasattr(_user32, "PrintWindow"):
        _user32.PrintWindow.argtypes = [wt.HWND, wt.HDC, wt.UINT]
        _user32.PrintWindow.restype = wt.BOOL

    if _gdi32 is not None:
        _gdi32.CreateCompatibleDC.argtypes = [wt.HDC]
        _gdi32.CreateCompatibleDC.restype = wt.HDC

        _gdi32.CreateCompatibleBitmap.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int]
        _gdi32.CreateCompatibleBitmap.restype = wt.HBITMAP

        _gdi32.SelectObject.argtypes = [wt.HDC, wt.HGDIOBJ]
        _gdi32.SelectObject.restype = wt.HGDIOBJ

        _gdi32.DeleteObject.argtypes = [wt.HGDIOBJ]
        _gdi32.DeleteObject.restype = wt.BOOL

        _gdi32.DeleteDC.argtypes = [wt.HDC]
        _gdi32.DeleteDC.restype = wt.BOOL

        _gdi32.GetDIBits.argtypes = [
            wt.HDC,
            wt.HBITMAP,
            wt.UINT,
            wt.UINT,
            ctypes.c_void_p,
            ctypes.c_void_p,
            wt.UINT,
        ]
        _gdi32.GetDIBits.restype = ctypes.c_int

    _user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    _user32.GetAsyncKeyState.restype = ctypes.c_short

    _user32.keybd_event.argtypes = [wt.BYTE, wt.BYTE, wt.DWORD, ctypes.c_size_t]
    _user32.keybd_event.restype = None

    _user32.mouse_event.argtypes = [wt.DWORD, wt.DWORD, wt.DWORD, ctypes.c_int, ctypes.c_size_t]
    _user32.mouse_event.restype = None

    _user32.GetCursorPos.argtypes = [ctypes.POINTER(wt.POINT)]
    _user32.GetCursorPos.restype = wt.BOOL

    _user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
    _user32.SetCursorPos.restype = wt.BOOL

    _user32.SetWindowsHookExW.argtypes = [ctypes.c_int, ctypes.c_void_p, wt.HINSTANCE, wt.DWORD]
    _user32.SetWindowsHookExW.restype = HHOOK

    _user32.CallNextHookEx.argtypes = [HHOOK, ctypes.c_int, wt.WPARAM, wt.LPARAM]
    _user32.CallNextHookEx.restype = LRESULT

    _user32.UnhookWindowsHookEx.argtypes = [HHOOK]
    _user32.UnhookWindowsHookEx.restype = wt.BOOL

    _user32.GetMessageW.argtypes = [ctypes.POINTER(wt.MSG), wt.HWND, wt.UINT, wt.UINT]
    _user32.GetMessageW.restype = wt.BOOL

    _user32.TranslateMessage.argtypes = [ctypes.POINTER(wt.MSG)]
    _user32.TranslateMessage.restype = wt.BOOL

    _user32.DispatchMessageW.argtypes = [ctypes.POINTER(wt.MSG)]
    _user32.DispatchMessageW.restype = LRESULT

    _kernel32.GetCurrentThreadId.argtypes = []
    _kernel32.GetCurrentThreadId.restype = wt.DWORD

    _kernel32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
    _kernel32.OpenProcess.restype = wt.HANDLE

    _kernel32.QueryFullProcessImageNameW.argtypes = [
        wt.HANDLE,
        wt.DWORD,
        wt.LPWSTR,
        ctypes.POINTER(wt.DWORD),
    ]
    _kernel32.QueryFullProcessImageNameW.restype = wt.BOOL

    _kernel32.CloseHandle.argtypes = [wt.HANDLE]
    _kernel32.CloseHandle.restype = wt.BOOL

    if _dwmapi is not None:
        _dwmapi.DwmGetWindowAttribute.argtypes = [
            wt.HWND,
            wt.DWORD,
            ctypes.c_void_p,
            wt.DWORD,
        ]
        _dwmapi.DwmGetWindowAttribute.restype = ctypes.HRESULT

    if _shell32 is not None:
        _shell32.SHEmptyRecycleBinW.argtypes = [wt.HWND, wt.LPCWSTR, wt.DWORD]
        _shell32.SHEmptyRecycleBinW.restype = ctypes.HRESULT


_configure_win32_ctypes()


_NATIVE_TASKBAR_STATE: int | None = None


def _native_taskbar_appbar_state(msg: int, lparam: int = 0) -> int:
    """SHAppBarMessage sur la barre Windows native (ABM_GETSTATE = 4, ABM_SETSTATE = 10)."""
    if sys.platform != "win32" or _shell32 is None or _user32 is None:
        return 0
    tray = _user32.FindWindowW("Shell_TrayWnd", None)
    if not tray:
        return 0
    fn = _shell32.SHAppBarMessage
    fn.argtypes = [ctypes.wintypes.DWORD, ctypes.POINTER(_APPBARDATA)]
    fn.restype = ctypes.c_size_t
    abd = _APPBARDATA()
    abd.cbSize = ctypes.sizeof(_APPBARDATA)
    abd.hWnd = tray
    abd.lParam = lparam
    return int(fn(msg, ctypes.byref(abd)))


def set_native_taskbar_autohide(enable: bool) -> None:
    """Masquage auto de la barre Windows pour libérer l'espace écran."""
    global _NATIVE_TASKBAR_STATE
    try:
        if enable:
            if _NATIVE_TASKBAR_STATE is not None:
                return
            cur = _native_taskbar_appbar_state(4)
            _NATIVE_TASKBAR_STATE = cur
            if not (cur & 1):
                _native_taskbar_appbar_state(10, cur | 1)
        else:
            if _NATIVE_TASKBAR_STATE is None:
                return
            orig = _NATIVE_TASKBAR_STATE
            _NATIVE_TASKBAR_STATE = None
            if not (orig & 1):
                _native_taskbar_appbar_state(10, orig & ~1)
    except Exception:
        pass


def set_windows_taskbar_visible(visible: bool) -> None:
    """Masque ou affiche la barre des tâches native de Windows."""
    if sys.platform != "win32" or _user32 is None:
        return
    try:
        if not visible:
            set_native_taskbar_autohide(True)
        cmd = 5 if visible else 0
        tray = _user32.FindWindowW("Shell_TrayWnd", None)
        if tray:
            _user32.ShowWindow(tray, cmd)
        sec_tray = None
        while True:
            sec_tray = _user32.FindWindowExW(None, sec_tray, "Shell_SecondaryTrayWnd", None)
            if not sec_tray:
                break
            _user32.ShowWindow(sec_tray, cmd)
        if visible:
            set_native_taskbar_autohide(False)
    except Exception:
        pass


atexit.register(lambda: set_windows_taskbar_visible(True))


def force_bring_to_front(widget: QWidget) -> None:
    """Ramène proprement une fenêtre Qt au premier plan sous Windows."""
    try:
        if widget.isMinimized():
            widget.showNormal()
        elif not widget.isVisible():
            widget.showFullScreen()
        widget.raise_()
        widget.activateWindow()
        if sys.platform == "win32" and _user32 is not None and _kernel32 is not None:
            hwnd = int(widget.winId())
            _user32.AllowSetForegroundWindow(0xFFFFFFFF)
            fg = _user32.GetForegroundWindow()
            cur_tid = _kernel32.GetCurrentThreadId()
            fg_tid = _user32.GetWindowThreadProcessId(fg, None) if fg else 0
            if fg_tid and fg_tid != cur_tid:
                _user32.AttachThreadInput(fg_tid, cur_tid, True)
                _user32.BringWindowToTop(hwnd)
                _user32.SetForegroundWindow(hwnd)
                _user32.AttachThreadInput(fg_tid, cur_tid, False)
            else:
                _user32.BringWindowToTop(hwnd)
                _user32.SetForegroundWindow(hwnd)
    except Exception:
        pass


def focus_native_window(hwnd: int) -> None:
    """Active et restaure une fenêtre Windows native par son HWND."""
    if sys.platform != "win32" or _user32 is None or not hwnd:
        return
    try:
        if not _user32.IsWindow(hwnd):
            return
        if _user32.IsIconic(hwnd):
            _user32.ShowWindow(hwnd, 9)

        _user32.AllowSetForegroundWindow(0xFFFFFFFF)
        fg = _user32.GetForegroundWindow()
        cur_tid = _kernel32.GetCurrentThreadId() if _kernel32 else 0
        fg_tid = _user32.GetWindowThreadProcessId(fg, None) if fg else 0
        target_tid = _user32.GetWindowThreadProcessId(hwnd, None)

        attached_fg = False
        attached_target = False
        if fg_tid and fg_tid != cur_tid:
            attached_fg = bool(_user32.AttachThreadInput(fg_tid, cur_tid, True))
        if target_tid and target_tid != cur_tid and target_tid != fg_tid:
            attached_target = bool(_user32.AttachThreadInput(target_tid, cur_tid, True))

        try:
            _user32.BringWindowToTop(hwnd)
            _user32.SetForegroundWindow(hwnd)
            if hasattr(_user32, "SwitchToThisWindow"):
                _user32.SwitchToThisWindow(hwnd, True)
        finally:
            if attached_target:
                _user32.AttachThreadInput(target_tid, cur_tid, False)
            if attached_fg:
                _user32.AttachThreadInput(fg_tid, cur_tid, False)
    except Exception:
        pass


def close_native_window(hwnd: int) -> None:
    """Envoie un message WM_CLOSE à une fenêtre Windows native."""
    if sys.platform != "win32" or _user32 is None or not hwnd:
        return
    try:
        if _user32.IsWindow(hwnd):
            _user32.PostMessageW(hwnd, 0x0010, 0, 0)
    except Exception:
        pass


def capture_window_thumbnail(hwnd: int, target_w: int = 196, target_h: int = 108) -> QPixmap | None:
    """Capture un aperçu miniature d'une fenêtre Windows."""
    if (
        sys.platform != "win32"
        or _user32 is None
        or _gdi32 is None
        or not hwnd
        or not hasattr(_user32, "PrintWindow")
    ):
        return None
    try:
        if not _user32.IsWindow(hwnd) or _user32.IsIconic(hwnd):
            return None
        rect = ctypes.wintypes.RECT()
        if not _user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return None
        w = rect.right - rect.left
        h = rect.bottom - rect.top
        if w < 40 or h < 40 or w > 7680 or h > 4320:
            return None

        hwnd_dc = _user32.GetDC(hwnd)
        if not hwnd_dc:
            return None
        mem_dc = _gdi32.CreateCompatibleDC(hwnd_dc)
        if not mem_dc:
            _user32.ReleaseDC(hwnd, hwnd_dc)
            return None

        bmp = _gdi32.CreateCompatibleBitmap(hwnd_dc, w, h)
        if not bmp:
            _gdi32.DeleteDC(mem_dc)
            _user32.ReleaseDC(hwnd, hwnd_dc)
            return None

        old_obj = _gdi32.SelectObject(mem_dc, bmp)
        try:
            PW_RENDERFULLCONTENT = 0x00000002
            ok = _user32.PrintWindow(hwnd, mem_dc, PW_RENDERFULLCONTENT)
            if not ok:
                ok = _user32.PrintWindow(hwnd, mem_dc, 0)
            if not ok:
                return None

            class BITMAPINFOHEADER(ctypes.Structure):
                _fields_ = [
                    ("biSize", ctypes.wintypes.DWORD),
                    ("biWidth", ctypes.c_long),
                    ("biHeight", ctypes.c_long),
                    ("biPlanes", ctypes.c_uint16),
                    ("biBitCount", ctypes.c_uint16),
                    ("biCompression", ctypes.wintypes.DWORD),
                    ("biSizeImage", ctypes.wintypes.DWORD),
                    ("biXPelsPerMeter", ctypes.c_long),
                    ("biYPelsPerMeter", ctypes.c_long),
                    ("biClrUsed", ctypes.wintypes.DWORD),
                    ("biClrImportant", ctypes.wintypes.DWORD),
                ]

            bmi = BITMAPINFOHEADER()
            bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
            bmi.biWidth = w
            bmi.biHeight = -h
            bmi.biPlanes = 1
            bmi.biBitCount = 32
            bmi.biCompression = 0

            buf_size = w * h * 4
            buf = ctypes.create_string_buffer(buf_size)
            lines = _gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)
            if lines <= 0:
                return None

            raw = buf.raw
            step = max(4, (buf_size // 24) & ~3)
            has_visible_pixel = False
            for pos in range(0, buf_size - 3, step):
                if raw[pos] > 6 or raw[pos + 1] > 6 or raw[pos + 2] > 6:
                    has_visible_pixel = True
                    break
            if not has_visible_pixel:
                return None

            img = QImage(raw, w, h, w * 4, QImage.Format.Format_RGB32).copy()
            pix = QPixmap.fromImage(img).scaled(
                QSize(target_w, target_h),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            return pix
        finally:
            _gdi32.SelectObject(mem_dc, old_obj)
            _gdi32.DeleteObject(bmp)
            _gdi32.DeleteDC(mem_dc)
            _user32.ReleaseDC(hwnd, hwnd_dc)
    except Exception:
        return None


def is_pygame_window(hwnd: int, title: str = "", cls_name: str = "", exe_path: str = "") -> bool:
    """Détecte si une fenêtre Windows correspond à une fenêtre Pygame / SDL."""
    low_title = title.lower()
    low_cls = cls_name.lower()
    low_exe = os.path.basename(exe_path).lower() if exe_path else ""
    if "pygame" in low_title or "pygame" in low_cls:
        return True
    if low_cls == "sdl_app" and ("python" in low_exe or "pygame" in low_title):
        return True
    return False


def make_monogram_icon(color_hex: str, text: str) -> QIcon:
    """Génère une icône badge moderne avec monogramme."""
    cache_k = f"mono:{color_hex}:{text}"
    if cache_k in ICON_CACHE:
        return ICON_CACHE[cache_k]
    pix = QPixmap(64, 64)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QBrush(QColor(color_hex)))
    p.setPen(QPen(QColor(255, 255, 255, 50), 2))
    p.drawRoundedRect(4, 4, 56, 56, 14, 14)
    p.setPen(QColor("#ffffff"))
    font_size = 13 if len(text) >= 4 else 16
    p.setFont(QFont("Segoe UI", font_size, QFont.Weight.Bold))
    p.drawText(pix.rect(), Qt.AlignmentFlag.AlignCenter, text[:4].upper())
    p.end()
    return cache_icon(cache_k, QIcon(pix))


def _get_process_exe_for_hwnd(hwnd: int) -> str:
    """Récupère le chemin de l'exécutable associé à un HWND Windows."""
    if sys.platform != "win32" or _user32 is None or _kernel32 is None:
        return ""
    try:
        pid = ctypes.wintypes.DWORD()
        _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return ""
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        h_proc = _kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value
        )
        if not h_proc:
            return ""
        try:
            buf = ctypes.create_unicode_buffer(1024)
            size = ctypes.wintypes.DWORD(1024)
            if _kernel32.QueryFullProcessImageNameW(
                h_proc, 0, buf, ctypes.byref(size)
            ):
                return buf.value
        finally:
            _kernel32.CloseHandle(h_proc)
    except Exception:
        pass
    return ""


def enumerate_open_windows(exclude_hwnd: int = 0) -> list[dict]:
    """Liste les fenêtres applicatives ouvertes sous Windows."""
    if sys.platform != "win32" or _user32 is None:
        return []

    results: list[dict] = []
    provider = shared_icon_provider()
    GWL_EXSTYLE = -20
    WS_EX_TOOLWINDOW = 0x00000080
    WS_EX_APPWINDOW = 0x00040000
    GW_OWNER = 4
    DWMWA_CLOAKED = 14

    IGNORED_CLASSES = {
        "Progman",
        "WorkerW",
        "Shell_TrayWnd",
        "Shell_SecondaryTrayWnd",
        "DV2ControlHost",
        "Windows.UI.Core.CoreWindow",
        "ForegroundStaging",
        "ApplicationManager_DesktopShellWindow",
        "MultitaskingViewFrame",
        "TaskListThumbnailWnd",
    }
    IGNORED_TITLES = {
        "program manager",
        "windows input experience",
        "microsoft text input application",
        "expérience d'entrée windows",
        "expérience d’entrée windows",
    }
    IGNORED_EXES = {"screenclippinghost.exe", "snippingtool.exe"}

    WNDENUMPROC = ctypes.WINFUNCTYPE(
        ctypes.wintypes.BOOL, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM
    )

    def _callback(hwnd: int, _lparam: int) -> bool:
        if not hwnd or int(hwnd) == exclude_hwnd:
            return True
        if not _user32.IsWindowVisible(hwnd):
            return True

        cls_name = ""
        cls_buf = ctypes.create_unicode_buffer(256)
        if _user32.GetClassNameW(hwnd, cls_buf, 256) > 0:
            cls_name = cls_buf.value
            if cls_name in IGNORED_CLASSES:
                return True

        ex_style = _user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if ex_style & WS_EX_TOOLWINDOW:
            return True
        owner = _user32.GetWindow(hwnd, GW_OWNER)
        if owner and not (ex_style & WS_EX_APPWINDOW):
            return True

        if _dwmapi is not None:
            cloaked = ctypes.c_int(0)
            res = _dwmapi.DwmGetWindowAttribute(
                hwnd, DWMWA_CLOAKED, ctypes.byref(cloaked), ctypes.sizeof(cloaked)
            )
            if res == 0 and cloaked.value != 0:
                return True

        rect = ctypes.wintypes.RECT()
        if _user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            if (rect.right - rect.left) <= 1 or (rect.bottom - rect.top) <= 1:
                return True

        length = _user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        _user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title or title.lower() in IGNORED_TITLES or "program manager" in title.lower():
            return True

        exe_path = _get_process_exe_for_hwnd(hwnd)
        if exe_path:
            if os.path.basename(exe_path).lower() in IGNORED_EXES:
                return True

        pg_flag = is_pygame_window(int(hwnd), title, cls_name, exe_path)
        if pg_flag:
            icon = make_monogram_icon("#16a34a", "PG")
        elif exe_path and os.path.exists(exe_path):
            icon = get_rich_file_icon(exe_path, provider)
        else:
            initials = "".join(w[0] for w in title.split()[:2]).upper() or "WIN"
            icon = make_monogram_icon("#2563eb", initials)

        results.append({
            "hwnd": int(hwnd),
            "title": title,
            "icon": icon,
            "class_name": cls_name,
            "is_pygame": pg_flag,
        })
        return True

    try:
        _user32.EnumWindows(WNDENUMPROC(_callback), 0)
    except Exception:
        pass
    return results


def format_size(size_bytes: int) -> str:
    """Formate une taille en octets de manière lisible."""
    if size_bytes < 1024:
        return f"{size_bytes} o"
    for unit in ("Ko", "Mo", "Go", "To"):
        size_bytes_f = size_bytes / 1024.0
        if size_bytes_f < 1024.0:
            return f"{size_bytes_f:.1f} {unit}"
        size_bytes = int(size_bytes_f)
    return f"{size_bytes} To"


def get_available_drives() -> list[str]:
    """Retourne la liste des lecteurs disponibles."""
    if sys.platform != "win32":
        return ["/"]
    drives = []
    bitmask = ctypes.windll.kernel32.GetLogicalDrives()
    for letter in string.ascii_uppercase:
        if bitmask & 1:
            drives.append(f"{letter}:\\")
        bitmask >>= 1
    return drives


def get_rich_file_icon(path: str, provider: QFileIconProvider) -> QIcon:
    """Extrait l'icône Windows haute définition d'un fichier, dossier ou raccourci."""
    if path in ICON_CACHE:
        return ICON_CACHE[path]
    if path == RECYCLE_BIN_TOKEN:
        return make_monogram_icon("#334155", "DEL")

    try:
        lower = path.lower()
        if lower.endswith(".url"):
            cfg = configparser.ConfigParser(interpolation=None)
            cfg.read(path, encoding="utf-8", errors="ignore")
            if cfg.has_section("InternetShortcut"):
                ico_file = cfg.get("InternetShortcut", "IconFile", fallback="").strip('"')
                if ico_file and os.path.exists(ico_file):
                    ico = provider.icon(QFileInfo(ico_file))
                    if not ico.isNull():
                        return cache_icon(path, ico)
            return make_monogram_icon("#0284c7", "WEB")

        info = QFileInfo(path)
        ico = provider.icon(info)
        if not ico.isNull():
            return cache_icon(path, ico)
    except Exception:
        pass

    ext = Path(path).suffix.lstrip(".").upper() or ("DIR" if os.path.isdir(path) else "FILE")
    return make_monogram_icon("#334155", ext[:4])


def detect_item_category(path: str) -> str:
    """Détermine la catégorie visuelle d'une tuile Big Picture."""
    if path == RECYCLE_BIN_TOKEN:
        return "SYSTÈME"
    if os.path.isdir(path):
        return "DOSSIER"
    low = path.lower()
    if low.endswith(".url"):
        try:
            content = Path(path).read_text(encoding="utf-8", errors="ignore").lower()
            if "steam://" in content or "epic" in content:
                return "JEU / STEAM"
        except Exception:
            pass
        return "RACCOURCI WEB"
    if low.endswith((".exe", ".lnk", ".bat", ".cmd", ".msi")):
        return "APPLICATION"
    if low.endswith((".mp4", ".mkv", ".avi", ".mp3", ".flac", ".wav")):
        return "MÉDIA"
    return "FICHIER"


def open_path(path: str) -> None:
    """Ouvre un fichier, dossier, URL ou la Corbeille Windows."""
    try:
        if path == RECYCLE_BIN_TOKEN:
            if sys.platform == "win32":
                subprocess.Popen(["explorer.exe", "shell:RecycleBinFolder"])
            return
        if sys.platform == "win32":
            os.startfile(path)
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception:
        pass


def open_windows_settings() -> None:
    """Ouvre les paramètres natifs de Windows."""
    if sys.platform == "win32":
        try:
            os.startfile("ms-settings:")
        except Exception:
            subprocess.Popen(["control.exe"])


def move_to_recycle_bin(path: str) -> bool:
    """Déplace un fichier ou dossier vers la Corbeille Windows."""
    if not os.path.exists(path):
        return False
    if sys.platform != "win32" or _shell32 is None:
        if os.path.isdir(path):
            shutil.rmtree(path, ignore_errors=True)
        else:
            os.remove(path)
        return True

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [
            ("hwnd", ctypes.wintypes.HWND),
            ("wFunc", ctypes.wintypes.UINT),
            ("pFrom", ctypes.wintypes.LPCWSTR),
            ("pTo", ctypes.wintypes.LPCWSTR),
            ("fFlags", ctypes.c_uint16),
            ("fAnyOperationsAborted", ctypes.wintypes.BOOL),
            ("hNameMappings", ctypes.c_void_p),
            ("lpszProgressTitle", ctypes.wintypes.LPCWSTR),
        ]

    FO_DELETE = 3
    FOF_SILENT = 0x0004
    FOF_NOCONFIRMATION = 0x0010
    FOF_ALLOWUNDO = 0x0040

    op = SHFILEOPSTRUCTW()
    op.wFunc = FO_DELETE
    op.pFrom = os.path.abspath(path) + "\0\0"
    op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT
    res = _shell32.SHFileOperationW(ctypes.byref(op))
    return res == 0


def get_recycle_bin_stats() -> tuple[int, int]:
    """Retourne (nombre_elements, taille_octets) de la Corbeille Windows."""
    if sys.platform != "win32" or _shell32 is None:
        return (0, 0)

    class SHQUERYRBINFO(ctypes.Structure):
        _fields_ = [
            ("cbSize", ctypes.wintypes.DWORD),
            ("i64Size", ctypes.c_int64),
            ("i64NumItems", ctypes.c_int64),
        ]

    info = SHQUERYRBINFO()
    info.cbSize = ctypes.sizeof(SHQUERYRBINFO)
    res = _shell32.SHQueryRecycleBinW(None, ctypes.byref(info))
    if res == 0:
        return (max(0, int(info.i64NumItems)), max(0, int(info.i64Size)))
    return (0, 0)


def empty_windows_recycle_bin(hwnd: int = 0) -> None:
    """Vide la Corbeille Windows."""
    if sys.platform == "win32" and _shell32 is not None:
        try:
            _shell32.SHEmptyRecycleBinW(hwnd, None, 0x00000001)
        except Exception:
            pass


def install_item_to_novashell_desktop(src_path: str) -> bool:
    """Ajoute un raccourci ou fichier dans ~/novashell~desktop."""
    if not src_path or not os.path.exists(src_path):
        return False
    dest_dir = ensure_novashell_desktop()
    src = Path(src_path)
    try:
        if src.suffix.lower() in (".lnk", ".url"):
            shutil.copy2(str(src), str(dest_dir / src.name))
            return True

        if sys.platform == "win32":
            lnk_path = dest_dir / f"{src.stem}.lnk"
            ps_script = (
                f"$ws = New-Object -ComObject WScript.Shell; "
                f"$s = $ws.CreateShortcut('{str(lnk_path).replace(chr(39), chr(39)*2)}'); "
                f"$s.TargetPath = '{str(src).replace(chr(39), chr(39)*2)}'; "
                f"$s.WorkingDirectory = '{str(src.parent).replace(chr(39), chr(39)*2)}'; "
                f"$s.Save()"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                creationflags=NO_WINDOW_FLAG,
                check=False,
            )
            return lnk_path.exists()

        shutil.copy2(str(src), str(dest_dir / src.name))
        return True
    except Exception:
        return False


def install_items_batch_to_novashell_desktop(paths: list[str]) -> int:
    """Ajoute en lot des éléments vers ~/novashell~desktop."""
    count = 0
    for p in paths:
        if install_item_to_novashell_desktop(p):
            count += 1
    return count


# =====================================================================
# CONTRÔLEUR MATÉRIEL WINDOWS (VOLUME, LUMINOSITÉ, WI-FI, MÉDIA)
# =====================================================================
class SystemHardwareController:
    """Pilote le volume, la luminosité, le Wi-Fi et les touches multimédias."""

    def __init__(self) -> None:
        self._cached_vol = 65
        self._cached_bri = 80
        self._muted = False

    def get_volume(self) -> int:
        if PYCAW_AVAILABLE and sys.platform == "win32":
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                val = int(round(volume.GetMasterVolumeLevelScalar() * 100))
                self._cached_vol = max(0, min(100, val))
                return self._cached_vol
            except Exception:
                pass
        return self._cached_vol

    def set_volume(self, percent: int) -> None:
        percent = max(0, min(100, int(percent)))
        self._cached_vol = percent
        if PYCAW_AVAILABLE and sys.platform == "win32":
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMasterVolumeLevelScalar(percent / 100.0, None)
            except Exception:
                pass

    def toggle_mute(self) -> bool:
        self._muted = not self._muted
        if PYCAW_AVAILABLE and sys.platform == "win32":
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                current = bool(volume.GetMute())
                self._muted = not current
                volume.SetMute(1 if self._muted else 0, None)
                return self._muted
            except Exception:
                pass
        self.send_media_key(0xAD)
        return self._muted

    def get_brightness(self) -> int:
        if SBC_AVAILABLE:
            try:
                vals = sbc.get_brightness()
                if isinstance(vals, list) and vals:
                    self._cached_bri = int(vals[0])
                    return self._cached_bri
                if isinstance(vals, (int, float)):
                    self._cached_bri = int(vals)
                    return self._cached_bri
            except Exception:
                pass
        return self._cached_bri

    def set_brightness(self, percent: int) -> None:
        percent = max(10, min(100, int(percent)))
        self._cached_bri = percent
        if SBC_AVAILABLE:
            try:
                sbc.set_brightness(percent)
                return
            except Exception:
                pass
        if sys.platform == "win32":
            ps_cmd = (
                f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods)"
                f".WmiSetBrightness(1,{percent})"
            )
            subprocess.Popen(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=NO_WINDOW_FLAG,
            )

    def get_wifi_status(self) -> tuple[bool, str]:
        if sys.platform != "win32":
            return (True, "Réseau")
        try:
            out = subprocess.check_output(
                ["netsh", "wlan", "show", "interfaces"],
                creationflags=NO_WINDOW_FLAG,
                timeout=3,
            ).decode("utf-8", errors="ignore")
            connected = False
            ssid = "Connecté"
            for line in out.splitlines():
                stripped = line.strip()
                if stripped.lower().startswith("state") or stripped.lower().startswith("état"):
                    if "connected" in stripped.lower() or "connect" in stripped.lower():
                        connected = True
                elif stripped.startswith("SSID") and "BSSID" not in stripped:
                    parts = stripped.split(":", 1)
                    if len(parts) == 2 and parts[1].strip():
                        ssid = parts[1].strip()
            return (connected, ssid if connected else "Déconnecté")
        except Exception:
            return (False, "Hors ligne")

    def set_wifi_enabled(self, enabled: bool) -> None:
        if sys.platform != "win32":
            return
        state = "enable" if enabled else "disable"
        subprocess.Popen(
            ["netsh", "interface", "set", "interface", "Wi-Fi", state],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=NO_WINDOW_FLAG,
        )

    @staticmethod
    def send_media_key(vk_code: int) -> None:
        if sys.platform == "win32" and _user32 is not None:
            _user32.keybd_event(vk_code, 0, 0, 0)
            _user32.keybd_event(vk_code, 0, 2, 0)


# =====================================================================
# WORKERS EN ARRIÈRE-PLAN (TÉLÉMÉTRIE, MATÉRIEL, INDEXATION, RECHERCHE)
# =====================================================================
class HardwareSyncWorker(QThread):
    synced = pyqtSignal(int, int, bool, str)

    def __init__(self, hw: SystemHardwareController) -> None:
        super().__init__()
        self.hw = hw

    def run(self) -> None:
        vol = self.hw.get_volume()
        bri = self.hw.get_brightness()
        connected, ssid = self.hw.get_wifi_status()
        self.synced.emit(vol, bri, connected, ssid)


class SystemMonitorWorker(QThread):
    telemetry_updated = pyqtSignal(float, float)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._running = True
        self.paused = False

    def stop(self) -> None:
        self._running = False
        self.quit()
        self.wait(600)

    def run(self) -> None:
        while self._running:
            if not self.paused:
                cpu = 0.0
                ram = 0.0
                if PSUTIL_AVAILABLE:
                    try:
                        cpu = float(psutil.cpu_percent(interval=None))
                        ram = float(psutil.virtual_memory().percent)
                    except Exception:
                        pass
                elif sys.platform == "win32":
                    try:
                        class MEMORYSTATUSEX(ctypes.Structure):
                            _fields_ = [
                                ("dwLength", ctypes.wintypes.DWORD),
                                ("dwMemoryLoad", ctypes.wintypes.DWORD),
                                ("ullTotalPhys", ctypes.c_uint64),
                                ("ullAvailPhys", ctypes.c_uint64),
                                ("ullTotalPageFile", ctypes.c_uint64),
                                ("ullAvailPageFile", ctypes.c_uint64),
                                ("ullTotalVirtual", ctypes.c_uint64),
                                ("ullAvailVirtual", ctypes.c_uint64),
                                ("sullAvailExtendedVirtual", ctypes.c_uint64),
                            ]

                        mem = MEMORYSTATUSEX()
                        mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
                        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
                        ram = float(mem.dwMemoryLoad)
                    except Exception:
                        pass
                self.telemetry_updated.emit(cpu, ram)
            self.msleep(1400)


class AppScannerWorker(QThread):
    apps_scanned = pyqtSignal(list)

    def __init__(self) -> None:
        super().__init__()
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        roots = []
        if sys.platform == "win32":
            prog_data = os.environ.get("ProgramData", r"C:\ProgramData")
            app_data = os.environ.get("APPDATA", "")
            roots.extend([
                Path(prog_data) / "Microsoft" / "Windows" / "Start Menu" / "Programs",
                Path(app_data) / "Microsoft" / "Windows" / "Start Menu" / "Programs",
            ])
        else:
            roots.append(Path("/usr/share/applications"))

        seen: set[str] = set()
        apps: list[tuple[str, str]] = []

        for root in roots:
            if self._cancelled:
                return
            if not root.exists():
                continue
            for dirpath, _dirnames, filenames in os.walk(root):
                if self._cancelled:
                    return
                for fname in filenames:
                    low = fname.lower()
                    if not low.endswith((".lnk", ".exe", ".url", ".desktop")):
                        continue
                    if any(skip in low for skip in ("uninstall", "désinstaller", "readme", "help", "aide")):
                        continue
                    stem = Path(fname).stem
                    key = stem.lower()
                    if key in seen:
                        continue
                    seen.add(key)
                    apps.append((stem, os.path.join(dirpath, fname)))

        apps.sort(key=lambda x: x[0].lower())
        if not self._cancelled:
            self.apps_scanned.emit(apps)


class GlobalFileSearchWorker(QThread):
    results_ready = pyqtSignal(list)

    def __init__(self, query: str, max_results: int = 120) -> None:
        super().__init__()
        self.query = query.lower()
        self.max_results = max_results
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        home = Path.home()
        roots = [
            NOVASHELL_DESKTOP_DIR,
            home / "Desktop",
            home / "Documents",
            home / "Downloads",
            home / "Pictures",
            home / "Music",
            home / "Videos",
        ]
        found: list[str] = []
        seen: set[str] = set()

        for root in roots:
            if self._cancelled or len(found) >= self.max_results:
                break
            if not root.exists():
                continue
            for dirpath, dirnames, filenames in os.walk(root):
                if self._cancelled or len(found) >= self.max_results:
                    break
                dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != "node_modules"]
                for d in dirnames:
                    if self.query in d.lower():
                        full = os.path.join(dirpath, d)
                        if full not in seen:
                            seen.add(full)
                            found.append(full)
                            if len(found) >= self.max_results:
                                break
                for f in filenames:
                    if self.query in f.lower():
                        full = os.path.join(dirpath, f)
                        if full not in seen:
                            seen.add(full)
                            found.append(full)
                            if len(found) >= self.max_results:
                                break

        if not self._cancelled:
            self.results_ready.emit(found)


# =====================================================================
# HOOK CLAVIER WINDOWS BAS NIVEAU
# =====================================================================
class WindowsLowLevelKeyboardHook(QObject):
    """Intercepte Win et Alt+Tab au niveau système sous Windows."""

    win_menu_triggered = pyqtSignal()
    win_shortcut_triggered = pyqtSignal(str)
    alt_tab_triggered = pyqtSignal(int)
    alt_released = pyqtSignal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._thread: threading.Thread | None = None
        self._thread_id: int = 0
        self._hook_id = None
        self._hook_proc = None
        self._win_down = False
        self._win_combo_used = False
        self._alt_tab_active = False
        self.enabled = True

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        self._win_down = False
        self._win_combo_used = False
        self._alt_tab_active = False

    def start(self) -> None:
        if sys.platform != "win32" or _user32 is None:
            return
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if sys.platform != "win32" or _user32 is None:
            return
        if self._thread_id:
            _user32.PostThreadMessageW(self._thread_id, 0x0012, 0, 0)

    def _run_loop(self) -> None:
        WH_KEYBOARD_LL = 13
        WM_KEYDOWN = 0x0100
        WM_KEYUP = 0x0101
        WM_SYSKEYDOWN = 0x0104
        WM_SYSKEYUP = 0x0105
        LLKHF_ALTDOWN = 0x00000020
        VK_TAB = 0x09
        VK_SHIFT = 0x10
        VK_LSHIFT = 0xA0
        VK_RSHIFT = 0xA1
        VK_MENU = 0x12
        VK_LMENU = 0xA4
        VK_RMENU = 0xA5
        VK_LWIN = 0x5B
        VK_RWIN = 0x5C

        class KBDLLHOOKSTRUCT(ctypes.Structure):
            _fields_ = [
                ("vkCode", ctypes.wintypes.DWORD),
                ("scanCode", ctypes.wintypes.DWORD),
                ("flags", ctypes.wintypes.DWORD),
                ("time", ctypes.wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t),
            ]

        HOOKPROC = ctypes.WINFUNCTYPE(
            ctypes.wintypes.LPARAM,
            ctypes.c_int,
            ctypes.wintypes.WPARAM,
            ctypes.wintypes.LPARAM,
        )

        def _low_level_handler(nCode: int, wParam: int, lParam: int) -> int:
            try:
                if self.enabled and nCode >= 0 and lParam:
                    kb = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    vk = kb.vkCode
                    is_down = wParam in (WM_KEYDOWN, WM_SYSKEYDOWN)
                    is_up = wParam in (WM_KEYUP, WM_SYSKEYUP)

                    if vk in (VK_LWIN, VK_RWIN):
                        if is_down:
                            if not self._win_down:
                                self._win_down = True
                                self._win_combo_used = False
                            return 1
                        if is_up:
                            was_combo = self._win_combo_used
                            self._win_down = False
                            self._win_combo_used = False
                            if not was_combo:
                                self.win_menu_triggered.emit()
                            return 1

                    if self._win_down and is_down:
                        self._win_combo_used = True
                        if vk == ord("I"):
                            self.win_shortcut_triggered.emit("I")
                            return 1
                        if vk == ord("E"):
                            self.win_shortcut_triggered.emit("E")
                            return 1

                    alt_held = bool(
                        (kb.flags & LLKHF_ALTDOWN)
                        or (_user32.GetAsyncKeyState(VK_MENU) & 0x8000)
                        or (_user32.GetAsyncKeyState(VK_LMENU) & 0x8000)
                        or (_user32.GetAsyncKeyState(VK_RMENU) & 0x8000)
                    )
                    shift_held = bool(
                        (_user32.GetAsyncKeyState(VK_SHIFT) & 0x8000)
                        or (_user32.GetAsyncKeyState(VK_LSHIFT) & 0x8000)
                        or (_user32.GetAsyncKeyState(VK_RSHIFT) & 0x8000)
                    )

                    if vk == VK_TAB and alt_held:
                        if is_down:
                            self._alt_tab_active = True
                            self.alt_tab_triggered.emit(-1 if shift_held else 1)
                        return 1

                    if vk in (VK_MENU, VK_LMENU, VK_RMENU) and is_up and self._alt_tab_active:
                        self._alt_tab_active = False
                        self.alt_released.emit()
            except Exception:
                pass

            return _user32.CallNextHookEx(self._hook_id, nCode, wParam, lParam)

        self._thread_id = _kernel32.GetCurrentThreadId() if _kernel32 else 0
        self._hook_proc = HOOKPROC(_low_level_handler)
        self._hook_id = _user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._hook_proc, None, 0)
        if not self._hook_id:
            return

        msg = ctypes.wintypes.MSG()
        while _user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            _user32.TranslateMessage(ctypes.byref(msg))
            _user32.DispatchMessageW(ctypes.byref(msg))

        _user32.UnhookWindowsHookEx(self._hook_id)
        self._hook_id = None


# =====================================================================
# SYSTÈME DE MISES À JOUR NOVA OS
# =====================================================================
def _parse_version_tuple(ver_str: str) -> tuple[int, ...]:
    nums = re.findall(r"\d+", ver_str or "")
    return tuple(int(n) for n in nums) if nums else (0,)


def apply_novaos_update_from_file(source_path: str) -> tuple[bool, str]:
    src = Path(source_path)
    if not src.exists() or not src.is_file():
        return False, "Fichier de mise à jour introuvable."

    try:
        new_code = ""
        if src.suffix.lower() == ".zip":
            with zipfile.ZipFile(src, "r") as zf:
                candidates = [
                    n for n in zf.namelist()
                    if n.endswith("main.py") and not n.startswith("__MACOSX")
                ]
                if not candidates:
                    candidates = [
                        n for n in zf.namelist()
                        if n.endswith(".py") and not n.startswith("__MACOSX")
                    ]
                if not candidates:
                    return False, "Aucun fichier Python trouvé dans l'archive ZIP."
                new_code = zf.read(candidates[0]).decode("utf-8")
        else:
            new_code = src.read_text(encoding="utf-8")

        if "NovaDesktopShell" not in new_code:
            return False, "Le fichier sélectionné ne semble pas être une mise à jour Nova OS valide."

        compile(new_code, "main.py", "exec")

        target_file = Path(__file__).resolve()
        UPDATE_BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = UPDATE_BACKUP_DIR / f"main_backup_v{NOVA_OS_VERSION}_{stamp}.py"
        if target_file.exists():
            shutil.copy2(str(target_file), str(backup_file))

        backups = sorted(UPDATE_BACKUP_DIR.glob("main_backup_*.py"))
        for old_bk in backups[:-10]:
            old_bk.unlink(missing_ok=True)

        tmp_target = target_file.with_suffix(".py.upd")
        tmp_target.write_text(new_code, encoding="utf-8")
        tmp_target.replace(target_file)
        return True, f"Mise à jour installée (sauvegarde : {backup_file.name})."
    except SyntaxError as exc:
        return False, f"Erreur de syntaxe dans la mise à jour : {exc}"
    except Exception as exc:
        return False, f"Échec de l'installation : {exc}"


def restore_latest_novaos_backup() -> tuple[bool, str]:
    if not UPDATE_BACKUP_DIR.exists():
        return False, "Aucune sauvegarde disponible."
    backups = sorted(UPDATE_BACKUP_DIR.glob("main_backup_*.py"))
    if not backups:
        return False, "Aucune sauvegarde disponible."
    latest = backups[-1]
    try:
        target_file = Path(__file__).resolve()
        shutil.copy2(str(latest), str(target_file))
        return True, f"Sauvegarde restaurée : {latest.name}"
    except Exception as exc:
        return False, f"Erreur lors de la restauration : {exc}"


def restart_novaos_application() -> None:
    """Redémarre proprement Nova OS après une mise à jour."""
    try:
        set_windows_taskbar_visible(True)
    except Exception:
        pass

    app = QApplication.instance()

    # 1. Arrêt rapide et non-bloquant des QThreads (max 200 ms par thread)
    threads = set()
    if app:
        try:
            threads.update(app.findChildren(QThread))
            for widget in app.allWidgets():
                threads.update(widget.findChildren(QThread))
        except RuntimeError:
            pass

    for thread in threads:
        try:
            if thread.isRunning():
                thread.requestInterruption()
                thread.quit()
                thread.wait(200)  # Évite le crash "Destroyed while thread is still running"
        except RuntimeError:
            continue

    # 2. Détermination fiable de la commande et du répertoire de travail
    if getattr(sys, "frozen", False):
        exe_path = Path(sys.executable).resolve()
        command = [str(exe_path), *sys.argv[1:]]
        work_dir = str(exe_path.parent)
    else:
        script_path = Path(__file__).resolve()
        command = [sys.executable, str(script_path), *sys.argv[1:]]
        work_dir = str(script_path.parent)

    # 3. Flags Windows adaptés à une application graphique (GUI)
    creation_flags = 0
    if sys.platform == "win32":
        creation_flags = (
            getattr(subprocess, "DETACHED_PROCESS", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        )

    try:
        subprocess.Popen(
            command,
            cwd=work_dir,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
    except Exception:
        return

    if app:
        app.quit()

class UpdateCheckWorker(QThread):
    check_finished = pyqtSignal(bool, str, str, str)
    check_failed = pyqtSignal(str)

    def __init__(self, update_url: str) -> None:
        super().__init__()
        self.update_url = update_url.strip()

    def run(self) -> None:
        if not self.update_url:
            self.check_failed.emit(
                "Aucune URL de mise à jour configurée. Renseignez un lien ou installez un fichier local."
            )
            return

        try:
            req = urllib.request.Request(
                self.update_url,
                headers={"User-Agent": f"NovaOS/{NOVA_OS_VERSION}"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw_text = resp.read().decode("utf-8", errors="replace")

            latest_ver = ""
            notes = ""
            download_url = ""

            stripped = raw_text.lstrip()
            if stripped.startswith("{"):
                data = json.loads(raw_text)
                latest_ver = str(data.get("version") or data.get("tag_name") or "").lstrip("vV")
                notes = str(data.get("notes") or data.get("body") or "No notes provided.")
                download_url = str(data.get("download_url") or "")
                if not download_url and isinstance(data.get("assets"), list) and data["assets"]:
                    download_url = str(data["assets"][0].get("browser_download_url") or "")
                if not download_url and data.get("zipball_url"):
                    download_url = str(data["zipball_url"])
            else:
                m = re.search(r'NOVA_OS_VERSION\s*=\s*["\']([^"\']+)["\']', raw_text)
                if m:
                    latest_ver = m.group(1).strip()
                    notes = "Nouvelle version détectée depuis le fichier source distant."
                    download_url = self.update_url

            if not latest_ver:
                self.check_failed.emit("Impossible de lire le numéro de version distant.")
                return

            has_update = _parse_version_tuple(latest_ver) > _parse_version_tuple(NOVA_OS_VERSION)
            self.check_finished.emit(has_update, latest_ver, notes, download_url)
        except Exception as exc:
            self.check_failed.emit(f"Erreur réseau lors de la vérification : {exc}")


class UpdateDownloadWorker(QThread):
    download_finished = pyqtSignal(str)
    download_failed = pyqtSignal(str)

    def __init__(self, download_url: str) -> None:
        super().__init__()
        self.download_url = download_url.strip()

    def run(self) -> None:
        try:
            UPDATE_BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            ext = ".zip" if self.download_url.lower().endswith(".zip") else ".py"
            dest = UPDATE_BACKUP_DIR / f"downloaded_update{ext}"
            req = urllib.request.Request(
                self.download_url,
                headers={"User-Agent": f"NovaOS/{NOVA_OS_VERSION}"},
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                dest.write_bytes(resp.read())
            self.download_finished.emit(str(dest))
        except Exception as exc:
            self.download_failed.emit(f"Échec du téléchargement : {exc}")


class UpdateManagerWindow(QFrame):
    update_url_changed = pyqtSignal(str)
    toast_requested = pyqtSignal(str, str)

    def __init__(self, config: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.config = config
        self.setObjectName("UpdateManagerWindow")
        self.setFixedSize(640, 500)
        self.drag_pos: QPoint | None = None
        self.check_worker: UpdateCheckWorker | None = None
        self.download_worker: UpdateDownloadWorker | None = None
        self.pending_download_url = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("SYSTÈME DE MISES À JOUR — NOVA OS")
        title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        btn_close = QPushButton("×")
        btn_close.setFixedSize(32, 28)
        btn_close.clicked.connect(self.hide)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        status_card = QFrame()
        status_card.setObjectName("UpdateStatusCard")
        sc_layout = QVBoxLayout(status_card)
        sc_layout.setContentsMargins(16, 12, 16, 12)
        sc_layout.setSpacing(4)

        self.ver_lbl = QLabel(f"Version installée : Nova OS v{NOVA_OS_VERSION}  •  {get_jit_status_label()}")
        self.ver_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.status_lbl = QLabel("Prêt à vérifier les mises à jour.")
        self.status_lbl.setStyleSheet("font-size: 12px; opacity: 0.88;")
        sc_layout.addWidget(self.ver_lbl)
        sc_layout.addWidget(self.status_lbl)
        layout.addWidget(status_card)

        url_row = QHBoxLayout()
        url_row.addWidget(QLabel("Source URL :"))
        self.url_input = QLineEdit(self.config.get("update_url", ""))
        self.url_input.setPlaceholderText("URL manifeste JSON, GitHub Release API ou main.py brut...")
        self.url_input.textChanged.connect(self._on_url_edited)

        self.btn_check = QPushButton("Vérifier")
        self.btn_check.setFixedHeight(36)
        self.btn_check.clicked.connect(self.check_for_updates)

        url_row.addWidget(self.url_input, 1)
        url_row.addWidget(self.btn_check)
        layout.addLayout(url_row)

        layout.addWidget(QLabel("Notes de version / Journal des changements :"))
        self.notes_view = QTextEdit()
        self.notes_view.setReadOnly(True)
        self.notes_view.setPlainText(
            f"Nova OS v{NOVA_OS_VERSION}\n"
        )
        layout.addWidget(self.notes_view, 1)

        actions_row = QHBoxLayout()
        self.btn_install_remote = QPushButton("Télécharger & Installer")
        self.btn_install_remote.setFixedHeight(40)
        self.btn_install_remote.setEnabled(False)
        self.btn_install_remote.clicked.connect(self._download_and_install)

        self.btn_install_local = QPushButton("Installer depuis un fichier (.py / .zip)...")
        self.btn_install_local.setFixedHeight(40)
        self.btn_install_local.clicked.connect(self._install_from_local_file)

        actions_row.addWidget(self.btn_install_remote)
        actions_row.addWidget(self.btn_install_local)
        layout.addLayout(actions_row)

        bottom_row = QHBoxLayout()
        self.btn_restore = QPushButton("Restaurer la version précédente")
        self.btn_restore.clicked.connect(self._restore_backup)

        self.btn_restart = QPushButton("Redémarrer Nova OS maintenant")
        self.btn_restart.setVisible(False)
        self.btn_restart.clicked.connect(restart_novaos_application)

        bottom_row.addWidget(self.btn_restore)
        bottom_row.addStretch()
        bottom_row.addWidget(self.btn_restart)
        layout.addLayout(bottom_row)

    def _on_url_edited(self, text: str) -> None:
        self.config["update_url"] = text.strip()
        self.update_url_changed.emit(text.strip())

    def check_for_updates(self, silent: bool = False) -> None:
        url = self.url_input.text().strip()
        if not url:
            if not silent:
                self.status_lbl.setText(
                    "Aucune URL renseignée. Vous pouvez installer un fichier local (.py / .zip) ci-dessous."
                )
            return

        stop_thread_safely(self.check_worker, 300)
        self.btn_check.setEnabled(False)
        self.btn_install_remote.setEnabled(False)
        if not silent:
            self.status_lbl.setText("Vérification des mises à jour en cours...")

        self.check_worker = UpdateCheckWorker(url)
        self.check_worker.check_finished.connect(
            lambda has_upd, ver, notes, dl: self._on_check_finished(has_upd, ver, notes, dl, silent)
        )
        self.check_worker.check_failed.connect(
            lambda err: self._on_check_failed(err, silent)
        )
        self.check_worker.start()

    def _on_check_finished(
        self, has_update: bool, latest_ver: str, notes: str, download_url: str, silent: bool
    ) -> None:
        self.btn_check.setEnabled(True)
        if has_update:
            self.pending_download_url = download_url
            self.status_lbl.setText(f"Nouvelle version disponible : Nova OS v{latest_ver} !")
            self.notes_view.setPlainText(f"Nova OS v{latest_ver}\n\n{notes}")
            self.btn_install_remote.setEnabled(bool(download_url))
            self.toast_requested.emit(
                "Mise à jour disponible", f"Nova OS v{latest_ver} est prêt à être installé."
            )
        else:
            self.pending_download_url = ""
            if not silent:
                self.status_lbl.setText(f"Nova OS est à jour (v{NOVA_OS_VERSION}).")

    def _on_check_failed(self, err: str, silent: bool) -> None:
        self.btn_check.setEnabled(True)
        if not silent:
            self.status_lbl.setText(err)

    def _download_and_install(self) -> None:
        if not self.pending_download_url:
            return
        stop_thread_safely(self.download_worker, 300)
        self.btn_install_remote.setEnabled(False)
        self.status_lbl.setText("Téléchargement de la mise à jour...")

        self.download_worker = UpdateDownloadWorker(self.pending_download_url)
        self.download_worker.download_finished.connect(self._on_download_ready)
        self.download_worker.download_failed.connect(self._on_download_failed)
        self.download_worker.start()

    def _on_download_ready(self, temp_path: str) -> None:
        ok, msg = apply_novaos_update_from_file(temp_path)
        Path(temp_path).unlink(missing_ok=True)
        self.status_lbl.setText(msg)
        if ok:
            self.btn_restart.setVisible(True)
            self.toast_requested.emit("Mise à jour installée", "Redémarrez Nova OS pour l'appliquer.")
        else:
            self.btn_install_remote.setEnabled(True)

    def _on_download_failed(self, err: str) -> None:
        self.btn_install_remote.setEnabled(True)
        self.status_lbl.setText(err)

    def _install_from_local_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Sélectionner une mise à jour Nova OS",
            str(Path.home() / "Downloads"),
            "Paquet Nova OS (*.py *.zip)",
        )
        if not file_path:
            return
        ok, msg = apply_novaos_update_from_file(file_path)
        self.status_lbl.setText(msg)
        if ok:
            self.btn_restart.setVisible(True)
            self.toast_requested.emit("Mise à jour installée", "Redémarrez Nova OS pour l'appliquer.")

    def _restore_backup(self) -> None:
        ok, msg = restore_latest_novaos_backup()
        self.status_lbl.setText(msg)
        if ok:
            self.btn_restart.setVisible(True)
            self.toast_requested.emit("Restauration effectuée", "Redémarrez Nova OS pour appliquer.")

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #UpdateManagerWindow {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 16px;
            }}
            #UpdateStatusCard {{
                background-color: {theme['card_bg']};
                border: 1px solid {theme['border']};
                border-radius: 10px;
            }}
            QLabel {{ color: {theme['text']}; background: transparent; }}
            QLineEdit, QTextEdit {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 6px 10px;
                font-size: 12px;
            }}
            QPushButton {{
                background-color: {theme['card_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 7px 14px;
                font-size: 12px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: {theme['accent_soft']};
                border-color: {theme['accent']};
            }}
            QPushButton:disabled {{
                opacity: 0.45;
            }}
        """)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() < 45:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event) -> None:
        if self.drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

    def mouseReleaseEvent(self, event) -> None:
        self.drag_pos = None


# =====================================================================
# MENU ALT+TAB CENTRÉ AU MILIEU DE L'ÉCRAN
# =====================================================================
class CenterAltTabOverlay(QWidget):
    """Sélecteur de fenêtres Alt+Tab centré au milieu de l'écran."""

    window_chosen = pyqtSignal(int)
    window_closed = pyqtSignal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("CenterAltTabOverlay")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.windows: list[dict] = []
        self.selected_idx = 0
        self.cards: list[QFrame] = []
        self.accent_color = "#1a9fff"
        self.accent_soft_color = "rgba(26, 159, 255, 0.25)"
        self.focus_border_color = "#ffffff"
        self.panel_bg_color = "rgba(22, 26, 33, 0.94)"
        self.card_bg_color = "rgba(38, 44, 54, 0.85)"
        self.text_color = "#f8fafc"
        self.muted_color = "#94a3b8"

        self.alt_watchdog_timer = QTimer(self)
        self.alt_watchdog_timer.timeout.connect(self._check_alt_still_held)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        self.panel = QFrame()
        self.panel.setObjectName("AltTabCenterPanel")
        outer.addWidget(self.panel)

        panel_layout = QVBoxLayout(self.panel)
        panel_layout.setContentsMargins(24, 18, 24, 18)
        panel_layout.setSpacing(14)

        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        self.badge_lbl = QLabel("ALT + TAB")
        self.badge_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.badge_lbl.setStyleSheet(
            "background-color: rgba(255,255,255,0.12); padding: 3px 8px; "
            "border-radius: 6px; letter-spacing: 0.8px;"
        )

        self.active_title_lbl = QLabel("Sélecteur de fenêtres")
        self.active_title_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))

        self.counter_lbl = QLabel("")
        self.counter_lbl.setStyleSheet("font-size: 11px; opacity: 0.78;")

        header_row.addWidget(self.badge_lbl)
        header_row.addWidget(self.active_title_lbl, 1)
        header_row.addWidget(self.counter_lbl)
        panel_layout.addLayout(header_row)

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(14)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addLayout(self.grid_layout)

        self.footer_lbl = QLabel(
            "Alt + Tab : Suivant   •   Maj + Alt + Tab : Précédent   •   Relâcher Alt : Activer   •   Suppr : Fermer"
        )
        self.footer_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer_lbl.setStyleSheet("font-size: 11px; opacity: 0.72;")
        panel_layout.addWidget(self.footer_lbl)

    def _raise_topmost_noactivate(self) -> None:
        if sys.platform != "win32" or _user32 is None:
            return
        try:
            hwnd = int(self.winId())
            GWL_EXSTYLE = -20
            WS_EX_TOOLWINDOW = 0x00000080
            WS_EX_NOACTIVATE = 0x08000000
            WS_EX_TOPMOST = 0x00000008
            ex_style = _user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            _user32.SetWindowLongW(
                hwnd,
                GWL_EXSTYLE,
                ex_style | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE | WS_EX_TOPMOST,
            )
            HWND_TOPMOST = ctypes.wintypes.HWND(-1)
            SWP_NOACTIVATE = 0x0010
            SWP_SHOWWINDOW = 0x0040
            _user32.SetWindowPos(
                hwnd,
                HWND_TOPMOST,
                self.x(),
                self.y(),
                self.width(),
                self.height(),
                SWP_NOACTIVATE | SWP_SHOWWINDOW,
            )
        except Exception:
            pass

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._raise_topmost_noactivate()

    def hideEvent(self, event) -> None:
        self.alt_watchdog_timer.stop()
        super().hideEvent(event)

    def _check_alt_still_held(self) -> None:
        if not self.isVisible():
            self.alt_watchdog_timer.stop()
            return
        if sys.platform == "win32" and _user32 is not None:
            alt_down = bool(
                (_user32.GetAsyncKeyState(0x12) & 0x8000)
                or (_user32.GetAsyncKeyState(0xA4) & 0x8000)
                or (_user32.GetAsyncKeyState(0xA5) & 0x8000)
            )
            if not alt_down:
                self.alt_watchdog_timer.stop()
                self.confirm_selection()

    def apply_theme(self, theme: dict) -> None:
        self.accent_color = theme["accent"]
        self.accent_soft_color = theme.get("accent_soft", "rgba(26, 159, 255, 0.25)")
        self.focus_border_color = theme.get("focus_border", "#ffffff")
        self.panel_bg_color = theme["panel_bg"]
        self.card_bg_color = theme["card_bg"]
        self.text_color = theme["text"]
        self.muted_color = theme["text_muted"]
        self.panel.setStyleSheet(f"""
            #AltTabCenterPanel {{
                background-color: {self.panel_bg_color};
                border: 1px solid rgba(255, 255, 255, 0.22);
                border-radius: 18px;
            }}
            QLabel {{
                color: {self.text_color};
                background: transparent;
                border: none;
            }}
        """)
        self._update_card_styles()

    def close_selected_window(self) -> None:
        if self.cards and 0 <= self.selected_idx < len(self.windows):
            hwnd = self.windows[self.selected_idx]["hwnd"]
            self.window_closed.emit(hwnd)

    def show_switcher(
        self,
        windows: list[dict],
        step: int = 1,
        shell_snapshot: QPixmap | None = None,
        shell_hwnd: int = 0,
    ) -> None:
        self.windows = windows[:15]

        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()
        self.cards.clear()

        card_w = 216
        card_h = 158
        cols = min(5, max(1, len(self.windows)))

        if not self.windows:
            empty_lbl = QLabel("Aucune fenêtre ouverte")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_lbl.setFixedSize(320, 90)
            empty_lbl.setStyleSheet("font-size: 14px; font-weight: 600;")
            self.grid_layout.addWidget(empty_lbl, 0, 0)
            self.active_title_lbl.setText("Aucune fenêtre ouverte")
            self.counter_lbl.setText("")
            rows = 1
        else:
            for idx, win in enumerate(self.windows):
                hwnd = win["hwnd"]
                title = win["title"]

                card = QFrame()
                card.setFixedSize(card_w, card_h)
                card.setCursor(Qt.CursorShape.PointingHandCursor)

                c_layout = QVBoxLayout(card)
                c_layout.setContentsMargins(10, 8, 10, 10)
                c_layout.setSpacing(6)

                top_row = QHBoxLayout()
                top_row.setSpacing(6)

                ico_lbl = QLabel()
                ico_lbl.setFixedSize(18, 18)
                ico_lbl.setPixmap(win["icon"].pixmap(QSize(18, 18)))

                short_t = title if len(title) <= 21 else title[:18] + "…"
                t_lbl = QLabel(short_t)
                t_lbl.setStyleSheet("font-size: 11px; font-weight: 700;")

                btn_x = QPushButton("×")
                btn_x.setFixedSize(20, 20)
                btn_x.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_x.setStyleSheet("""
                    QPushButton {
                        background: transparent;
                        color: rgba(255,255,255,0.65);
                        border: none;
                        border-radius: 4px;
                        font-size: 13px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #dc2626;
                        color: #ffffff;
                    }
                """)
                btn_x.clicked.connect(lambda _c, h=hwnd: self.window_closed.emit(h))

                top_row.addWidget(ico_lbl)
                top_row.addWidget(t_lbl, 1)
                if hwnd != shell_hwnd:
                    top_row.addWidget(btn_x)
                c_layout.addLayout(top_row)

                thumb_box = QFrame()
                thumb_box.setStyleSheet(
                    "background-color: rgba(8, 11, 16, 0.72); "
                    "border: 1px solid rgba(255, 255, 255, 0.08); "
                    "border-radius: 8px;"
                )
                thumb_layout = QVBoxLayout(thumb_box)
                thumb_layout.setContentsMargins(4, 4, 4, 4)
                thumb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

                thumb_lbl = QLabel()
                thumb_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                thumb_lbl.setStyleSheet("background: transparent; border: none;")

                if hwnd == shell_hwnd and shell_snapshot is not None and not shell_snapshot.isNull():
                    thumb_lbl.setPixmap(shell_snapshot)
                    thumb_layout.addWidget(thumb_lbl)
                else:
                    snap = capture_window_thumbnail(hwnd, 192, 104)
                    if snap is not None and not snap.isNull():
                        thumb_lbl.setPixmap(snap)
                        thumb_layout.addWidget(thumb_lbl)
                    else:
                        thumb_lbl.setPixmap(win["icon"].pixmap(QSize(48, 48)))
                        thumb_layout.addWidget(thumb_lbl)
                        if win.get("is_pygame"):
                            sub_tag = QLabel("PYGAME / JEU")
                            sub_tag.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            sub_tag.setStyleSheet(
                                "font-size: 9px; font-weight: 800; color: #4ade80; "
                                "background: transparent; border: none;"
                            )
                            thumb_layout.addWidget(sub_tag)

                c_layout.addWidget(thumb_box, 1)

                card.mousePressEvent = lambda e, i=idx, h=hwnd: self._on_card_clicked(e, i, h)
                self.grid_layout.addWidget(card, idx // cols, idx % cols)
                self.cards.append(card)

            rows = math.ceil(len(self.windows) / cols)
            self.selected_idx = step % len(self.cards)
            self._update_card_styles()

        self._position_screen_center(cols, rows, card_w, card_h)
        self.show()
        self.raise_()
        self._raise_topmost_noactivate()
        self.alt_watchdog_timer.start(50)

    def _on_card_clicked(self, event, idx: int, hwnd: int) -> None:
        if event.button() == Qt.MouseButton.MiddleButton:
            self.window_closed.emit(hwnd)
            return
        self.selected_idx = idx
        self.confirm_selection()

    def _position_screen_center(self, cols: int, rows: int, card_w: int, card_h: int) -> None:
        screen = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
        if not screen:
            return
        geo = screen.geometry()
        total_w = min(geo.width() - 48, max(540, cols * (card_w + 14) + 48))
        total_h = min(geo.height() - 48, rows * (card_h + 14) + 104)
        x = geo.x() + (geo.width() - total_w) // 2
        y = geo.y() + (geo.height() - total_h) // 2
        self.setGeometry(x, y, total_w, total_h)

    def cycle(self, step: int = 1) -> None:
        if not self.cards:
            return
        self.selected_idx = (self.selected_idx + step) % len(self.cards)
        self._update_card_styles()

    def confirm_selection(self) -> None:
        self.alt_watchdog_timer.stop()
        chosen_hwnd = 0
        if self.cards and 0 <= self.selected_idx < len(self.windows):
            chosen_hwnd = self.windows[self.selected_idx]["hwnd"]
        self.hide()
        if chosen_hwnd:
            self.window_chosen.emit(chosen_hwnd)

    def _update_card_styles(self) -> None:
        if self.windows and 0 <= self.selected_idx < len(self.windows):
            cur = self.windows[self.selected_idx]
            full_t = cur["title"]
            if len(full_t) > 54:
                full_t = full_t[:51] + "…"
            self.active_title_lbl.setText(full_t)
            self.counter_lbl.setText(f"{self.selected_idx + 1} / {len(self.windows)}")

        for idx, card in enumerate(self.cards):
            if idx == self.selected_idx:
                card.setStyleSheet(f"""
                    QFrame {{
                        background-color: rgba(255, 255, 255, 0.16);
                        border: 2px solid {self.focus_border_color};
                        border-radius: 12px;
                    }}
                """)
            else:
                card.setStyleSheet(f"""
                    QFrame {{
                        background-color: {self.card_bg_color};
                        border: 1px solid rgba(255, 255, 255, 0.10);
                        border-radius: 12px;
                    }}
                    QFrame:hover {{
                        background-color: rgba(255, 255, 255, 0.10);
                        border: 1px solid {self.accent_color};
                    }}
                """)


# =====================================================================
# BARRE DES TÂCHES NOVA + LANGUETTE DE RAPPEL QUAND CACHÉE
# =====================================================================
TASKBAR_HEIGHT = 54


class _APPBARDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", ctypes.wintypes.DWORD),
        ("hWnd", ctypes.wintypes.HWND),
        ("uCallbackMessage", ctypes.wintypes.UINT),
        ("uEdge", ctypes.wintypes.UINT),
        ("rc", ctypes.wintypes.RECT),
        ("lParam", ctypes.wintypes.LPARAM),
    ]


def _appbar_message(msg: int, hwnd: int, rect: tuple[int, int, int, int] | None = None):
    if sys.platform != "win32" or _shell32 is None:
        return None
    try:
        fn = _shell32.SHAppBarMessage
        fn.argtypes = [ctypes.wintypes.DWORD, ctypes.POINTER(_APPBARDATA)]
        fn.restype = ctypes.c_size_t
        abd = _APPBARDATA()
        abd.cbSize = ctypes.sizeof(_APPBARDATA)
        abd.hWnd = hwnd
        abd.uCallbackMessage = 0x0401
        abd.uEdge = 3
        if rect:
            abd.rc.left, abd.rc.top, abd.rc.right, abd.rc.bottom = rect
        fn(msg, ctypes.byref(abd))
        return (abd.rc.left, abd.rc.top, abd.rc.right, abd.rc.bottom)
    except Exception:
        return None


def minimize_native_window(hwnd: int) -> None:
    if sys.platform != "win32" or _user32 is None or not hwnd:
        return
    try:
        _user32.ShowWindow(hwnd, 6)
    except Exception:
        pass


class TaskbarPeekHandle(QFrame):
    """Petite pilule flottante en bas de l'écran pour réafficher la barre des tâches cachée."""

    reveal_clicked = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("TaskbarPeekHandle")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(168, 22)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.btn = QPushButton("▲  Barre des tâches")
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn.setFixedSize(168, 22)
        self.btn.clicked.connect(self.reveal_clicked.emit)
        layout.addWidget(self.btn)

    def position_bottom_center(self) -> None:
        scr = QApplication.primaryScreen()
        g = scr.geometry() if scr else QRect(0, 0, 1920, 1080)
        self.move(g.x() + (g.width() - self.width()) // 2, g.y() + g.height() - self.height())

    def raise_topmost(self) -> None:
        if sys.platform != "win32" or _user32 is None:
            return
        try:
            _user32.SetWindowPos(
                int(self.winId()), ctypes.wintypes.HWND(-1), 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010
            )
        except Exception:
            pass

    def apply_theme(self, theme: dict) -> None:
        self.btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {theme['panel_bg']};
                color: {theme['text']};
                border: 1px solid {theme['accent']};
                border-bottom: none;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                font-size: 10px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: {theme['accent']};
                color: #0b1118;
            }}
        """)


class TaskButton(QPushButton):
    """Bouton de fenêtre dans la barre des tâches."""

    middle_clicked = pyqtSignal()
    context_requested = pyqtSignal(QPoint)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("TaskBtn")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(38)
        self.setIconSize(QSize(18, 18))
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._title = ""
        self._icon_key: int | None = None

    def sizeHint(self) -> QSize:
        return QSize(176, 38)

    def minimumSizeHint(self) -> QSize:
        return QSize(46, 38)

    def set_info(self, title: str, icon: QIcon) -> None:
        if title != self._title:
            self._title = title
            self.setToolTip(title)
            self._elide()
        key = icon.cacheKey()
        if key != self._icon_key:
            self._icon_key = key
            self.setIcon(icon)

    def _elide(self) -> None:
        avail = max(0, self.width() - 18 - 34)
        text = self.fontMetrics().elidedText(self._title, Qt.TextElideMode.ElideRight, avail)
        if text != self.text():
            self.setText(text)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._elide()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.MiddleButton:
            if self.rect().contains(event.position().toPoint()):
                self.middle_clicked.emit()
            return
        super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event) -> None:
        self.context_requested.emit(event.globalPos())
        event.accept()


class NovaTaskbar(QFrame):
    """Barre des tâches unique avec bouton Cacher intégré et glissement fluide."""

    window_chosen = pyqtSignal(int)
    window_closed = pyqtSignal(int)
    nova_home_requested = pyqtSignal()
    alt_tab_requested = pyqtSignal()
    tool_triggered = pyqtSignal(str)
    pin_toggled = pyqtSignal(bool)
    hide_bar_toggled = pyqtSignal(bool)
    refresh_requested = pyqtSignal()
    _win_event = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("NovaTaskbar")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setFixedHeight(TASKBAR_HEIGHT)

        self.enabled = False
        self.autohide = False
        self.manual_hidden = False
        self._fullscreen_fg = False
        self._on_desktop = False
        self._hiding = False
        self._reveal_until = 0.0
        self._menu_open = False
        self._fg_hwnd = 0
        self._nova_active = False
        self._theme: dict = {}
        self._buttons: dict[int, TaskButton] = {}
        self._order: list[int] = []
        self._hooks: list = []
        self._event_proc = None
        self._appbar_registered = False
        self._appbar_key: tuple | None = None
        self.tool_buttons: dict[str, QPushButton] = {}

        # Languette de rappel affichée lorsque la barre est cachée manuellement
        self.peek_handle = TaskbarPeekHandle()
        self.peek_handle.reveal_clicked.connect(lambda: self.set_manual_hidden(False, emit=True))
        self.peek_handle.hide()

        root = QHBoxLayout(self)
        root.setContentsMargins(10, 6, 10, 6)
        root.setSpacing(8)

        self.btn_nova = QPushButton("❖  NOVA")
        self.btn_nova.setObjectName("TaskbarStartBtn")
        self.btn_nova.setCheckable(True)
        self.btn_nova.setFixedHeight(38)
        self.btn_nova.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_nova.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_nova.setToolTip("Retourner sur NovaOS Big Picture")
        self.btn_nova.clicked.connect(self._on_nova_clicked)
        root.addWidget(self.btn_nova)

        for key, label, tip in (
            ("explorer", "📁", "Explorateur de fichiers"),
            ("konsole", ">_", "Nova Konsole"),
            ("notes", "📝", "Bloc-notes rapide"),
            ("gemini", "✦", "Assistant Gemini"),
        ):
            btn = QPushButton(label)
            btn.setObjectName("TaskToolBtn")
            btn.setCheckable(True)
            btn.setFixedSize(40, 38)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(tip)
            btn.clicked.connect(lambda _c=False, k=key: self.tool_triggered.emit(k))
            root.addWidget(btn)
            self.tool_buttons[key] = btn

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: rgba(255,255,255,0.16);")
        root.addWidget(sep)

        self.win_host = QWidget()
        self.win_host.setStyleSheet("background: transparent;")
        self.win_row = QHBoxLayout(self.win_host)
        self.win_row.setContentsMargins(0, 0, 0, 0)
        self.win_row.setSpacing(4)
        self.win_row.addStretch(1)
        root.addWidget(self.win_host, 1)

        self.btn_switcher = QPushButton("⧉")
        self.btn_switcher.setObjectName("TaskToolBtn")
        self.btn_switcher.setFixedSize(40, 38)
        self.btn_switcher.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_switcher.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_switcher.setToolTip("Sélecteur de fenêtres (Alt+Tab)")
        self.btn_switcher.clicked.connect(self.alt_tab_requested.emit)
        root.addWidget(self.btn_switcher)

        self.btn_pin = QPushButton("📌")
        self.btn_pin.setObjectName("TaskToolBtn")
        self.btn_pin.setCheckable(True)
        self.btn_pin.setChecked(True)
        self.btn_pin.setFixedSize(40, 38)
        self.btn_pin.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_pin.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pin.setToolTip("Épinglée (réserve sa place) / masquage automatique")
        self.btn_pin.toggled.connect(self.pin_toggled.emit)
        root.addWidget(self.btn_pin)

        # Bouton Cacher la barre des tâches
        self.btn_hide_bar = QPushButton("▼ Cacher")
        self.btn_hide_bar.setObjectName("TaskHideBtn")
        self.btn_hide_bar.setFixedHeight(38)
        self.btn_hide_bar.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_hide_bar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_hide_bar.setToolTip("Cacher la barre des tâches (Ctrl+B)")
        self.btn_hide_bar.clicked.connect(lambda: self.set_manual_hidden(True, emit=True))
        root.addWidget(self.btn_hide_bar)

        self.clock_lbl = QLabel("")
        self.clock_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.clock_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.clock_lbl.setMinimumWidth(78)
        root.addWidget(self.clock_lbl)

        self._slide_anim = QPropertyAnimation(self, b"geometry", self)
        self._slide_anim.finished.connect(self._on_slide_finished)

        self._refresh_timer = QTimer(self)
        self._refresh_timer.setSingleShot(True)
        self._refresh_timer.timeout.connect(self.refresh_requested.emit)
        self._win_event.connect(self.request_refresh)

        self._edge_timer = QTimer(self)
        self._edge_timer.timeout.connect(self._update_visibility)

        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(15000)
        self._update_clock()

        atexit.register(self._remove_appbar)

    def set_manual_hidden(self, hidden: bool, emit: bool = False) -> None:
        """Cache ou réaffiche manuellement la barre des tâches Nova avec animation fluide."""
        self.manual_hidden = bool(hidden)
        if not self.manual_hidden:
            self.peek_handle.hide()
            self._reveal_until = time.monotonic() + 2.5
        self._update_visibility()
        self._sync_appbar()
        if emit:
            self.hide_bar_toggled.emit(self.manual_hidden)

    def apply_state(self, enabled: bool, autohide: bool, manual_hidden: bool | None = None) -> None:
        self.enabled = enabled
        self.autohide = autohide
        if manual_hidden is not None:
            self.manual_hidden = bool(manual_hidden)
        self.btn_pin.blockSignals(True)
        self.btn_pin.setChecked(not autohide)
        self.btn_pin.blockSignals(False)
        if enabled:
            self.start_tracking()
            if not self.manual_hidden:
                self._reveal_until = time.monotonic() + 1.5
            self._edge_timer.start(110)
            self.request_refresh()
        else:
            self._edge_timer.stop()
            self.peek_handle.hide()
        self._update_visibility()
        self._sync_appbar()

    def shutdown(self) -> None:
        self._slide_anim.stop()
        self.enabled = False
        self._edge_timer.stop()
        self._refresh_timer.stop()
        self._clock_timer.stop()
        self.stop_tracking()
        self._remove_appbar()
        self.peek_handle.hide()
        self.hide()

    def request_refresh(self) -> None:
        if self.enabled and not self._refresh_timer.isActive():
            self._refresh_timer.start(110)

    def _update_clock(self) -> None:
        now = QDateTime.currentDateTime()
        self.clock_lbl.setText(now.toString("HH:mm") + "\n" + now.toString("ddd d MMM"))

    def _on_nova_clicked(self) -> None:
        self.btn_nova.setChecked(self._nova_active)
        self.nova_home_requested.emit()

    def set_tool_state(self, active_tools: dict[str, bool]) -> None:
        for key, active in active_tools.items():
            btn = self.tool_buttons.get(key)
            if btn is not None and btn.isChecked() != active:
                btn.blockSignals(True)
                btn.setChecked(active)
                btn.blockSignals(False)

    def set_windows(self, windows: list[dict], fg_hwnd: int, nova_active: bool) -> None:
        self._fg_hwnd = fg_hwnd
        self._nova_active = nova_active
        self.btn_nova.setChecked(nova_active)

        incoming = {w["hwnd"]: w for w in windows}
        for h in [h for h in self._order if h not in incoming]:
            btn = self._buttons.pop(h)
            self._order.remove(h)
            self.win_row.removeWidget(btn)
            btn.hide()
            btn.deleteLater()

        for w in windows:
            h = w["hwnd"]
            btn = self._buttons.get(h)
            if btn is None:
                btn = TaskButton()
                btn.clicked.connect(lambda _c=False, hh=h: self._on_task_clicked(hh))
                btn.middle_clicked.connect(lambda hh=h: self.window_closed.emit(hh))
                btn.context_requested.connect(lambda pos, hh=h: self._show_task_menu(hh, pos))
                self._buttons[h] = btn
                self._order.append(h)
                self.win_row.insertWidget(self.win_row.count() - 1, btn)
            btn.set_info(w["title"], w["icon"])
        self._apply_checks()
        if self.isVisible():
            self._raise_topmost()

    def _apply_checks(self) -> None:
        for h, btn in self._buttons.items():
            want = h == self._fg_hwnd
            if btn.isChecked() != want:
                btn.setChecked(want)

    def _on_task_clicked(self, hwnd: int) -> None:
        if hwnd == self._fg_hwnd:
            minimize_native_window(hwnd)
        else:
            self.window_chosen.emit(hwnd)
        self._apply_checks()
        QTimer.singleShot(160, self.request_refresh)

    def _show_task_menu(self, hwnd: int, pos: QPoint) -> None:
        menu = QMenu(self)
        t = self._theme or {}
        menu.setStyleSheet(
            f"QMenu {{ background-color: {t.get('panel_bg', '#121a24')}; color: {t.get('text', '#fff')};"
            f" border: 1px solid {t.get('accent', '#1a9fff')}; border-radius: 8px; padding: 6px; }}"
            f"QMenu::item {{ padding: 7px 18px; border-radius: 5px; }}"
            f"QMenu::item:selected {{ background-color: {t.get('accent', '#1a9fff')}; color: #0b1118; }}"
        )
        act_show = menu.addAction("Mettre au premier plan")
        act_min = menu.addAction("Réduire")
        menu.addSeparator()
        act_close = menu.addAction("Fermer la fenêtre")
        self._menu_open = True
        try:
            chosen = menu.exec(pos)
        finally:
            self._menu_open = False
        if chosen == act_show:
            self.window_chosen.emit(hwnd)
        elif chosen == act_min:
            minimize_native_window(hwnd)
        elif chosen == act_close:
            self.window_closed.emit(hwnd)
        QTimer.singleShot(200, self.request_refresh)

    def set_fullscreen_context(
        self, fullscreen: bool, reveal: bool, on_desktop: bool = False
    ) -> None:
        self._fullscreen_fg = fullscreen
        self._on_desktop = on_desktop
        if on_desktop:
            self._reveal_until = 0.0
        elif reveal and (fullscreen or self.autohide) and not self.manual_hidden:
            self._reveal_until = time.monotonic() + 3.5
        self._update_visibility()

    @staticmethod
    def _window_class(hwnd: int) -> str:
        if sys.platform != "win32" or _user32 is None or not hwnd:
            return ""
        buf = ctypes.create_unicode_buffer(128)
        return buf.value if _user32.GetClassNameW(hwnd, buf, 128) > 0 else ""

    def is_desktop_window(self, hwnd: int) -> bool:
        try:
            return self._window_class(hwnd) in ("Progman", "WorkerW")
        except Exception:
            return False

    def is_fullscreen_window(self, hwnd: int) -> bool:
        if sys.platform != "win32" or _user32 is None or not hwnd:
            return False
        try:
            if self._window_class(hwnd) in (
                "Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd",
            ):
                return False
            rect = ctypes.wintypes.RECT()
            if not _user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                return False
            cx = (rect.left + rect.right) // 2
            cy = (rect.top + rect.bottom) // 2
            for scr in QApplication.screens():
                g = scr.geometry()
                d = scr.devicePixelRatio()
                px, py = int(g.x() * d), int(g.y() * d)
                pw, ph = int(g.width() * d), int(g.height() * d)
                if px <= cx < px + pw and py <= cy < py + ph:
                    return (
                        rect.left <= px + 1
                        and rect.top <= py + 1
                        and rect.right >= px + pw - 2
                        and rect.bottom >= py + ph - 2
                    )
        except Exception:
            pass
        return False

    def _screen_geo(self) -> QRect:
        scr = QApplication.primaryScreen()
        return scr.geometry() if scr else QRect(0, 0, 1920, 1080)

    def _target_rect(self) -> QRect:
        g = self._screen_geo()
        return QRect(g.x(), g.y() + g.height() - TASKBAR_HEIGHT, g.width(), TASKBAR_HEIGHT)

    def _cursor_near(self) -> bool:
        pos = QCursor.pos()
        g = self._screen_geo()
        if self.isVisible() and self.geometry().adjusted(0, -6, 0, 0).contains(pos):
            return True
        return g.x() <= pos.x() < g.x() + g.width() and pos.y() >= g.y() + g.height() - 2

    def _update_visibility(self) -> None:
        if not self.enabled:
            self._slide_anim.stop()
            self._hiding = False
            self.peek_handle.hide()
            if self.isVisible():
                self.hide()
            return

        if self.manual_hidden:
            if self.isVisible() and not self._hiding:
                self._slide(False)
            elif not self.isVisible() and not self.peek_handle.isVisible():
                self.peek_handle.position_bottom_center()
                self.peek_handle.show()
                self.peek_handle.raise_topmost()
            return
        else:
            if self.peek_handle.isVisible():
                self.peek_handle.hide()

        want = True
        if self.autohide or self._fullscreen_fg or self._on_desktop:
            now = time.monotonic()
            if self._menu_open or self._cursor_near():
                self._reveal_until = max(self._reveal_until, now + 0.7)
            want = now < self._reveal_until
        running = self._slide_anim.state() == QAbstractAnimation.State.Running
        if want:
            if not self.isVisible() or self._hiding:
                self._slide(True)
            elif not running:
                target = self._target_rect()
                if self.geometry() != target:
                    self.setGeometry(target)
        elif self.isVisible() and not self._hiding:
            self._slide(False)

    def _slide(self, show: bool) -> None:
        target = self._target_rect()
        below = QRect(target.x(), target.y() + target.height(), target.width(), target.height())
        self._slide_anim.stop()
        if show:
            self._hiding = False
            if not self.isVisible():
                self.setGeometry(below)
                self.show()
                self._raise_topmost()
            self._slide_anim.setDuration(260)
            self._slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._slide_anim.setStartValue(self.geometry())
            self._slide_anim.setEndValue(target)
        else:
            self._hiding = True
            self._slide_anim.setDuration(210)
            self._slide_anim.setEasingCurve(QEasingCurve.Type.InCubic)
            self._slide_anim.setStartValue(self.geometry())
            self._slide_anim.setEndValue(below)
        self._slide_anim.start()

    def _on_slide_finished(self) -> None:
        if self._hiding:
            self._hiding = False
            self.hide()
            if self.enabled and self.manual_hidden:
                self.peek_handle.position_bottom_center()
                self.peek_handle.show()
                self.peek_handle.raise_topmost()

    def _raise_topmost(self) -> None:
        if sys.platform != "win32" or _user32 is None:
            return
        try:
            _user32.SetWindowPos(
                int(self.winId()), ctypes.wintypes.HWND(-1), 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010
            )
        except Exception:
            pass

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._update_clock()

    def _sync_appbar(self) -> None:
        should = self.enabled and not self.autohide and not self.manual_hidden and sys.platform == "win32"
        if not should:
            self._remove_appbar()
            return
        try:
            hwnd = int(self.winId())
            scr = QApplication.primaryScreen()
            if scr is None:
                return
            g, d = scr.geometry(), scr.devicePixelRatio()
            rc = (
                int(g.x() * d),
                int((g.y() + g.height()) * d) - int(TASKBAR_HEIGHT * d),
                int((g.x() + g.width()) * d),
                int((g.y() + g.height()) * d),
            )
            key = (hwnd, rc)
            if self._appbar_registered and key == self._appbar_key:
                return
            if not self._appbar_registered:
                _appbar_message(0, hwnd)
                self._appbar_registered = True
            h = rc[3] - rc[1]
            queried = _appbar_message(2, hwnd, rc) or rc
            final = (queried[0], queried[3] - h, queried[2], queried[3])
            _appbar_message(3, hwnd, final)
            self._appbar_key = key
        except Exception:
            pass

    def _remove_appbar(self) -> None:
        if not self._appbar_registered:
            return
        try:
            _appbar_message(1, int(self.winId()))
        except Exception:
            pass
        self._appbar_registered = False
        self._appbar_key = None

    def start_tracking(self) -> None:
        if sys.platform != "win32" or _user32 is None or self._hooks:
            return
        try:
            wt = ctypes.wintypes
            proc_type = ctypes.WINFUNCTYPE(
                None, wt.HANDLE, wt.DWORD, wt.HWND, wt.LONG, wt.LONG, wt.DWORD, wt.DWORD
            )

            def _proc(_hook, _event, hwnd, id_object, _id_child, _thread, _time) -> None:
                try:
                    if id_object == 0 and hwnd:
                        self._win_event.emit()
                except Exception:
                    pass

            self._event_proc = proc_type(_proc)
            fn = _user32.SetWinEventHook
            fn.argtypes = [wt.DWORD, wt.DWORD, wt.HMODULE, proc_type, wt.DWORD, wt.DWORD, wt.DWORD]
            fn.restype = wt.HANDLE
            for lo, hi in ((0x0003, 0x0003), (0x0016, 0x0017), (0x8001, 0x8003)):
                h = fn(lo, hi, None, self._event_proc, 0, 0, 0)
                if h:
                    self._hooks.append(h)
        except Exception:
            self._hooks.clear()

    def stop_tracking(self) -> None:
        if sys.platform != "win32" or _user32 is None:
            return
        for h in self._hooks:
            try:
                _user32.UnhookWinEvent.argtypes = [ctypes.wintypes.HANDLE]
                _user32.UnhookWinEvent(h)
            except Exception:
                pass
        self._hooks.clear()

    def apply_theme(self, theme: dict) -> None:
        self._theme = dict(theme)
        self.peek_handle.apply_theme(theme)
        self.setStyleSheet(f"""
            #NovaTaskbar {{
                background-color: rgba(10, 14, 20, 0.95);
                border-top: 1px solid {theme['border']};
            }}
            QLabel {{ color: {theme['text']}; background: transparent; border: none; }}
            QPushButton {{
                background-color: {theme['card_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 9px;
                padding: 2px 8px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                border-color: {theme['accent']};
                background-color: {theme['accent_soft']};
            }}
            QPushButton:checked {{
                background-color: {theme['accent_soft']};
                border: 1px solid {theme['accent']};
            }}
            #TaskbarStartBtn {{ font-weight: 800; padding: 2px 14px; }}
            #TaskHideBtn {{ padding: 2px 11px; font-weight: 700; }}
            #TaskBtn {{
                text-align: left;
                background-color: transparent;
                border: 1px solid transparent;
                padding: 2px 10px;
            }}
            #TaskBtn:hover {{ background-color: {theme['card_bg']}; border: 1px solid {theme['border']}; }}
            #TaskBtn:checked {{
                background-color: {theme['accent_soft']};
                border: 1px solid transparent;
                border-bottom: 3px solid {theme['accent']};
            }}
        """)


# =====================================================================
# GESTIONNAIRE DE MANETTE UNIVERSEL
# =====================================================================
class GamepadManager(QObject):
    navigate = pyqtSignal(int, int)
    page_scroll = pyqtSignal(int)
    confirm_pressed = pyqtSignal()
    back_pressed = pyqtSignal()
    explorer_pressed = pyqtSignal()
    gemini_pressed = pyqtSignal()
    menu_pressed = pyqtSignal()
    qam_pressed = pyqtSignal()
    search_pressed = pyqtSignal()
    screenshot_pressed = pyqtSignal()
    mouse_mode_toggled = pyqtSignal(bool)
    tab_switch = pyqtSignal(int)
    status_changed = pyqtSignal(bool, str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.joysticks: dict[int, Any] = {}
        self.active_joy_id: int | None = None
        self.prev_buttons: dict[int, dict[int, bool]] = {}
        self.prev_triggers: dict[str, bool] = {"lt": False, "rt": False}

        self.last_nav_time = 0.0
        self.nav_hold_start = 0.0
        self.last_dir = (0, 0)

        self.rumble_enabled = True
        self.mouse_mode = False
        self.mouse_speed = 18.0
        self.controller_profile = "Generic"

        if PYGAME_AVAILABLE:
            pygame.init()
            pygame.joystick.init()
            self._sync_controllers()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._poll)
        self.timer.start(16)

    def stop(self) -> None:
        self.timer.stop()
        if PYGAME_AVAILABLE:
            try:
                pygame.joystick.quit()
            except Exception:
                pass

    @property
    def joystick(self):
        if self.active_joy_id is not None:
            return self.joysticks.get(self.active_joy_id)
        return None

    @staticmethod
    def _detect_profile(name: str) -> str:
        low = name.lower()
        if any(k in low for k in ("xbox", "xinput", "360", "one", "series")):
            return "Xbox"
        if any(k in low for k in ("ps4", "ps5", "dualshock", "dualsense", "sony", "playstation", "wireless controller")):
            return "PlayStation"
        if any(k in low for k in ("switch", "nintendo", "pro controller", "joy-con")):
            return "Switch"
        if "steam" in low or "deck" in low:
            return "Steam Deck"
        if "8bitdo" in low:
            return "8BitDo"
        return "Manette"

    def rumble(self, low_freq: float = 0.25, high_freq: float = 0.45, duration_ms: int = 35) -> None:
        if not self.rumble_enabled or not PYGAME_AVAILABLE:
            return
        joy = self.joystick
        if joy is not None and hasattr(joy, "rumble"):
            try:
                joy.rumble(low_freq, high_freq, duration_ms)
            except Exception:
                pass

    def toggle_mouse_mode(self) -> None:
        self.mouse_mode = not self.mouse_mode
        self.rumble(0.35, 0.7, 60 if self.mouse_mode else 30)
        self.mouse_mode_toggled.emit(self.mouse_mode)

    def _sync_controllers(self) -> None:
        if not PYGAME_AVAILABLE:
            return
        count = pygame.joystick.get_count()
        current_ids = set(range(count))
        known_ids = set(self.joysticks.keys())

        if current_ids != known_ids:
            self.joysticks.clear()
            self.prev_buttons.clear()
            for idx in range(count):
                try:
                    j = pygame.joystick.Joystick(idx)
                    j.init()
                    self.joysticks[idx] = j
                    self.prev_buttons[idx] = {b: False for b in range(j.get_numbuttons())}
                except Exception:
                    continue

            if self.joysticks:
                if self.active_joy_id not in self.joysticks:
                    self.active_joy_id = next(iter(self.joysticks.keys()))
                active = self.joysticks[self.active_joy_id]
                self.controller_profile = self._detect_profile(active.get_name())
                self.rumble(0.2, 0.5, 55)
                self.status_changed.emit(True, f"{active.get_name()} ({self.controller_profile})")
            else:
                self.active_joy_id = None
                self.mouse_mode = False
                self.status_changed.emit(False, "Aucune manette")

    def _poll(self) -> None:
        if not PYGAME_AVAILABLE:
            return

        pygame.event.pump()
        if pygame.joystick.get_count() != len(self.joysticks):
            self._sync_controllers()

        if not self.joysticks:
            return

        for jid, joy in list(self.joysticks.items()):
            for b in range(joy.get_numbuttons()):
                if joy.get_button(b) and self.active_joy_id != jid:
                    self.active_joy_id = jid
                    self.controller_profile = self._detect_profile(joy.get_name())
                    self.status_changed.emit(True, f"{joy.get_name()} ({self.controller_profile})")
                    break

        joy = self.joystick
        if not joy:
            return

        now = time.monotonic()
        btn_state = self.prev_buttons.setdefault(self.active_joy_id or 0, {})
        dpad_btn_dx, dpad_btn_dy = 0, 0

        for idx in range(joy.get_numbuttons()):
            pressed = bool(joy.get_button(idx))
            was_pressed = btn_state.get(idx, False)
            if pressed and not was_pressed:
                self._handle_button(idx)
            btn_state[idx] = pressed

            if pressed and joy.get_numhats() == 0:
                if idx == 11:
                    dpad_btn_dy = -1
                elif idx == 12:
                    dpad_btn_dy = 1
                elif idx == 13:
                    dpad_btn_dx = -1
                elif idx == 14:
                    dpad_btn_dx = 1

        num_axes = joy.get_numaxes()
        lx = joy.get_axis(0) if num_axes >= 1 else 0.0
        ly = joy.get_axis(1) if num_axes >= 2 else 0.0
        rx = joy.get_axis(2) if num_axes >= 3 else 0.0
        ry = joy.get_axis(3) if num_axes >= 4 else 0.0

        lt_val, rt_val = 0.0, 0.0
        if num_axes >= 6:
            lt_val = (joy.get_axis(4) + 1.0) / 2.0
            rt_val = (joy.get_axis(5) + 1.0) / 2.0
        elif num_axes == 3:
            z = joy.get_axis(2)
            if z > 0.4:
                lt_val = z
            elif z < -0.4:
                rt_val = -z

        lt_pressed = lt_val > 0.65
        rt_pressed = rt_val > 0.65

        if self.mouse_mode and sys.platform == "win32" and _user32 is not None:
            mag = math.hypot(rx, ry)
            dead_r = 0.16
            if mag > dead_r:
                norm = min(1.0, (mag - dead_r) / (1.0 - dead_r))
                scale = (norm ** 2.1) * self.mouse_speed * 1.9
                pt = ctypes.wintypes.POINT()
                _user32.GetCursorPos(ctypes.byref(pt))
                move_x = int((rx / mag) * scale)
                move_y = int((ry / mag) * scale)
                _user32.SetCursorPos(pt.x + move_x, pt.y + move_y)

            if rt_pressed and not self.prev_triggers["rt"]:
                _user32.mouse_event(0x0002, 0, 0, 0, 0)
                _user32.mouse_event(0x0004, 0, 0, 0, 0)
                self.rumble(0.15, 0.35, 20)
            if lt_pressed and not self.prev_triggers["lt"]:
                _user32.mouse_event(0x0008, 0, 0, 0, 0)
                _user32.mouse_event(0x0010, 0, 0, 0, 0)
                self.rumble(0.15, 0.35, 20)
            if abs(ly) > 0.42:
                _user32.mouse_event(0x0800, 0, 0, int(-ly * 75), 0)

            self.prev_triggers["lt"] = lt_pressed
            self.prev_triggers["rt"] = rt_pressed
            return

        if rt_pressed and not self.prev_triggers["rt"]:
            if btn_state.get(4, False) or lt_pressed:
                self.screenshot_pressed.emit()
            else:
                self.page_scroll.emit(1)
        elif lt_pressed and not self.prev_triggers["lt"]:
            if rt_pressed:
                self.screenshot_pressed.emit()
            else:
                self.page_scroll.emit(-1)

        self.prev_triggers["lt"] = lt_pressed
        self.prev_triggers["rt"] = rt_pressed

        dx, dy = dpad_btn_dx, dpad_btn_dy
        if dx == 0 and dy == 0 and joy.get_numhats() > 0:
            hx, hy = joy.get_hat(0)
            if hx != 0 or hy != 0:
                dx, dy = hx, -hy

        if dx == 0 and dy == 0:
            deadzone = 0.50
            if abs(lx) > deadzone:
                dx = 1 if lx > 0 else -1
            if abs(ly) > deadzone:
                dy = 1 if ly > 0 else -1
            elif abs(ry) > 0.62:
                dy = 1 if ry > 0 else -1

        if dx != 0 or dy != 0:
            if (dx, dy) != self.last_dir:
                self.last_dir = (dx, dy)
                self.nav_hold_start = now
                self.last_nav_time = now
                self.rumble(0.08, 0.16, 14)
                self.navigate.emit(dx, dy)
            else:
                held_for = now - self.nav_hold_start
                cooldown = 0.068 if held_for > 0.50 else (0.13 if held_for > 0.22 else 0.25)
                if now - self.last_nav_time >= cooldown:
                    self.last_nav_time = now
                    self.rumble(0.06, 0.12, 10)
                    self.navigate.emit(dx, dy)
        else:
            self.last_dir = (0, 0)

    def _handle_button(self, btn: int) -> None:
        if self.mouse_mode and sys.platform == "win32" and _user32 is not None:
            if btn == 0:
                _user32.mouse_event(0x0002, 0, 0, 0, 0)
                _user32.mouse_event(0x0004, 0, 0, 0, 0)
                return
            if btn == 2:
                _user32.mouse_event(0x0008, 0, 0, 0, 0)
                _user32.mouse_event(0x0010, 0, 0, 0, 0)
                return

        if btn == 0:
            self.rumble(0.2, 0.4, 28)
            self.confirm_pressed.emit()
        elif btn == 1:
            self.rumble(0.12, 0.22, 18)
            self.back_pressed.emit()
        elif btn == 2:
            self.rumble(0.15, 0.3, 22)
            self.explorer_pressed.emit()
        elif btn == 3:
            self.rumble(0.15, 0.3, 22)
            self.gemini_pressed.emit()
        elif btn == 4:
            self.rumble(0.1, 0.2, 16)
            self.tab_switch.emit(-1)
        elif btn == 5:
            self.rumble(0.1, 0.2, 16)
            self.tab_switch.emit(1)
        elif btn == 6:
            self.rumble(0.18, 0.35, 25)
            self.qam_pressed.emit()
        elif btn == 7:
            self.rumble(0.18, 0.35, 25)
            self.menu_pressed.emit()
        elif btn == 8:
            self.rumble(0.15, 0.3, 22)
            self.search_pressed.emit()
        elif btn == 9:
            self.toggle_mouse_mode()
        elif btn == 10:
            self.rumble(0.25, 0.5, 35)
            self.menu_pressed.emit()


# =====================================================================
# MÉTÉO EN ARRIÈRE-PLAN
# =====================================================================
class WeatherFetchWorker(QThread):
    weather_ready = pyqtSignal(str)

    def __init__(self, city: str) -> None:
        super().__init__()
        self.city = city

    def run(self) -> None:
        try:
            q_city = urllib.parse.quote(self.city)
            geo_url = (
                f"https://geocoding-api.open-meteo.com/v1/search?name={q_city}&count=1&language=fr"
            )
            with urllib.request.urlopen(geo_url, timeout=5) as resp:
                geo_data = json.loads(resp.read().decode("utf-8"))
            results = geo_data.get("results")
            if not results:
                return
            loc = results[0]
            w_url = (
                f"https://api.open-meteo.com/v1/forecast?latitude={loc['latitude']}&longitude={loc['longitude']}"
                f"&current=temperature_2m"
            )
            with urllib.request.urlopen(w_url, timeout=5) as resp:
                w_data = json.loads(resp.read().decode("utf-8"))
            temp = round(w_data.get("current", {}).get("temperature_2m", 0))
            self.weather_ready.emit(f"{loc.get('name', self.city)} • {temp}°C")
        except Exception:
            pass


# =====================================================================
# NOTIFICATION TOAST STYLE STEAM BIG PICTURE
# =====================================================================
class SteamToastBanner(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("SteamToastBanner")
        self.setFixedSize(360, 74)
        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self._dismiss)
        self._anim = QPropertyAnimation(self, b"pos", self)
        self._anim.finished.connect(self._on_anim_finished)
        self._dismissing = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(3)

        self.title_lbl = QLabel("NOVA OS")
        self.title_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.body_lbl = QLabel("")
        self.body_lbl.setStyleSheet("font-size: 12px; opacity: 0.9;")

        layout.addWidget(self.title_lbl)
        layout.addWidget(self.body_lbl)

    def show_toast(self, title: str, message: str, duration_ms: int = 3200) -> None:
        self.title_lbl.setText(title)
        self.body_lbl.setText(message)
        self._anim.stop()
        self._dismissing = False
        end = self.pos()
        if self.parent():
            pw = self.parent().width()
            ph = self.parent().height()
            end = QPoint(pw - self.width() - 28, ph - self.height() - 118)
        if not self.isVisible():
            self.move(end + QPoint(80, 0))
        self.show()
        self.raise_()
        self._anim.setDuration(280)
        self._anim.setEasingCurve(QEasingCurve.Type.OutBack)
        self._anim.setStartValue(self.pos())
        self._anim.setEndValue(end)
        self._anim.start()
        self.hide_timer.start(duration_ms)

    def _dismiss(self) -> None:
        if not self.isVisible():
            return
        self._dismissing = True
        self._anim.stop()
        self._anim.setDuration(210)
        self._anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self._anim.setStartValue(self.pos())
        self._anim.setEndValue(self.pos() + QPoint(self.width() + 40, 0))
        self._anim.start()

    def _on_anim_finished(self) -> None:
        if self._dismissing:
            self._dismissing = False
            self.hide()

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #SteamToastBanner {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 12px;
            }}
            QLabel {{ color: {theme['text']}; background: transparent; border: none; }}
        """)


# =====================================================================
# TIROIR LATÉRAL GAUCHE — MENU STEAM BIG PICTURE
# =====================================================================
class SteamLeftDrawer(QFrame):
    nav_selected = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("SteamLeftDrawer")
        self.setFixedWidth(295)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 22, 18, 20)
        layout.setSpacing(6)

        brand = QLabel("NOVA OS")
        brand.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        layout.addWidget(brand)

        sub = QLabel(f"BIG PICTURE  •  {get_jit_status_label().upper()}")
        sub.setStyleSheet("font-size: 10px; font-weight: 700; opacity: 0.72; padding-bottom: 8px;")
        layout.addWidget(sub)

        items = [
            ("home", "Accueil (novashell~desktop)"),
            ("library", "Bibliothèque d'applications"),
            ("explorer", "Explorateur de fichiers"),
            ("konsole", "Nova Konsole (Terminal)"),
            ("notes", "Bloc-notes rapide"),
            ("palette", "Palette de commandes (Ctrl+P)"),
            ("gemini", "Assistant Gemini IA"),
            ("windows", "Fenêtres actives (Alt+Tab)"),
            ("toggle_taskbar", "Afficher / Cacher Barre des tâches (Ctrl+B)"),
            ("updates", f"Mises à jour (v{NOVA_OS_VERSION})"),
            ("settings", "Paramètres & Customisation"),
            ("win_settings", "Paramètres Windows (Win+I)"),
            ("setup", "Assistant Setup plein écran"),
        ]
        for key, label in items:
            btn = QPushButton(label)
            btn.setFixedHeight(36)
            btn.clicked.connect(lambda _c, k=key: self.nav_selected.emit(k))
            layout.addWidget(btn)

        layout.addStretch()

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: rgba(255,255,255,0.12);")
        layout.addWidget(sep)

        power_lbl = QLabel("ALIMENTATION")
        power_lbl.setStyleSheet("font-size: 10px; font-weight: 700; opacity: 0.7; padding-top: 4px;")
        layout.addWidget(power_lbl)

        for key, label in [
            ("restore_win", "Quitter vers Bureau Windows"),
            ("lock", "Verrouiller la session"),
            ("restart", "Redémarrer le PC"),
            ("shutdown", "Éteindre le PC"),
        ]:
            btn = QPushButton(label)
            btn.setFixedHeight(34)
            if key == "shutdown":
                btn.setObjectName("DangerDrawerBtn")
            btn.clicked.connect(lambda _c, k=key: self.nav_selected.emit(k))
            layout.addWidget(btn)

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #SteamLeftDrawer {{
                background-color: {theme['panel_bg']};
                border-right: 2px solid {theme['accent']};
            }}
            QLabel {{ color: {theme['text']}; background: transparent; border: none; }}
            QPushButton {{
                background-color: transparent;
                color: {theme['text']};
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 5px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {theme['accent_soft']};
                border: 1px solid {theme['accent']};
            }}
            QPushButton#DangerDrawerBtn {{
                color: #fca5a5;
            }}
            QPushButton#DangerDrawerBtn:hover {{
                background-color: rgba(220, 38, 38, 0.35);
                border: 1px solid #ef4444;
                color: #ffffff;
            }}
        """)


# =====================================================================
# TIROIR LATÉRAL DROIT — ACCÈS RAPIDE (•••)
# =====================================================================
class SteamQuickAccessDrawer(QFrame):
    open_settings_requested = pyqtSignal()
    theme_quick_changed = pyqtSignal(str)
    rumble_toggled = pyqtSignal(bool)
    win_taskbar_toggled = pyqtSignal(bool)
    nova_taskbar_hidden_toggled = pyqtSignal(bool)
    mouse_mode_requested = pyqtSignal()
    screenshot_requested = pyqtSignal()

    def __init__(self, hw: SystemHardwareController, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.hw = hw
        self.selected_row = 0
        self.sync_worker: HardwareSyncWorker | None = None
        self.setObjectName("SteamQuickDrawer")
        self.setFixedWidth(350)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 22, 20, 20)
        layout.setSpacing(11)

        header = QHBoxLayout()
        title = QLabel("ACCÈS RAPIDE")
        title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        btn_close = QPushButton("×")
        btn_close.setFixedSize(30, 30)
        btn_close.clicked.connect(self.hide)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        perf_box = QFrame()
        perf_box.setObjectName("QamSubCard")
        perf_v = QVBoxLayout(perf_box)
        perf_v.setContentsMargins(14, 10, 14, 10)
        self.perf_lbl = QLabel("CPU : --%   •   RAM : --%")
        self.perf_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.pad_lbl = QLabel(f"Manette : Aucune  •  {get_jit_status_label()}")
        self.pad_lbl.setStyleSheet("font-size: 11px; opacity: 0.85;")
        perf_v.addWidget(self.perf_lbl)
        perf_v.addWidget(self.pad_lbl)
        layout.addWidget(perf_box)

        self.btn_wifi = QPushButton("Wi-Fi : Vérification...")
        self.btn_wifi.setCheckable(True)
        self.btn_wifi.setFixedHeight(38)
        self.btn_wifi.clicked.connect(self._toggle_wifi)
        layout.addWidget(self.btn_wifi)

        vol_row = QHBoxLayout()
        self.btn_mute = QPushButton("Volume")
        self.btn_mute.setFixedWidth(90)
        self.btn_mute.clicked.connect(self._toggle_mute)
        self.vol_val_lbl = QLabel("65%")
        self.vol_val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        vol_row.addWidget(self.btn_mute)
        vol_row.addStretch()
        vol_row.addWidget(self.vol_val_lbl)
        layout.addLayout(vol_row)

        self.vol_slider = QSlider(Qt.Orientation.Horizontal)
        self.vol_slider.setRange(0, 100)
        self.vol_slider.valueChanged.connect(self._on_volume_changed)
        layout.addWidget(self.vol_slider)

        bri_row = QHBoxLayout()
        bri_row.addWidget(QLabel("Luminosité"))
        bri_row.addStretch()
        self.bri_val_lbl = QLabel("80%")
        bri_row.addWidget(self.bri_val_lbl)
        layout.addLayout(bri_row)

        self.bri_slider = QSlider(Qt.Orientation.Horizontal)
        self.bri_slider.setRange(10, 100)
        self.bri_slider.valueChanged.connect(self._on_brightness_changed)
        layout.addWidget(self.bri_slider)

        media_row = QHBoxLayout()
        btn_prev = QPushButton("|<")
        btn_prev.clicked.connect(lambda: SystemHardwareController.send_media_key(0xB1))
        btn_play = QPushButton("Lecture / Pause")
        btn_play.clicked.connect(lambda: SystemHardwareController.send_media_key(0xB3))
        btn_next = QPushButton(">|")
        btn_next.clicked.connect(lambda: SystemHardwareController.send_media_key(0xB0))
        media_row.addWidget(btn_prev)
        media_row.addWidget(btn_play, 1)
        media_row.addWidget(btn_next)
        layout.addLayout(media_row)

        pad_tools_row = QHBoxLayout()
        self.btn_rumble = QPushButton("Vibrations : ON")
        self.btn_rumble.setCheckable(True)
        self.btn_rumble.setChecked(True)
        self.btn_rumble.clicked.connect(self._on_rumble_clicked)

        self.btn_mouse_mode = QPushButton("Souris R3 : OFF")
        self.btn_mouse_mode.setCheckable(True)
        self.btn_mouse_mode.clicked.connect(lambda _c: self.mouse_mode_requested.emit())
        pad_tools_row.addWidget(self.btn_rumble)
        pad_tools_row.addWidget(self.btn_mouse_mode)
        layout.addLayout(pad_tools_row)

        power_row = QHBoxLayout()
        self.combo_power = QComboBox()
        self.combo_power.addItems(["Équilibré", "Performances élevées", "Économie d'énergie"])
        self.combo_power.currentTextChanged.connect(self._apply_windows_power_plan)

        btn_shot = QPushButton("Capture (F12)")
        btn_shot.clicked.connect(self.screenshot_requested.emit)
        power_row.addWidget(self.combo_power, 1)
        power_row.addWidget(btn_shot)
        layout.addLayout(power_row)

        tb_row = QHBoxLayout()
        self.btn_win_taskbar = QPushButton("Barre Win : Masquée")
        self.btn_win_taskbar.setCheckable(True)
        self.btn_win_taskbar.setChecked(True)
        self.btn_win_taskbar.clicked.connect(self._on_win_taskbar_clicked)

        self.btn_nova_taskbar = QPushButton("Barre Nova : Visible")
        self.btn_nova_taskbar.setCheckable(True)
        self.btn_nova_taskbar.setChecked(False)
        self.btn_nova_taskbar.clicked.connect(self._on_nova_taskbar_clicked)
        tb_row.addWidget(self.btn_win_taskbar)
        tb_row.addWidget(self.btn_nova_taskbar)
        layout.addLayout(tb_row)

        layout.addWidget(QLabel("Thème d'affichage :"))
        self.combo_theme = QComboBox()
        self.combo_theme.addItems(list(THEMES.keys()))
        self.combo_theme.currentTextChanged.connect(self.theme_quick_changed.emit)
        layout.addWidget(self.combo_theme)

        layout.addStretch()

        btn_settings = QPushButton("Tous les paramètres & Customisation")
        btn_settings.setFixedHeight(38)
        btn_settings.clicked.connect(self.open_settings_requested.emit)
        layout.addWidget(btn_settings)

    def _on_rumble_clicked(self, checked: bool) -> None:
        self.btn_rumble.setText("Vibrations : ON" if checked else "Vibrations : OFF")
        self.rumble_toggled.emit(checked)

    def _on_win_taskbar_clicked(self, checked: bool) -> None:
        self.btn_win_taskbar.setText(
            "Barre Win : Masquée" if checked else "Barre Win : Visible"
        )
        self.win_taskbar_toggled.emit(checked)

    def _on_nova_taskbar_clicked(self, checked: bool) -> None:
        self.btn_nova_taskbar.setText(
            "Barre Nova : Cachée" if checked else "Barre Nova : Visible"
        )
        self.nova_taskbar_hidden_toggled.emit(checked)

    def set_win_taskbar_badge(self, hidden: bool) -> None:
        self.btn_win_taskbar.blockSignals(True)
        self.btn_win_taskbar.setChecked(hidden)
        self.btn_win_taskbar.setText(
            "Barre Win : Masquée" if hidden else "Barre Win : Visible"
        )
        self.btn_win_taskbar.blockSignals(False)

    def set_nova_taskbar_badge(self, hidden: bool) -> None:
        self.btn_nova_taskbar.blockSignals(True)
        self.btn_nova_taskbar.setChecked(hidden)
        self.btn_nova_taskbar.setText(
            "Barre Nova : Cachée" if hidden else "Barre Nova : Visible"
        )
        self.btn_nova_taskbar.blockSignals(False)

    def set_mouse_mode_badge(self, active: bool) -> None:
        self.btn_mouse_mode.blockSignals(True)
        self.btn_mouse_mode.setChecked(active)
        self.btn_mouse_mode.setText("Souris R3 : ON" if active else "Souris R3 : OFF")
        self.btn_mouse_mode.blockSignals(False)

    def _apply_windows_power_plan(self, label: str) -> None:
        if sys.platform != "win32":
            return
        guid_map = {
            "Équilibré": "381b4222-f694-41f0-9685-ff5bb260df2e",
            "Performances élevées": "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
            "Économie d'énergie": "a1841308-3541-4fab-bc81-f71556f20b4a",
        }
        guid = guid_map.get(label)
        if guid:
            subprocess.Popen(
                ["powercfg", "/setactive", guid],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=NO_WINDOW_FLAG,
            )

    def sync_hardware_states_async(self) -> None:
        stop_thread_safely(self.sync_worker, 300)
        self.sync_worker = HardwareSyncWorker(self.hw)
        self.sync_worker.synced.connect(self._apply_hw_values)
        self.sync_worker.start()

    def _apply_hw_values(self, vol: int, bri: int, connected: bool, ssid: str) -> None:
        self.vol_slider.blockSignals(True)
        self.vol_slider.setValue(vol)
        self.vol_slider.blockSignals(False)
        self.vol_val_lbl.setText(f"{vol}%")

        self.bri_slider.blockSignals(True)
        self.bri_slider.setValue(bri)
        self.bri_slider.blockSignals(False)
        self.bri_val_lbl.setText(f"{bri}%")

        self.btn_wifi.blockSignals(True)
        self.btn_wifi.setChecked(connected)
        short_ssid = ssid[:20] + "..." if len(ssid) > 22 else ssid
        self.btn_wifi.setText(f"Wi-Fi : {short_ssid}" if connected else "Wi-Fi : Désactivé")
        self.btn_wifi.blockSignals(False)

    def _on_volume_changed(self, value: int) -> None:
        self.vol_val_lbl.setText(f"{value}%")
        self.hw.set_volume(value)

    def _toggle_mute(self) -> None:
        muted = self.hw.toggle_mute()
        self.btn_mute.setText("Muet" if muted else "Volume")

    def _on_brightness_changed(self, value: int) -> None:
        self.bri_val_lbl.setText(f"{value}%")
        self.hw.set_brightness(value)

    def _toggle_wifi(self, checked: bool) -> None:
        self.hw.set_wifi_enabled(checked)
        self.btn_wifi.setText("Wi-Fi : Activation..." if checked else "Wi-Fi : Désactivé")
        QTimer.singleShot(2500, self.sync_hardware_states_async)

    def handle_gamepad_nav(self, dx: int, dy: int) -> None:
        if dy != 0:
            self.selected_row = (self.selected_row + dy) % 2
        if dx != 0:
            if self.selected_row == 0:
                self.vol_slider.setValue(self.vol_slider.value() + dx * 5)
            else:
                self.bri_slider.setValue(self.bri_slider.value() + dx * 5)

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #SteamQuickDrawer {{
                background-color: {theme['panel_bg']};
                border-left: 2px solid {theme['accent']};
            }}
            #QamSubCard {{
                background-color: {theme['card_bg']};
                border: 1px solid {theme['border']};
                border-radius: 10px;
            }}
            QLabel {{ color: {theme['text']}; background: transparent; border: none; }}
            QComboBox {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 7px 10px;
            }}
            QPushButton {{
                background-color: {theme['card_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 6px 8px;
                font-size: 11px;
                font-weight: 600;
            }}
            QPushButton:hover {{ border-color: {theme['accent']}; }}
            QPushButton:checked {{
                background-color: {theme['accent_soft']};
                border: 1px solid {theme['accent']};
            }}
            QSlider::groove:horizontal {{
                height: 6px;
                background: {theme['card_bg']};
                border-radius: 3px;
            }}
            QSlider::sub-page:horizontal {{
                background: {theme['accent']};
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                background: {theme['text']};
                border: 2px solid {theme['accent']};
                width: 16px;
                height: 16px;
                margin: -6px 0;
                border-radius: 9px;
            }}
        """)


# =====================================================================
# CARTE BIG PICTURE AVEC ANIMATION DE FOCUS & SURVOL FLUIDE
# =====================================================================
class BigPictureTileCard(QFrame):
    activated = pyqtSignal(str)
    focused_clicked = pyqtSignal(int)
    context_requested = pyqtSignal(str, QPoint)

    def __init__(
        self,
        index: int,
        path: str,
        title: str,
        category: str,
        icon: QIcon,
        card_width: int = 176,
        is_hero: bool = False,
        radius: int = 12,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.index = index
        self.path = path
        self.title = title
        self.category = category
        self.is_hero = is_hero
        self.radius = radius
        self.accent_color = "#1a9fff"
        self.focus_border = "#ffffff"
        self.card_bg = "rgba(35, 44, 57, 0.90)"
        self._base_icon = icon

        w = int(card_width * 1.45) if is_hero else card_width
        h = int(card_width * 1.18) if is_hero else int(card_width * 1.24)
        self.setFixedSize(w, h)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._base_icon_px = 68 if is_hero else 54
        self._cur_icon_px = self._base_icon_px

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 12)
        layout.setSpacing(8)

        top_row = QHBoxLayout()
        self.cat_lbl = QLabel(category)
        self.cat_lbl.setStyleSheet(
            "font-size: 9px; font-weight: 800; letter-spacing: 0.8px; "
            "color: rgba(255,255,255,0.75); background: rgba(0,0,0,0.34); "
            "border-radius: 4px; padding: 2px 6px;"
        )
        top_row.addWidget(self.cat_lbl)
        top_row.addStretch()
        layout.addLayout(top_row)

        layout.addStretch()

        self.icon_lbl = QLabel()
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_lbl.setFixedHeight(self._base_icon_px + 12)
        self.icon_lbl.setPixmap(icon.pixmap(QSize(self._base_icon_px, self._base_icon_px)))
        self.icon_lbl.setStyleSheet("background: transparent; border: none;")
        layout.addWidget(self.icon_lbl)

        layout.addStretch()

        short_title = title if len(title) <= 24 else title[:21] + "..."
        self.title_lbl = QLabel(short_title)
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl.setWordWrap(True)
        self.title_lbl.setFont(QFont("Segoe UI", 12 if is_hero else 11, QFont.Weight.Bold))
        self.title_lbl.setStyleSheet("color: #ffffff; background: transparent; border: none;")
        layout.addWidget(self.title_lbl)

        self.launch_pill = QLabel("▸  LANCER")
        self.launch_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.launch_pill.setFixedHeight(24)
        self.launch_pill.setVisible(False)
        layout.addWidget(self.launch_pill)

        # Animation fluide de mise à l'échelle de l'icône lors du focus / survol
        self._scale_anim = QVariantAnimation(self)
        self._scale_anim.setDuration(190)
        self._scale_anim.setEasingCurve(QEasingCurve.Type.OutBack)
        self._scale_anim.valueChanged.connect(self._on_icon_scale_step)

        self._selected = False
        self._hovered = False
        self._last_style = ""
        self._restyle()

    def _on_icon_scale_step(self, val) -> None:
        px = int(val)
        if px != self._cur_icon_px:
            self._cur_icon_px = px
            self.icon_lbl.setPixmap(self._base_icon.pixmap(QSize(px, px)))

    def _animate_icon_to(self, target_px: int) -> None:
        if self._cur_icon_px == target_px and self._scale_anim.state() != QAbstractAnimation.State.Running:
            return
        self._scale_anim.stop()
        self._scale_anim.setStartValue(self._cur_icon_px)
        self._scale_anim.setEndValue(target_px)
        self._scale_anim.start()

    def enterEvent(self, event) -> None:
        self._hovered = True
        if not self._selected:
            self._animate_icon_to(self._base_icon_px + 6)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hovered = False
        if not self._selected:
            self._animate_icon_to(self._base_icon_px)
        super().leaveEvent(event)

    def apply_palette(self, theme: dict, radius: int = 12) -> None:
        self.accent_color = theme["accent"]
        self.focus_border = theme["focus_border"]
        self.card_bg = theme["card_bg"]
        self.radius = radius
        self.launch_pill.setStyleSheet(
            f"background-color: {self.accent_color}; color: #0b1118; "
            "font-size: 10px; font-weight: 800; border-radius: 5px;"
        )
        self._restyle()

    def set_selected(self, selected: bool) -> None:
        if selected == self._selected:
            return
        self._selected = selected
        if selected:
            self._animate_icon_to(self._base_icon_px + 10)
        else:
            self._animate_icon_to(self._base_icon_px + (6 if self._hovered else 0))
        self._restyle()

    def _restyle(self) -> None:
        selected = self._selected
        self.launch_pill.setVisible(selected)
        if selected:
            style = (f"""
                BigPictureTileCard {{
                    background-color: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 rgba(42, 65, 92, 0.96),
                        stop:1 rgba(24, 38, 56, 0.98)
                    );
                    border: 3px solid {self.focus_border};
                    border-radius: {self.radius}px;
                }}
            """)
        else:
            style = (f"""
                BigPictureTileCard {{
                    background-color: {self.card_bg};
                    border: 1px solid rgba(255, 255, 255, 0.12);
                    border-radius: {self.radius}px;
                }}
                BigPictureTileCard:hover {{
                    border: 2px solid {self.accent_color};
                }}
            """)
        if style != self._last_style:
            self._last_style = style
            self.setStyleSheet(style)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.focused_clicked.emit(self.index)
        elif event.button() == Qt.MouseButton.RightButton:
            self.focused_clicked.emit(self.index)
            self.context_requested.emit(self.path, event.globalPosition().toPoint())

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.activated.emit(self.path)


# =====================================================================
# EXPLORATEUR DE FICHIERS AVEC RECHERCHE GLOBALE PC
# =====================================================================
class FileExplorerWindow(QFrame):
    closed = pyqtSignal()
    desktop_changed = pyqtSignal()
    open_in_konsole_requested = pyqtSignal(str)

    def __init__(self, initial_path: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.current_path = initial_path
        self.history: list[str] = []
        self.icon_provider = QFileIconProvider()
        self.drag_pos: QPoint | None = None
        self.search_worker: GlobalFileSearchWorker | None = None
        self.setObjectName("ExplorerWindow")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 12, 14, 12)
        main_layout.setSpacing(10)

        title_bar = QHBoxLayout()
        title_lbl = QLabel("EXPLORATEUR DE FICHIERS NOVA OS")
        title_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))

        btn_konsole = QPushButton(">_ Konsole ici")
        btn_konsole.clicked.connect(lambda: self.open_in_konsole_requested.emit(self.current_path))

        btn_native = QPushButton("Windows Explorer")
        btn_native.clicked.connect(lambda: open_path(self.current_path))

        btn_close = QPushButton("×")
        btn_close.setFixedSize(30, 28)
        btn_close.setStyleSheet(
            "QPushButton { background-color: #dc2626; color: white; font-weight: bold; }"
        )
        btn_close.clicked.connect(self.close_explorer)

        title_bar.addWidget(title_lbl)
        title_bar.addStretch()
        title_bar.addWidget(btn_konsole)
        title_bar.addWidget(btn_native)
        title_bar.addWidget(btn_close)
        main_layout.addLayout(title_bar)

        nav_bar = QHBoxLayout()
        btn_back = QPushButton("←")
        btn_back.setFixedWidth(36)
        btn_back.clicked.connect(self.go_back)

        btn_up = QPushButton("↑")
        btn_up.setFixedWidth(36)
        btn_up.clicked.connect(self.go_up)

        btn_refresh = QPushButton("↻")
        btn_refresh.setFixedWidth(36)
        btn_refresh.clicked.connect(lambda: self.load_directory(self.current_path, False))

        self.path_input = QLineEdit()
        self.path_input.returnPressed.connect(lambda: self.load_directory(self.path_input.text()))

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher un fichier sur le PC...")
        self.search_input.setFixedWidth(250)
        self.search_input.returnPressed.connect(self._run_global_search)

        btn_search_pc = QPushButton("Chercher")
        btn_search_pc.clicked.connect(self._run_global_search)

        btn_pin = QPushButton("+ NovaDesktop")
        btn_pin.setToolTip("Ajouter la sélection dans ~/novashell~desktop/")
        btn_pin.clicked.connect(self.pin_selected_to_novadesktop)

        btn_new_folder = QPushButton("+ Dossier")
        btn_new_folder.clicked.connect(self.create_folder)

        btn_delete = QPushButton("Corbeille")
        btn_delete.clicked.connect(self.delete_selected)

        nav_bar.addWidget(btn_back)
        nav_bar.addWidget(btn_up)
        nav_bar.addWidget(btn_refresh)
        nav_bar.addWidget(self.path_input, 1)
        nav_bar.addWidget(self.search_input)
        nav_bar.addWidget(btn_search_pc)
        nav_bar.addWidget(btn_pin)
        nav_bar.addWidget(btn_new_folder)
        nav_bar.addWidget(btn_delete)
        main_layout.addLayout(nav_bar)

        body = QHBoxLayout()
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(205)
        self._populate_sidebar()
        self.sidebar.itemClicked.connect(self._on_sidebar_clicked)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Nom", "Emplacement / Type", "Taille", "Modifié le"])
        self.tree.setColumnWidth(0, 310)
        self.tree.setColumnWidth(1, 240)
        self.tree.setColumnWidth(2, 95)
        self.tree.itemDoubleClicked.connect(self._on_item_activated)

        body.addWidget(self.sidebar)
        body.addWidget(self.tree, 1)
        main_layout.addLayout(body, 1)

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #ExplorerWindow {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 14px;
            }}
            QLabel {{ color: {theme['text']}; }}
            QLineEdit {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 13px;
            }}
            QPushButton {{
                background-color: {theme['card_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {theme['accent_soft']};
                border-color: {theme['accent']};
            }}
            QListWidget, QTreeWidget {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                font-size: 13px;
                outline: none;
            }}
            QTreeWidget::item {{ padding: 5px; }}
            QTreeWidget::item:selected, QListWidget::item:selected {{
                background-color: {theme['accent']};
                color: #0b1118;
                font-weight: bold;
                border-radius: 4px;
            }}
            QHeaderView::section {{
                background-color: {theme['card_bg']};
                color: {theme['text_muted']};
                border: none;
                padding: 6px;
                font-weight: bold;
            }}
        """)

    def _populate_sidebar(self) -> None:
        home = Path.home()
        places = [
            ("NovaDesktop (~desktop)", str(ensure_novashell_desktop())),
            ("Bureau Windows", str(home / "Desktop")),
            ("Documents", str(home / "Documents")),
            ("Téléchargements", str(home / "Downloads")),
            ("Images", str(home / "Pictures")),
            ("Musique", str(home / "Music")),
            ("Vidéos", str(home / "Videos")),
            ("Dossier Utilisateur", str(home)),
            ("Corbeille", RECYCLE_BIN_TOKEN),
        ]
        for label, path in places:
            if path == RECYCLE_BIN_TOKEN or os.path.exists(path):
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, path)
                self.sidebar.addItem(item)

        for drive in get_available_drives():
            item = QListWidgetItem(f"Disque ({drive})")
            item.setData(Qt.ItemDataRole.UserRole, drive)
            self.sidebar.addItem(item)

    def _on_sidebar_clicked(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.ItemDataRole.UserRole)
        if path == RECYCLE_BIN_TOKEN:
            open_path(RECYCLE_BIN_TOKEN)
        elif path:
            self.load_directory(path)

    def load_directory(self, path: str, record_history: bool = True) -> None:
        if path == RECYCLE_BIN_TOKEN:
            open_path(RECYCLE_BIN_TOKEN)
            return
        if not os.path.exists(path):
            return
        if os.path.isfile(path):
            open_path(path)
            return

        if record_history and self.current_path != path:
            self.history.append(self.current_path)

        self.current_path = os.path.abspath(path)
        self.path_input.setText(self.current_path)
        self.tree.clear()

        try:
            entries = list(os.scandir(self.current_path))
        except PermissionError:
            QMessageBox.warning(self, "Accès refusé", "Permissions insuffisantes.")
            return

        entries.sort(key=lambda e: (not e.is_dir(), e.name.lower()))

        for entry in entries:
            try:
                icon = get_rich_file_icon(entry.path, self.icon_provider)
                is_dir = entry.is_dir()
                ftype = "Dossier" if is_dir else (Path(entry.name).suffix.upper() or "Fichier")
                size_str = "" if is_dir else format_size(entry.stat().st_size)
                mtime = datetime.fromtimestamp(entry.stat().st_mtime).strftime("%d/%m/%Y %H:%M")

                row = QTreeWidgetItem([entry.name, ftype, size_str, mtime])
                row.setIcon(0, icon)
                row.setData(0, Qt.ItemDataRole.UserRole, entry.path)
                self.tree.addTopLevelItem(row)
            except OSError:
                continue

        if self.tree.topLevelItemCount() > 0:
            self.tree.setCurrentItem(self.tree.topLevelItem(0))

    def _run_global_search(self) -> None:
        query = self.search_input.text().strip()
        if not query:
            self.load_directory(self.current_path, record_history=False)
            return
        if self.search_worker and self.search_worker.isRunning():
            self.search_worker.cancel()

        self.tree.clear()
        placeholder = QTreeWidgetItem([f"Recherche de « {query} » sur le PC...", "", "", ""])
        self.tree.addTopLevelItem(placeholder)

        self.search_worker = GlobalFileSearchWorker(query, max_results=120)
        self.search_worker.results_ready.connect(self._on_global_search_results)
        self.search_worker.start()

    def _on_global_search_results(self, paths: list[str]) -> None:
        self.tree.clear()
        if not paths:
            self.tree.addTopLevelItem(QTreeWidgetItem(["Aucun fichier trouvé.", "", "", ""]))
            return

        for p in paths:
            try:
                path_obj = Path(p)
                icon = get_rich_file_icon(p, self.icon_provider)
                is_dir = path_obj.is_dir()
                size_str = "Dossier" if is_dir else format_size(path_obj.stat().st_size)
                mtime = datetime.fromtimestamp(path_obj.stat().st_mtime).strftime("%d/%m/%Y %H:%M")
                row = QTreeWidgetItem([path_obj.name, str(path_obj.parent), size_str, mtime])
                row.setIcon(0, icon)
                row.setData(0, Qt.ItemDataRole.UserRole, p)
                self.tree.addTopLevelItem(row)
            except OSError:
                continue

        if self.tree.topLevelItemCount() > 0:
            self.tree.setCurrentItem(self.tree.topLevelItem(0))

    def pin_selected_to_novadesktop(self) -> None:
        item = self.tree.currentItem()
        if not item:
            return
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if not path:
            return
        if install_item_to_novashell_desktop(path):
            self.desktop_changed.emit()
            QMessageBox.information(
                self,
                "NovaDesktop",
                f"« {Path(path).name} » a été ajouté à {NOVASHELL_DESKTOP_DIR}.",
            )

    def _on_item_activated(self, item: QTreeWidgetItem) -> None:
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path:
            self.load_directory(path)

    def go_back(self) -> None:
        if self.history:
            self.load_directory(self.history.pop(), record_history=False)

    def go_up(self) -> None:
        parent = str(Path(self.current_path).parent)
        if parent and parent != self.current_path:
            self.load_directory(parent)

    def create_folder(self) -> None:
        name, ok = QInputDialog.getText(self, "Nouveau dossier", "Nom du dossier :")
        if ok and name.strip():
            try:
                (Path(self.current_path) / name.strip()).mkdir(exist_ok=False)
                self.load_directory(self.current_path, record_history=False)
                self.desktop_changed.emit()
            except Exception as exc:
                QMessageBox.warning(self, "Erreur", str(exc))

    def delete_selected(self) -> None:
        item = self.tree.currentItem()
        if not item:
            return
        path = item.data(0, Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self,
            "Mettre à la corbeille",
            f"Déplacer « {Path(path).name} » vers la Corbeille ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                move_to_recycle_bin(path)
                self.load_directory(self.current_path, record_history=False)
                self.desktop_changed.emit()
            except Exception as exc:
                QMessageBox.warning(self, "Erreur", str(exc))

    def close_explorer(self) -> None:
        self.hide()
        self.closed.emit()

    def handle_gamepad_nav(self, dy: int) -> None:
        count = self.tree.topLevelItemCount()
        if count == 0:
            return
        current = self.tree.currentItem()
        idx = self.tree.indexOfTopLevelItem(current) if current else 0
        self.tree.setCurrentItem(self.tree.topLevelItem(max(0, min(count - 1, idx + dy))))

    def handle_gamepad_confirm(self) -> None:
        current = self.tree.currentItem()
        if current:
            self._on_item_activated(current)

    def handle_gamepad_tab(self, delta: int) -> None:
        count = self.sidebar.count()
        if count == 0:
            return
        new_row = (self.sidebar.currentRow() + delta) % count
        self.sidebar.setCurrentRow(new_row)
        it = self.sidebar.item(new_row)
        if it:
            self._on_sidebar_clicked(it)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() < 45:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event) -> None:
        if self.drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

    def mouseReleaseEvent(self, event) -> None:
        self.drag_pos = None


# =====================================================================
# NOVA KONSOLE (TERMINAL INTÉGRÉ)
# =====================================================================
class NovaKonsoleWindow(QFrame):
    """Terminal PowerShell / CMD intégré au shell."""

    output_ready = pyqtSignal(str)

    def __init__(self, initial_cwd: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.cwd = initial_cwd
        self.drag_pos: QPoint | None = None
        self.setObjectName("NovaKonsoleWindow")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        title = QLabel("NOVA KONSOLE — TERMINAL SYSTÈME")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        btn_clear = QPushButton("Effacer")
        btn_clear.clicked.connect(lambda: self.output_area.clear())
        btn_close = QPushButton("×")
        btn_close.setFixedSize(30, 26)
        btn_close.setStyleSheet("QPushButton { background-color: #dc2626; color: white; font-weight: bold; }")
        btn_close.clicked.connect(self.close_konsole)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_clear)
        header.addWidget(btn_close)
        layout.addLayout(header)

        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True)
        self.output_area.setFont(QFont("Consolas", 10))
        self.output_area.setPlainText(
            f"NovaShell Konsole [{get_jit_status_label()}]\n"
            "Tapez une commande PowerShell / CMD (ex: dir, ipconfig, systeminfo, cls)...\n"
        )
        layout.addWidget(self.output_area, 1)

        input_row = QHBoxLayout()
        self.prompt_lbl = QLabel(f"{self.cwd}>")
        self.prompt_lbl.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        self.cmd_input = QLineEdit()
        self.cmd_input.setFont(QFont("Consolas", 10))
        self.cmd_input.setPlaceholderText("Commande...")
        self.cmd_input.returnPressed.connect(self._on_submit)
        btn_run = QPushButton("Exécuter")
        btn_run.clicked.connect(self._on_submit)
        input_row.addWidget(self.prompt_lbl)
        input_row.addWidget(self.cmd_input, 1)
        input_row.addWidget(btn_run)
        layout.addLayout(input_row)

        self.output_ready.connect(self._append_output)

    def _on_submit(self) -> None:
        cmd = self.cmd_input.text().strip()
        if not cmd:
            return
        self.cmd_input.clear()
        self.run_command(cmd)

    def run_command(self, cmd: str) -> None:
        self._append_output(f"\n{self.cwd}> {cmd}")
        low = cmd.lower()
        if low in ("cls", "clear"):
            self.output_area.clear()
            return
        if low.startswith("cd "):
            target = cmd[3:].strip().strip('"')
            new_dir = os.path.abspath(os.path.join(self.cwd, target))
            if os.path.isdir(new_dir):
                self.cwd = new_dir
                self.prompt_lbl.setText(f"{self.cwd}>")
            else:
                self._append_output(f"Dossier introuvable : {target}")
            return

        def _worker() -> None:
            try:
                shell_cmd = (
                    ["powershell", "-NoProfile", "-Command", cmd]
                    if sys.platform == "win32"
                    else ["bash", "-c", cmd]
                )
                proc = subprocess.run(
                    shell_cmd,
                    cwd=self.cwd,
                    capture_output=True,
                    text=True,
                    errors="replace",
                    timeout=20,
                    creationflags=NO_WINDOW_FLAG,
                )
                out = (proc.stdout or "") + (proc.stderr or "")
                self.output_ready.emit(out.rstrip() or "(Commande terminée sans sortie)")
            except Exception as exc:
                self.output_ready.emit(f"Erreur : {exc}")

        threading.Thread(target=_worker, daemon=True).start()

    def _append_output(self, text: str) -> None:
        self.output_area.append(text)
        self.output_area.moveCursor(QTextCursor.MoveOperation.End)

    def close_konsole(self) -> None:
        self.hide()

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #NovaKonsoleWindow {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 14px;
            }}
            QLabel {{ color: {theme['text']}; background: transparent; }}
            QTextEdit, QLineEdit {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 6px 10px;
            }}
            QPushButton {{
                background-color: {theme['card_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 6px;
                padding: 5px 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{ border-color: {theme['accent']}; }}
        """)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() < 42:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event) -> None:
        if self.drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

    def mouseReleaseEvent(self, event) -> None:
        self.drag_pos = None


# =====================================================================
# BLOC-NOTES RAPIDE PERSISTANT
# =====================================================================
class QuickNotesWindow(QFrame):
    """Bloc-notes rapide sauvegardé automatiquement dans ~/.novashell_notes.txt."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("QuickNotesWindow")
        self.setFixedSize(560, 420)
        self.drag_pos: QPoint | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()
        title = QLabel("BLOC-NOTES RAPIDE NOVA OS")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        btn_close = QPushButton("×")
        btn_close.setFixedSize(30, 26)
        btn_close.clicked.connect(self.hide)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        self.editor = QTextEdit()
        self.editor.setPlaceholderText("Écrivez vos notes ici (sauvegarde automatique)...")
        if NOTES_FILE.exists():
            try:
                self.editor.setPlainText(NOTES_FILE.read_text(encoding="utf-8"))
            except Exception:
                pass
        self.editor.textChanged.connect(self._save_notes)
        layout.addWidget(self.editor, 1)

    def _save_notes(self) -> None:
        try:
            NOTES_FILE.write_text(self.editor.toPlainText(), encoding="utf-8")
        except Exception:
            pass

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #QuickNotesWindow {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 14px;
            }}
            QLabel {{ color: {theme['text']}; background: transparent; }}
            QTextEdit {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }}
            QPushButton {{
                background-color: {theme['card_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 6px;
                font-weight: bold;
            }}
        """)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() < 42:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event) -> None:
        if self.drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

    def mouseReleaseEvent(self, event) -> None:
        self.drag_pos = None


# =====================================================================
# PALETTE DE COMMANDES RAPIDE (CTRL+P)
# =====================================================================
class CommandPaletteOverlay(QFrame):
    """Palette d'actions rapides style Spotlight."""

    command_executed = pyqtSignal(str, str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("CommandPaletteOverlay")
        self.setFixedSize(620, 380)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        self.query_input = QLineEdit()
        self.query_input.setFixedHeight(42)
        self.query_input.setPlaceholderText("Action, thème, calcul (= 12*8), URL ou > commande...")
        self.query_input.textChanged.connect(self._filter_items)
        self.query_input.returnPressed.connect(self._execute_current)
        self.query_input.installEventFilter(self)
        layout.addWidget(self.query_input)

        self.results_list = QListWidget()
        self.results_list.itemActivated.connect(self._on_item_clicked)
        layout.addWidget(self.results_list, 1)

        self.base_actions: list[tuple[str, str, str]] = [
            ("Afficher / Cacher la barre des tâches Nova (Ctrl+B)", "toggle_taskbar", ""),
            ("Ouvrir l'Explorateur de fichiers", "explorer", ""),
            ("Ouvrir Nova Konsole (Terminal)", "konsole", ""),
            ("Ouvrir Bloc-notes rapide", "notes", ""),
            ("Ouvrir Assistant Gemini IA", "gemini", ""),
            ("Vérifier les mises à jour Nova OS", "updates", ""),
            ("Paramètres & Customisation NovaOS", "settings", ""),
            ("Paramètres Windows (Win+I)", "win_settings", ""),
            ("Assistant Setup plein écran", "setup", ""),
            ("Prendre une capture d'écran (F12)", "screenshot", ""),
            ("Activer / Désactiver Mode Souris Manette (R3)", "mouse", ""),
            ("Créer un dossier sur NovaDesktop", "new_folder", ""),
            ("Afficher les raccourcis clavier (F1)", "help", ""),
            ("Afficher les éléments récents", "show_recent", ""),
            ("Vider l'historique des récents", "clear_recent", ""),
            ("Ouvrir NovaDesktop dans l'Explorateur Windows", "open_desktop_dir", ""),
            ("Verrouiller la session", "power", "lock"),
            ("Mettre le PC en veille", "power", "sleep"),
            ("Redémarrer le PC", "power", "restart"),
            ("Éteindre le PC", "power", "shutdown"),
        ]
        for t_name in THEMES:
            self.base_actions.append((f"Appliquer le thème : {t_name}", "theme", t_name))

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if obj is self.query_input and event.type() == QEvent.Type.KeyPress:
            key = event.key()
            n = self.results_list.count()
            if key in (Qt.Key.Key_Down, Qt.Key.Key_Up) and n:
                step = 1 if key == Qt.Key.Key_Down else -1
                self.results_list.setCurrentRow((self.results_list.currentRow() + step) % n)
                return True
            if key == Qt.Key.Key_Escape:
                self.hide()
                return True
        return super().eventFilter(obj, event)

    def open_palette(self) -> None:
        self.query_input.clear()
        self._filter_items("")
        self.show()
        self.raise_()
        self.query_input.setFocus()

    def _filter_items(self, text: str) -> None:
        self.results_list.clear()
        q = text.strip()

        if q.startswith("="):
            expr = q[1:].strip()
            if expr and re.fullmatch(r"[0-9+\-*/().\s%]+", expr):
                try:
                    val = str(eval(expr, {"__builtins__": None}, {}))
                    it = QListWidgetItem(f"Calculatrice : {expr} = {val} (Entrée pour copier)")
                    it.setData(Qt.ItemDataRole.UserRole, ("calc", val))
                    self.results_list.addItem(it)
                except Exception:
                    pass

        if q.startswith(">") and len(q) > 1:
            cmd = q[1:].strip()
            it = QListWidgetItem(f"Exécuter dans Konsole : {cmd}")
            it.setData(Qt.ItemDataRole.UserRole, ("konsole_cmd", cmd))
            self.results_list.addItem(it)

        if q.startswith(("http://", "https://")):
            it = QListWidgetItem(f"Ouvrir l'URL : {q}")
            it.setData(Qt.ItemDataRole.UserRole, ("url", q))
            self.results_list.addItem(it)

        tokens = q.lower().split()
        for label, act, arg in self.base_actions:
            label_low = label.lower()
            if all(t in label_low for t in tokens):
                it = QListWidgetItem(label)
                it.setData(Qt.ItemDataRole.UserRole, (act, arg))
                self.results_list.addItem(it)

        if self.results_list.count() > 0:
            self.results_list.setCurrentRow(0)

    def _execute_current(self) -> None:
        it = self.results_list.currentItem()
        if it:
            self._on_item_clicked(it)

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        data = item.data(Qt.ItemDataRole.UserRole)
        self.hide()
        if data:
            self.command_executed.emit(data[0], data[1])

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #CommandPaletteOverlay {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 14px;
            }}
            QLineEdit, QListWidget {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
            }}
            QListWidget::item {{ padding: 8px; border-radius: 6px; }}
            QListWidget::item:selected {{
                background-color: {theme['accent']};
                color: #0b1118;
                font-weight: bold;
            }}
        """)


# =====================================================================
# PANNEAU DE PARAMÈTRES & CUSTOMISATION
# =====================================================================
class CustomizationPanel(QFrame):
    """Panneau complet de personnalisation de NovaShell Big Picture."""

    settings_changed = pyqtSignal(dict)
    wallpaper_requested = pyqtSignal()
    relaunch_setup_requested = pyqtSignal()
    open_updates_requested = pyqtSignal()

    def __init__(self, config: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.config = config
        self.setObjectName("CustomizationPanel")
        self.setFixedSize(680, 620)
        self.drag_pos: QPoint | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("PARAMÈTRES & CUSTOMISATION NOVA OS")
        title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        btn_close = QPushButton("×")
        btn_close.setFixedSize(32, 28)
        btn_close.clicked.connect(self.hide)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        form = QVBoxLayout(body)
        form.setSpacing(12)

        row_user = QHBoxLayout()
        row_user.addWidget(QLabel("Nom du profil :"))
        self.edit_username = QLineEdit()
        self.edit_username.textChanged.connect(self._emit_changes)
        row_user.addWidget(self.edit_username, 1)
        form.addLayout(row_user)

        row_theme = QHBoxLayout()
        row_theme.addWidget(QLabel("Thème visuel :"))
        self.combo_theme = QComboBox()
        self.combo_theme.addItems(list(THEMES.keys()))
        self.combo_theme.currentTextChanged.connect(self._emit_changes)
        row_theme.addWidget(self.combo_theme, 1)

        btn_accent = QPushButton("Couleur accent...")
        btn_accent.clicked.connect(self._pick_accent_color)
        btn_reset_accent = QPushButton("Reset")
        btn_reset_accent.clicked.connect(self._reset_accent_color)
        row_theme.addWidget(btn_accent)
        row_theme.addWidget(btn_reset_accent)
        form.addLayout(row_theme)

        row_wp = QHBoxLayout()
        btn_wp = QPushButton("Choisir un fond d'écran...")
        btn_wp.clicked.connect(self.wallpaper_requested.emit)
        btn_clear_wp = QPushButton("Retirer fond")
        btn_clear_wp.clicked.connect(self._clear_wallpaper)
        row_wp.addWidget(btn_wp, 1)
        row_wp.addWidget(btn_clear_wp)
        form.addLayout(row_wp)

        row_dim = QHBoxLayout()
        self.lbl_dim = QLabel("Assombrissement fond : 35%")
        self.slider_dim = QSlider(Qt.Orientation.Horizontal)
        self.slider_dim.setRange(0, 85)
        self.slider_dim.valueChanged.connect(self._emit_changes)
        row_dim.addWidget(self.lbl_dim)
        row_dim.addWidget(self.slider_dim, 1)
        form.addLayout(row_dim)

        row_card = QHBoxLayout()
        self.lbl_card_w = QLabel("Taille des tuiles : 176 px")
        self.slider_card_w = QSlider(Qt.Orientation.Horizontal)
        self.slider_card_w.setRange(140, 240)
        self.slider_card_w.valueChanged.connect(self._emit_changes)
        row_card.addWidget(self.lbl_card_w)
        row_card.addWidget(self.slider_card_w, 1)
        form.addLayout(row_card)

        row_rad = QHBoxLayout()
        self.lbl_radius = QLabel("Arrondi des cartes : 12 px")
        self.slider_radius = QSlider(Qt.Orientation.Horizontal)
        self.slider_radius.setRange(0, 26)
        self.slider_radius.valueChanged.connect(self._emit_changes)
        row_rad.addWidget(self.lbl_radius)
        row_rad.addWidget(self.slider_radius, 1)
        form.addLayout(row_rad)

        row_city = QHBoxLayout()
        row_city.addWidget(QLabel("Ville météo :"))
        self.edit_city = QLineEdit()
        self.edit_city.editingFinished.connect(self._emit_changes)
        row_city.addWidget(self.edit_city, 1)
        form.addLayout(row_city)

        self.chk_nova_desk = QCheckBox("Utiliser le bureau isolé ~/novashell~desktop")
        self.chk_nova_desk.toggled.connect(self._emit_changes)
        form.addWidget(self.chk_nova_desk)

        self.chk_hide_tb = QCheckBox("Masquer la barre des tâches native de Windows")
        self.chk_hide_tb.toggled.connect(self._emit_changes)
        form.addWidget(self.chk_hide_tb)

        self.chk_auto_updates = QCheckBox("Vérifier automatiquement les mises à jour au démarrage")
        self.chk_auto_updates.toggled.connect(self._emit_changes)
        form.addWidget(self.chk_auto_updates)

        self.chk_rumble = QCheckBox("Activer les vibrations de la manette")
        self.chk_rumble.toggled.connect(self._emit_changes)
        form.addWidget(self.chk_rumble)

        self.chk_weather = QCheckBox("Afficher la météo dans l'en-tête")
        self.chk_weather.toggled.connect(self._emit_changes)
        form.addWidget(self.chk_weather)

        self.chk_seconds = QCheckBox("Afficher les secondes sur l'horloge")
        self.chk_seconds.toggled.connect(self._emit_changes)
        form.addWidget(self.chk_seconds)

        form.addStretch()
        scroll.setWidget(body)
        layout.addWidget(scroll, 1)

        footer = QHBoxLayout()
        btn_setup = QPushButton("Relancer l'assistant Setup")
        btn_setup.clicked.connect(self.relaunch_setup_requested.emit)
        btn_updates = QPushButton(f"Mises à jour (v{NOVA_OS_VERSION})")
        btn_updates.clicked.connect(self.open_updates_requested.emit)
        btn_done = QPushButton("Fermer")
        btn_done.clicked.connect(self.hide)
        footer.addWidget(btn_setup)
        footer.addWidget(btn_updates)
        footer.addStretch()
        footer.addWidget(btn_done)
        layout.addLayout(footer)

        self.sync_from_config()

    def sync_from_config(self) -> None:
        widgets = [
            self.edit_username,
            self.combo_theme,
            self.slider_dim,
            self.slider_card_w,
            self.slider_radius,
            self.edit_city,
            self.chk_nova_desk,
            self.chk_hide_tb,
            self.chk_auto_updates,
            self.chk_rumble,
            self.chk_weather,
            self.chk_seconds,
        ]
        for w in widgets:
            w.blockSignals(True)

        self.edit_username.setText(self.config.get("username", "Joueur"))
        self.combo_theme.setCurrentText(self.config.get("theme", "Steam Big Picture"))
        dim = int(self.config.get("wallpaper_dim", 35))
        self.slider_dim.setValue(dim)
        self.lbl_dim.setText(f"Assombrissement fond : {dim}%")

        cw = int(self.config.get("card_width", 176))
        self.slider_card_w.setValue(cw)
        self.lbl_card_w.setText(f"Taille des tuiles : {cw} px")

        rad = int(self.config.get("card_radius", 12))
        self.slider_radius.setValue(rad)
        self.lbl_radius.setText(f"Arrondi des cartes : {rad} px")

        self.edit_city.setText(self.config.get("city", "Toulon"))
        self.chk_nova_desk.setChecked(bool(self.config.get("use_nova_desktop", True)))
        self.chk_hide_tb.setChecked(bool(self.config.get("hide_win_taskbar", True)))
        self.chk_auto_updates.setChecked(bool(self.config.get("auto_check_updates", True)))
        self.chk_rumble.setChecked(bool(self.config.get("rumble_enabled", True)))
        self.chk_weather.setChecked(bool(self.config.get("show_weather", True)))
        self.chk_seconds.setChecked(bool(self.config.get("clock_seconds", False)))

        for w in widgets:
            w.blockSignals(False)

    def _emit_changes(self) -> None:
        dim = self.slider_dim.value()
        cw = self.slider_card_w.value()
        rad = self.slider_radius.value()
        self.lbl_dim.setText(f"Assombrissement fond : {dim}%")
        self.lbl_card_w.setText(f"Taille des tuiles : {cw} px")
        self.lbl_radius.setText(f"Arrondi des cartes : {rad} px")

        updated = {
            "username": self.edit_username.text().strip() or "Joueur",
            "theme": self.combo_theme.currentText(),
            "wallpaper_dim": dim,
            "card_width": cw,
            "card_radius": rad,
            "city": self.edit_city.text().strip() or "Toulon",
            "use_nova_desktop": self.chk_nova_desk.isChecked(),
            "hide_win_taskbar": self.chk_hide_tb.isChecked(),
            "auto_check_updates": self.chk_auto_updates.isChecked(),
            "rumble_enabled": self.chk_rumble.isChecked(),
            "show_weather": self.chk_weather.isChecked(),
            "clock_seconds": self.chk_seconds.isChecked(),
        }
        self.settings_changed.emit(updated)

    def _pick_accent_color(self) -> None:
        color = QColorDialog.getColor(QColor("#1a9fff"), self, "Choisir une couleur d'accent")
        if color.isValid():
            self.settings_changed.emit({"custom_accent": color.name()})

    def _reset_accent_color(self) -> None:
        self.settings_changed.emit({"custom_accent": ""})

    def _clear_wallpaper(self) -> None:
        self.settings_changed.emit({"wallpaper": ""})

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #CustomizationPanel {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 16px;
            }}
            QLabel, QCheckBox {{ color: {theme['text']}; background: transparent; }}
            QLineEdit, QComboBox {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 6px 10px;
            }}
            QPushButton {{
                background-color: {theme['card_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 7px 14px;
                font-weight: 600;
            }}
            QPushButton:hover {{ border-color: {theme['accent']}; }}
        """)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() < 45:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event) -> None:
        if self.drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

    def mouseReleaseEvent(self, event) -> None:
        self.drag_pos = None


# =====================================================================
# ASSISTANT GEMINI IA INTÉGRÉ
# =====================================================================
class GeminiAgentPanel(QFrame):
    """Panneau latéral d'assistant IA Gemini capable d'exécuter des actions OS."""

    action_triggered = pyqtSignal(str, str)
    response_ready = pyqtSignal(str)

    def __init__(self, config: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.config = config
        self.setObjectName("GeminiAgentPanel")
        self.setFixedSize(410, 560)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()
        self.title_lbl = QLabel("✦ ASSISTANT GEMINI")
        self.title_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        btn_close = QPushButton("×")
        btn_close.setFixedSize(30, 26)
        btn_close.clicked.connect(self.hide)
        header.addWidget(self.title_lbl)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        cfg_row = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.addItems(DEFAULT_GEMINI_MODELS)
        self.model_combo.setCurrentText(self.config.get("gemini_model", "gemini-3.5-flash-lite"))
        self.model_combo.currentTextChanged.connect(self._on_model_changed)

        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.setPlaceholderText("Clé API Gemini...")
        self.api_key_input.setText(self.config.get("gemini_api_key", ""))
        self.api_key_input.textChanged.connect(self._on_key_changed)

        cfg_row.addWidget(self.model_combo)
        cfg_row.addWidget(self.api_key_input, 1)
        layout.addLayout(cfg_row)

        self.chat_view = QTextEdit()
        self.chat_view.setReadOnly(True)
        self.chat_view.setPlainText(
            "Bonjour ! Je peux répondre à vos questions ou piloter NovaOS "
            "(ex: « Ouvre Konsole », « Mets le thème Cyberpunk Neon », « Mets le volume à 40 »)."
        )
        layout.addWidget(self.chat_view, 1)

        input_row = QHBoxLayout()
        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText("Demandez quelque chose à Gemini...")
        self.prompt_input.returnPressed.connect(self._send_prompt)
        btn_send = QPushButton("Envoyer")
        btn_send.clicked.connect(self._send_prompt)
        input_row.addWidget(self.prompt_input, 1)
        input_row.addWidget(btn_send)
        layout.addLayout(input_row)

        self.response_ready.connect(self._on_ai_reply)

    def update_model_label(self) -> None:
        mdl = self.config.get("gemini_model", "gemini-3.5-flash-lite")
        self.model_combo.blockSignals(True)
        self.model_combo.setCurrentText(mdl)
        self.model_combo.blockSignals(False)

    def _on_model_changed(self, mdl: str) -> None:
        self.config["gemini_model"] = mdl

    def _on_key_changed(self, key: str) -> None:
        self.config["gemini_api_key"] = key.strip()

    def _send_prompt(self) -> None:
        prompt = self.prompt_input.text().strip()
        if not prompt:
            return
        self.prompt_input.clear()
        self.chat_view.append(f"\nVous : {prompt}")

        api_key = self.config.get("gemini_api_key", "").strip()
        model = self.config.get("gemini_model", "gemini-3.5-flash-lite")

        if not api_key:
            self._handle_local_fallback(prompt)
            return

        def _call_api() -> None:
            sys_prompt = (
                "Tu es l'assistant intégré de NovaOS Big Picture sous Windows. "
                "Réponds en français de façon concise. Si l'utilisateur demande une action système, "
                "ajoute une balise parmi : [ACTION:OPEN_EXPLORER|], [ACTION:OPEN_KONSOLE|commande], "
                "[ACTION:CREATE_FOLDER|nom], [ACTION:SET_THEME|nom_theme], [ACTION:SET_VOLUME|0-100], "
                "[ACTION:OPEN_SETTINGS|]."
            )
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
            )
            payload = json.dumps({
                "contents": [
                    {"parts": [{"text": f"{sys_prompt}\n\nUtilisateur : {prompt}"}]}
                ]
            }).encode("utf-8")
            req = urllib.request.Request(
                url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                text = "".join(p.get("text", "") for p in parts).strip()
                self.response_ready.emit(text or "Aucune réponse reçue.")
            except Exception as exc:
                self.response_ready.emit(f"Erreur API Gemini : {exc}")

        threading.Thread(target=_call_api, daemon=True).start()

    def _handle_local_fallback(self, prompt: str) -> None:
        low = prompt.lower()
        if "konsole" in low or "terminal" in low:
            self._on_ai_reply("Ouverture de Nova Konsole. [ACTION:OPEN_KONSOLE|]")
        elif "explorateur" in low or "fichier" in low:
            self._on_ai_reply("Ouverture de l'explorateur de fichiers. [ACTION:OPEN_EXPLORER|]")
        elif "paramètre" in low or "setting" in low:
            self._on_ai_reply("Ouverture des paramètres. [ACTION:OPEN_SETTINGS|]")
        else:
            self.chat_view.append(
                "\nGemini : Renseignez votre clé API Gemini ci-dessus pour activer l'IA complète."
            )

    def _on_ai_reply(self, reply: str) -> None:
        matches = re.findall(r"\[ACTION:([A-Z_]+)\|([^\]]*)\]", reply)
        clean_reply = re.sub(r"\[ACTION:[A-Z_]+\|[^\]]*\]", "", reply).strip()
        if clean_reply:
            self.chat_view.append(f"\nGemini : {clean_reply}")
        for act, arg in matches:
            self.action_triggered.emit(act, arg)

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #GeminiAgentPanel {{
                background-color: {theme['panel_bg']};
                border: 2px solid {theme['accent']};
                border-radius: 14px;
            }}
            QLabel {{ color: {theme['text']}; background: transparent; }}
            QTextEdit, QLineEdit, QComboBox {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 8px;
                padding: 6px 10px;
                font-size: 12px;
            }}
            QPushButton {{
                background-color: {theme['accent_soft']};
                color: {theme['text']};
                border: 1px solid {theme['accent']};
                border-radius: 8px;
                padding: 6px 12px;
                font-weight: bold;
            }}
        """)


# =====================================================================
# ASSISTANT SETUP PLEIN ÉCRAN (PREMIER LANCEMENT)
# =====================================================================
class FullscreenSetupWizard(QFrame):
    """Assistant de configuration initiale en plein écran."""

    setup_finished = pyqtSignal(dict, list)

    def __init__(self, config: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.config = config
        self.setObjectName("FullscreenSetupWizard")
        self.scanner: AppScannerWorker | None = None
        self.icon_provider = QFileIconProvider()

        root = QVBoxLayout(self)
        root.setContentsMargins(80, 50, 80, 50)
        root.setSpacing(18)

        title = QLabel("BIENVENUE DANS NOVA OS — BIG PICTURE")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        root.addWidget(title)

        self.gamepad_status_lbl = QLabel("Manette : En attente de détection...")
        self.gamepad_status_lbl.setStyleSheet("font-size: 13px; opacity: 0.85;")
        root.addWidget(self.gamepad_status_lbl)

        self.stack = QStackedWidget()
        root.addWidget(self.stack, 1)

        step1 = QWidget()
        s1_l = QVBoxLayout(step1)
        s1_l.setSpacing(14)
        s1_l.addWidget(QLabel("Étape 1 / 2 — Personnalisation de votre profil"))
        self.edit_user = QLineEdit(self.config.get("username", "Joueur"))
        self.edit_user.setFixedHeight(42)
        s1_l.addWidget(QLabel("Nom d'utilisateur :"))
        s1_l.addWidget(self.edit_user)

        self.combo_theme = QComboBox()
        self.combo_theme.setFixedHeight(42)
        self.combo_theme.addItems(list(THEMES.keys()))
        self.combo_theme.setCurrentText(self.config.get("theme", "Steam Big Picture"))
        s1_l.addWidget(QLabel("Thème d'interface :"))
        s1_l.addWidget(self.combo_theme)

        self.chk_hide_tb = QCheckBox("Masquer la barre des tâches Windows en mode console")
        self.chk_hide_tb.setChecked(bool(self.config.get("hide_win_taskbar", True)))
        s1_l.addWidget(self.chk_hide_tb)
        s1_l.addStretch()
        self.stack.addWidget(step1)

        step2 = QWidget()
        s2_l = QVBoxLayout(step2)
        s2_l.setSpacing(10)
        s2_l.addWidget(QLabel("Étape 2 / 2 — Sélectionnez les applications à épingler sur NovaDesktop"))
        self.apps_list = QListWidget()
        s2_l.addWidget(self.apps_list, 1)
        self.stack.addWidget(step2)

        nav = QHBoxLayout()
        self.btn_prev = QPushButton("← Précédent")
        self.btn_prev.setFixedHeight(42)
        self.btn_prev.clicked.connect(self._prev_step)

        self.btn_next = QPushButton("Suivant →")
        self.btn_next.setFixedHeight(42)
        self.btn_next.clicked.connect(self._next_step)

        nav.addWidget(self.btn_prev)
        nav.addStretch()
        nav.addWidget(self.btn_next)
        root.addLayout(nav)

    def start_app_scan(self) -> None:
        stop_thread_safely(self.scanner, 300)
        self.apps_list.clear()
        self.scanner = AppScannerWorker()
        self.scanner.apps_scanned.connect(self._populate_apps)
        self.scanner.start()

    def _populate_apps(self, apps: list[tuple[str, str]]) -> None:
        self.apps_list.clear()
        for name, path in apps[:80]:
            item = QListWidgetItem(name)
            item.setIcon(get_rich_file_icon(path, self.icon_provider))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, path)
            self.apps_list.addItem(item)

    def _go_to_step(self, step: int) -> None:
        self.stack.setCurrentIndex(step)
        self.btn_prev.setEnabled(step > 0)
        self.btn_next.setText("Terminer et lancer NovaOS" if step == 1 else "Suivant →")

    def _prev_step(self) -> None:
        idx = self.stack.currentIndex()
        if idx > 0:
            self._go_to_step(idx - 1)

    def _next_step(self) -> None:
        idx = self.stack.currentIndex()
        if idx == 0:
            self._go_to_step(1)
        else:
            selected_paths: list[str] = []
            for i in range(self.apps_list.count()):
                it = self.apps_list.item(i)
                if it and it.checkState() == Qt.CheckState.Checked:
                    selected_paths.append(it.data(Qt.ItemDataRole.UserRole))

            new_cfg = {
                "setup_completed": True,
                "username": self.edit_user.text().strip() or "Joueur",
                "theme": self.combo_theme.currentText(),
                "hide_win_taskbar": self.chk_hide_tb.isChecked(),
            }
            self.hide()
            self.setup_finished.emit(new_cfg, selected_paths)

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #FullscreenSetupWizard {{
                background-color: {theme['grad_1']};
            }}
            QLabel, QCheckBox {{ color: {theme['text']}; background: transparent; font-size: 14px; }}
            QLineEdit, QComboBox, QListWidget {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 14px;
            }}
            QPushButton {{
                background-color: {theme['accent_soft']};
                color: {theme['text']};
                border: 2px solid {theme['accent']};
                border-radius: 10px;
                padding: 8px 22px;
                font-size: 14px;
                font-weight: bold;
            }}
        """)


# =====================================================================
# BARRE SUPÉRIEURE BIG PICTURE
# =====================================================================
class BigPictureTopBar(QFrame):
    menu_clicked = pyqtSignal()
    search_changed = pyqtSignal(str)
    tab_selected = pyqtSignal(str)
    explorer_clicked = pyqtSignal()
    konsole_clicked = pyqtSignal()
    palette_clicked = pyqtSignal()
    gemini_clicked = pyqtSignal()
    qam_clicked = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("BigPictureTopBar")
        self.setFixedHeight(64)
        self.active_tab = "home"
        self.tab_buttons: dict[str, QPushButton] = {}

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(10)

        self.btn_menu = QPushButton("≡  NOVA")
        self.btn_menu.setObjectName("SteamMenuBtn")
        self.btn_menu.setFixedHeight(40)
        self.btn_menu.clicked.connect(self.menu_clicked.emit)
        layout.addWidget(self.btn_menu)

        for key, label in [
            ("home", "Accueil"),
            ("desktop", "NovaDesktop"),
            ("apps", "Applications"),
        ]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setFixedHeight(38)
            btn.clicked.connect(lambda _c, k=key: self.set_active_tab(k, emit=True))
            layout.addWidget(btn)
            self.tab_buttons[key] = btn

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher un fichier, jeu ou application...")
        self.search_input.setFixedWidth(260)
        self.search_input.setFixedHeight(38)
        self.search_input.textChanged.connect(self.search_changed.emit)
        layout.addWidget(self.search_input)

        layout.addStretch()

        self.btn_explorer = QPushButton("Fichiers")
        self.btn_explorer.setFixedHeight(38)
        self.btn_explorer.clicked.connect(self.explorer_clicked.emit)

        self.btn_konsole = QPushButton(">_ Konsole")
        self.btn_konsole.setFixedHeight(38)
        self.btn_konsole.clicked.connect(self.konsole_clicked.emit)

        self.btn_palette = QPushButton("⌘ Actions")
        self.btn_palette.setFixedHeight(38)
        self.btn_palette.clicked.connect(self.palette_clicked.emit)

        self.btn_gemini = QPushButton("✦ Gemini")
        self.btn_gemini.setObjectName("GeminiHeaderBtn")
        self.btn_gemini.setFixedHeight(38)
        self.btn_gemini.clicked.connect(self.gemini_clicked.emit)

        self.weather_lbl = QLabel("")
        self.weather_lbl.setStyleSheet("font-size: 12px; font-weight: 600; padding: 0 4px;")

        self.gamepad_badge = QLabel("Manette : Off")
        self.stats_lbl = QLabel("CPU --% • RAM --%")
        self.stats_lbl.setStyleSheet("font-size: 11px; padding: 0 4px;")

        self.user_badge = QLabel("JOUEUR")
        self.user_badge.setFixedHeight(36)
        self.user_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.clock_lbl = QLabel("00:00")
        self.clock_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))

        self.btn_qam = QPushButton("•••")
        self.btn_qam.setToolTip("Accès rapide")
        self.btn_qam.setFixedSize(44, 38)
        self.btn_qam.clicked.connect(self.qam_clicked.emit)

        layout.addWidget(self.btn_explorer)
        layout.addWidget(self.btn_konsole)
        layout.addWidget(self.btn_palette)
        layout.addWidget(self.btn_gemini)
        layout.addWidget(self.weather_lbl)
        layout.addWidget(self.gamepad_badge)
        layout.addWidget(self.stats_lbl)
        layout.addWidget(self.user_badge)
        layout.addWidget(self.clock_lbl)
        layout.addWidget(self.btn_qam)

        self.set_active_tab("home", emit=False)

    def set_active_tab(self, key: str, emit: bool = False) -> None:
        self.active_tab = key
        for k, btn in self.tab_buttons.items():
            btn.blockSignals(True)
            btn.setChecked(k == key)
            btn.blockSignals(False)
        if emit:
            self.tab_selected.emit(key)

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #BigPictureTopBar {{
                background-color: rgba(14, 20, 27, 0.78);
                border-bottom: 1px solid {theme['border']};
            }}
            QLabel {{
                color: {theme['text']};
                background: transparent;
                border: none;
            }}
            QLineEdit {{
                background-color: {theme['input_bg']};
                color: {theme['text']};
                border: 1px solid {theme['border']};
                border-radius: 18px;
                padding: 4px 14px;
                font-size: 12px;
            }}
            QLineEdit:focus {{
                border: 1px solid {theme['accent']};
            }}
            QPushButton {{
                background-color: transparent;
                color: {theme['text_muted']};
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 5px 10px;
                font-size: 12px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                color: {theme['text']};
                background-color: rgba(255, 255, 255, 0.08);
            }}
            QPushButton:checked {{
                color: {theme['text']};
                background-color: {theme['card_bg']};
                border-bottom: 2px solid {theme['accent']};
            }}
            QPushButton#SteamMenuBtn, QPushButton#GeminiHeaderBtn {{
                background-color: {theme['accent_soft']};
                color: {theme['text']};
                border: 1px solid {theme['accent']};
            }}
        """)
        self.user_badge.setStyleSheet(
            f"background-color: {theme['card_bg']}; color: {theme['accent']}; "
            f"border: 1px solid {theme['accent']}; border-radius: 8px; "
            "padding: 0 10px; font-size: 11px; font-weight: 800;"
        )


# =====================================================================
# BARRE INFÉRIEURE DE GLYPHES MANETTE
# =====================================================================
class BigPictureFooterBar(QFrame):
    action_clicked = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("BigPictureFooter")
        self.setFixedHeight(48)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 6, 24, 6)
        layout.setSpacing(12)

        self.hint_lbl = QLabel(f"NOVA OS  •  {get_jit_status_label().upper()}")
        self.hint_lbl.setStyleSheet("font-size: 11px; font-weight: 800; letter-spacing: 0.8px; opacity: 0.75;")
        layout.addWidget(self.hint_lbl)
        layout.addStretch()

        glyphs = [
            ("confirm", "A", "Lancer / Ouvrir"),
            ("back", "B", "Retour"),
            ("explorer", "X", "Explorateur"),
            ("konsole", ">_", "Konsole"),
            ("gemini", "Y", "Gemini IA"),
            ("tab_next", "RB", "Onglet"),
            ("menu", "WIN", "Menu Nova"),
            ("qam", "•••", "Rapide"),
        ]
        for action_key, badge, desc in glyphs:
            btn = QPushButton(f"({badge})  {desc}")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _c, k=action_key: self.action_clicked.emit(k))
            layout.addWidget(btn)

    def apply_theme(self, theme: dict) -> None:
        self.setStyleSheet(f"""
            #BigPictureFooter {{
                background-color: rgba(14, 20, 27, 0.88);
                border-top: 1px solid {theme['border']};
            }}
            QLabel {{ color: {theme['text_muted']}; background: transparent; border: none; }}
            QPushButton {{
                background-color: transparent;
                color: {theme['text']};
                border: none;
                border-radius: 6px;
                padding: 4px 9px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {theme['accent_soft']};
                color: {theme['accent']};
            }}
        """)


# =====================================================================
# SHELL PRINCIPAL NOVA OS (STEAM BIG PICTURE)
# =====================================================================
class NovaDesktopShell(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("NovaShell Big Picture")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)

        ensure_novashell_desktop()
        self.icon_provider = QFileIconProvider()
        self.cards: list[BigPictureTileCard] = []
        self.selected_idx = 0
        self.active_category_filter = "all"
        self.filter_pills: dict[str, QPushButton] = {}

        self.wallpaper_pixmap: QPixmap | None = None
        self._cached_wp_key: tuple | None = None
        self._cached_wp_rendered: QPixmap | None = None
        self._cached_grad_key: tuple | None = None
        self._cached_grad_rendered: QPixmap | None = None

        self.weather_worker: WeatherFetchWorker | None = None
        self.app_scanner: AppScannerWorker | None = None
        self.global_search_worker: GlobalFileSearchWorker | None = None
        self.installed_apps_cache: list[tuple[str, str]] = []
        self.global_search_files: list[str] = []
        self.is_first_launch = not CONFIG_FILE.exists()
        self._drawer_anims: dict[QWidget, QPropertyAnimation] = {}
        self._bar_anims: dict[Any, QPropertyAnimation] = {}
        self._pop_anims: dict[QWidget, QAbstractAnimation] = {}
        self.desktop_mode = False
        self._applied_sel = -1
        self.setAcceptDrops(True)

        self.config: dict = {
            "setup_completed": False,
            "use_nova_desktop": True,
            "hide_win_taskbar": True,
            "taskbar_hidden": False,
            "jit_enabled": True,
            "auto_check_updates": True,
            "update_url": "",
            "username": os.environ.get("USERNAME", "Joueur"),
            "wallpaper": "",
            "wallpaper_dim": 35,
            "theme": "Steam Big Picture",
            "custom_accent": "",
            "card_width": 176,
            "card_radius": 12,
            "mouse_speed": 18,
            "clock_seconds": False,
            "show_weather": True,
            "city": "Toulon",
            "gemini_api_key": "",
            "gemini_model": "gemini-3.5-flash-lite",
            "favorites": [],
            "launch_stats": {},
            "recent": [],
            "taskbar_pinned": True,
            "rumble_enabled": True,
        }

        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self._flush_config)

        self.search_debounce = QTimer(self)
        self.search_debounce.setSingleShot(True)
        self.search_debounce.timeout.connect(self._trigger_live_search)

        self.rebuild_timer = QTimer(self)
        self.rebuild_timer.setSingleShot(True)
        self.rebuild_timer.timeout.connect(self.rebuild_library_view)

        self.hw = SystemHardwareController()
        self._load_config()
        self._init_ui()
        self._init_gamepad()
        self._init_desktop_watcher()
        self._apply_all_settings(self.config, rebuild_cards=True)
        self._start_background_app_index()

        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self._update_clock)
        self.clock_timer.start(1000)
        self._update_clock()

        self.monitor_worker = SystemMonitorWorker(self)
        self.monitor_worker.telemetry_updated.connect(self._on_telemetry_updated)
        self.monitor_worker.start()

        self.taskbar_refresh_timer = QTimer(self)
        self.taskbar_refresh_timer.timeout.connect(self._refresh_integrated_taskbar)
        self.taskbar_refresh_timer.start(2000)
        self._refresh_integrated_taskbar()

        self._last_fg_hwnd: int = 0
        self.fg_watch_timer = QTimer(self)
        self.fg_watch_timer.timeout.connect(self._check_foreground_window_change)
        self.fg_watch_timer.start(240)

        self.win_kb_hook = WindowsLowLevelKeyboardHook(self)
        self.win_kb_hook.win_menu_triggered.connect(self._on_win_key_pressed)
        self.win_kb_hook.win_shortcut_triggered.connect(self._on_win_shortcut_pressed)
        self.win_kb_hook.alt_tab_triggered.connect(self.trigger_alt_tab)
        self.win_kb_hook.alt_released.connect(self._on_hook_alt_released)
        self.win_kb_hook.start()

        app = QApplication.instance()
        if app:
            app.installEventFilter(self)

        QTimer.singleShot(4500, self._auto_check_updates_on_startup)

    @property
    def active_desktop_dir(self) -> str:
        if self.config.get("use_nova_desktop", True):
            return str(ensure_novashell_desktop())
        win_desk = Path.home() / "Desktop"
        return str(win_desk if win_desk.exists() else Path.home())

    def _init_desktop_watcher(self) -> None:
        self.desktop_watcher = QFileSystemWatcher(self)
        self.desktop_watcher.addPath(self.active_desktop_dir)
        self.desktop_watcher.directoryChanged.connect(lambda _p: self.schedule_rebuild(250))

    def _sync_watched_desktop_dir(self) -> None:
        if not hasattr(self, "desktop_watcher"):
            return
        watched = self.desktop_watcher.directories()
        target = self.active_desktop_dir
        if watched != [target]:
            if watched:
                self.desktop_watcher.removePaths(watched)
            if os.path.isdir(target):
                self.desktop_watcher.addPath(target)

    def _animate_slide(self, widget: QWidget, start_rect: QRect, end_rect: QRect) -> None:
        prev_anim = self._drawer_anims.pop(widget, None)
        if prev_anim is not None:
            prev_anim.stop()
            prev_anim.deleteLater()

        widget.setGeometry(start_rect)
        widget.show()
        widget.raise_()
        anim = QPropertyAnimation(widget, b"geometry", self)
        anim.setDuration(250)
        anim.setStartValue(start_rect)
        anim.setEndValue(end_rect)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(lambda w=widget: self._drawer_anims.pop(w, None))
        self._drawer_anims[widget] = anim
        anim.start()

    def _animate_pop_in(self, widget: QWidget, target_rect: QRect | None = None, offset_y: int = 20) -> None:
        """Anime l'apparition d'une fenêtre ou palette avec glissement doux + fondu."""
        prev = self._pop_anims.pop(widget, None)
        if prev is not None:
            prev.stop()
            prev.deleteLater()

        if target_rect is not None:
            widget.setGeometry(target_rect)
        end_rect = widget.geometry()
        start_rect = QRect(end_rect.x(), end_rect.y() + offset_y, end_rect.width(), end_rect.height())

        eff = widget.graphicsEffect()
        if not isinstance(eff, QGraphicsOpacityEffect):
            eff = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(eff)
        eff.setOpacity(0.0)

        widget.setGeometry(start_rect)
        widget.show()
        widget.raise_()

        group = QParallelAnimationGroup(self)

        pos_anim = QPropertyAnimation(widget, b"geometry", group)
        pos_anim.setDuration(240)
        pos_anim.setStartValue(start_rect)
        pos_anim.setEndValue(end_rect)
        pos_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        op_anim = QPropertyAnimation(eff, b"opacity", group)
        op_anim.setDuration(210)
        op_anim.setStartValue(0.0)
        op_anim.setEndValue(1.0)
        op_anim.setEasingCurve(QEasingCurve.Type.OutQuad)

        def _cleanup() -> None:
            self._pop_anims.pop(widget, None)
            if widget.graphicsEffect() is eff:
                widget.setGraphicsEffect(None)

        group.finished.connect(_cleanup)
        self._pop_anims[widget] = group
        group.start()

    def _smooth_scroll_to(self, axis: str, target_val: int, duration_ms: int = 220) -> None:
        sb = (
            self.scroll_area.horizontalScrollBar()
            if axis == "h"
            else self.scroll_area.verticalScrollBar()
        )
        target_val = max(sb.minimum(), min(sb.maximum(), int(target_val)))
        if sb.value() == target_val:
            return
        prev = self._bar_anims.pop(sb, None)
        if prev is not None:
            prev.stop()
            prev.deleteLater()
        anim = QPropertyAnimation(sb, b"value", self)
        anim.setDuration(duration_ms)
        anim.setStartValue(sb.value())
        anim.setEndValue(target_val)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(lambda b=sb: self._bar_anims.pop(b, None))
        self._bar_anims[sb] = anim
        anim.start()

    def schedule_rebuild(self, delay_ms: int = 120) -> None:
        self.rebuild_timer.start(delay_ms)

    def _start_background_app_index(self) -> None:
        stop_thread_safely(self.app_scanner, 300)
        self.app_scanner = AppScannerWorker()
        self.app_scanner.apps_scanned.connect(self._on_apps_indexed)
        self.app_scanner.start()

    def _on_apps_indexed(self, apps: list[tuple[str, str]]) -> None:
        self.installed_apps_cache = apps
        if self.top_bar.active_tab == "apps" or self.top_bar.search_input.text().strip():
            self.schedule_rebuild(60)

    def _load_config(self) -> None:
        if CONFIG_FILE.exists():
            try:
                saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                self.config.update(saved)
            except Exception:
                pass

    def _save_config(self) -> None:
        self.save_timer.start(350)

    def _flush_config(self) -> None:
        try:
            CONFIG_FILE.write_text(
                json.dumps(self.config, indent=2, ensure_ascii=False), encoding="utf-8"
            )
        except Exception:
            pass

    def _get_effective_theme(self) -> dict[str, str]:
        base = dict(THEMES.get(self.config.get("theme", "Steam Big Picture"), THEMES["Steam Big Picture"]))
        custom_acc = self.config.get("custom_accent", "").strip()
        if custom_acc:
            c = QColor(custom_acc)
            if c.isValid():
                base["accent"] = c.name()
                base["accent_soft"] = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.26)"
        return base

    def _init_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.top_bar = BigPictureTopBar(self)
        self.top_bar.menu_clicked.connect(self.toggle_left_drawer)
        self.top_bar.search_changed.connect(lambda _t: self.search_debounce.start(180))
        self.top_bar.tab_selected.connect(self._on_tab_changed)
        self.top_bar.explorer_clicked.connect(lambda: self.toggle_explorer())
        self.top_bar.konsole_clicked.connect(lambda: self.toggle_konsole())
        self.top_bar.palette_clicked.connect(self.toggle_command_palette)
        self.top_bar.gemini_clicked.connect(self.toggle_gemini_panel)
        self.top_bar.qam_clicked.connect(self.toggle_qam_drawer)
        root_layout.addWidget(self.top_bar)

        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("background: transparent;")

        self.content_container = QWidget()
        self.content_container.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(self.content_container)
        self.content_layout.setContentsMargins(34, 22, 34, 24)
        self.content_layout.setSpacing(16)
        self.scroll_area.setWidget(self.content_container)
        root_layout.addWidget(self.scroll_area, 1)

        self.footer_bar = BigPictureFooterBar(self)
        self.footer_bar.action_clicked.connect(self._on_footer_action)
        root_layout.addWidget(self.footer_bar)

        self.taskbar_dock = NovaTaskbar()
        self.taskbar_dock.window_chosen.connect(self._on_taskbar_window_selected)
        self.taskbar_dock.window_closed.connect(self._on_alt_tab_window_closed)
        self.taskbar_dock.nova_home_requested.connect(self._on_taskbar_nova_home)
        self.taskbar_dock.alt_tab_requested.connect(lambda: self.trigger_alt_tab(1))
        self.taskbar_dock.tool_triggered.connect(self._on_taskbar_tool_triggered)
        self.taskbar_dock.pin_toggled.connect(self._on_taskbar_pin_toggled)
        self.taskbar_dock.hide_bar_toggled.connect(self._on_taskbar_hide_toggled)
        self.taskbar_dock.refresh_requested.connect(self._refresh_integrated_taskbar)

        self.explorer_win = FileExplorerWindow(self.active_desktop_dir, self)
        self.explorer_win.closed.connect(self._on_explorer_closed)
        self.explorer_win.desktop_changed.connect(self.rebuild_library_view)
        self.explorer_win.open_in_konsole_requested.connect(self._open_konsole_in_dir)
        self.explorer_win.hide()

        self.konsole_win = NovaKonsoleWindow(self.active_desktop_dir, self)
        self.konsole_win.hide()

        self.notes_win = QuickNotesWindow(self)
        self.notes_win.hide()

        self.command_palette = CommandPaletteOverlay(self)
        self.command_palette.command_executed.connect(self._on_palette_command)
        self.command_palette.hide()

        self.gemini_panel = GeminiAgentPanel(self.config, self)
        self.gemini_panel.action_triggered.connect(self._execute_ai_action)
        self.gemini_panel.hide()

        self.left_drawer = SteamLeftDrawer(self)
        self.left_drawer.nav_selected.connect(self._on_left_drawer_action)
        self.left_drawer.hide()

        self.qam_drawer = SteamQuickAccessDrawer(self.hw, self)
        self.qam_drawer.open_settings_requested.connect(self.open_settings_panel)
        self.qam_drawer.theme_quick_changed.connect(self._on_quick_theme_change)
        self.qam_drawer.rumble_toggled.connect(self._on_rumble_toggled)
        self.qam_drawer.win_taskbar_toggled.connect(self._on_win_taskbar_toggled)
        self.qam_drawer.nova_taskbar_hidden_toggled.connect(
            lambda hidden: self.taskbar_dock.set_manual_hidden(hidden, emit=True)
        )
        self.qam_drawer.mouse_mode_requested.connect(self._toggle_gamepad_mouse_mode)
        self.qam_drawer.screenshot_requested.connect(self.take_screenshot)
        self.qam_drawer.hide()

        self.settings_panel = CustomizationPanel(self.config, self)
        self.settings_panel.settings_changed.connect(
            lambda upd: self._apply_all_settings(upd, rebuild_cards=True)
        )
        self.settings_panel.wallpaper_requested.connect(self.choose_wallpaper)
        self.settings_panel.relaunch_setup_requested.connect(self.open_setup_wizard)
        self.settings_panel.open_updates_requested.connect(self.open_update_manager)
        self.settings_panel.hide()

        self.update_win = UpdateManagerWindow(self.config, self)
        self.update_win.update_url_changed.connect(lambda _u: self._save_config())
        self.update_win.toast_requested.connect(self.show_toast)
        self.update_win.hide()

        self.alt_tab_overlay = CenterAltTabOverlay()
        self.alt_tab_overlay.window_chosen.connect(self._on_alt_tab_window_selected)
        self.alt_tab_overlay.window_closed.connect(self._on_alt_tab_window_closed)
        self.alt_tab_overlay.hide()

        self.toast = SteamToastBanner(self)
        self.toast.hide()

        self.setup_wizard = FullscreenSetupWizard(self.config, self)
        self.setup_wizard.setup_finished.connect(self._on_setup_completed)
        self.setup_wizard.hide()

    def _init_gamepad(self) -> None:
        self.gamepad = GamepadManager(self)
        self.gamepad.navigate.connect(self.on_gamepad_navigate)
        self.gamepad.page_scroll.connect(self.on_gamepad_page_scroll)
        self.gamepad.confirm_pressed.connect(self.on_gamepad_confirm)
        self.gamepad.back_pressed.connect(self.on_gamepad_back)
        self.gamepad.explorer_pressed.connect(lambda: self.toggle_explorer())
        self.gamepad.gemini_pressed.connect(self.toggle_gemini_panel)
        self.gamepad.menu_pressed.connect(self.toggle_left_drawer)
        self.gamepad.qam_pressed.connect(self.toggle_qam_drawer)
        self.gamepad.search_pressed.connect(self._focus_search_bar)
        self.gamepad.screenshot_pressed.connect(self.take_screenshot)
        self.gamepad.mouse_mode_toggled.connect(self._on_mouse_mode_changed)
        self.gamepad.tab_switch.connect(self._cycle_top_tab)
        self.gamepad.status_changed.connect(self._on_gamepad_status)

    def _on_gamepad_status(self, connected: bool, name: str) -> None:
        short = name if len(name) <= 22 else name[:19] + "..."
        self.top_bar.gamepad_badge.setText(f"Pad : {short}" if connected else "Manette : Off")
        self.qam_drawer.pad_lbl.setText(f"Manette : {short}  •  {get_jit_status_label()}")
        self.setup_wizard.gamepad_status_lbl.setText(
            f"Manette détectée : {name}" if connected else "Manette : Utilisez le clavier ou branchez une manette"
        )
        if connected:
            self.show_toast("Manette connectée", name)

    def _on_mouse_mode_changed(self, active: bool) -> None:
        self.qam_drawer.set_mouse_mode_badge(active)
        self.show_toast(
            "Mode Souris Manette",
            "Activé (Stick Droit = Curseur, RT = Clic gauche)" if active else "Désactivé",
        )

    def _toggle_gamepad_mouse_mode(self) -> None:
        self.gamepad.toggle_mouse_mode()

    def _on_rumble_toggled(self, enabled: bool) -> None:
        self.gamepad.rumble_enabled = enabled
        self.config["rumble_enabled"] = enabled
        self._save_config()

    def _on_win_taskbar_toggled(self, hide_win_tb: bool) -> None:
        self.config["hide_win_taskbar"] = hide_win_tb
        set_windows_taskbar_visible(not hide_win_tb)
        self.settings_panel.sync_from_config()
        self._save_config()
        self.show_toast(
            "Barre Windows",
            "Barre native Windows masquée" if hide_win_tb else "Barre native Windows affichée",
        )

    def _on_taskbar_hide_toggled(self, hidden: bool) -> None:
        self.config["taskbar_hidden"] = hidden
        self.qam_drawer.set_nova_taskbar_badge(hidden)
        self._save_config()
        if hidden:
            self.show_toast(
                "Barre des tâches cachée",
                "Cliquez sur « ▲ Barre des tâches » en bas ou appuyez sur Ctrl+B.",
            )

    def toggle_taskbar_hidden(self) -> None:
        self.taskbar_dock.set_manual_hidden(not self.taskbar_dock.manual_hidden, emit=True)

    def _on_telemetry_updated(self, cpu: float, ram: float) -> None:
        self.top_bar.stats_lbl.setText(f"CPU {cpu:.0f}% • RAM {ram:.0f}%")
        self.qam_drawer.perf_lbl.setText(f"CPU : {cpu:.0f}%   •   RAM : {ram:.0f}%")

    def _update_clock(self) -> None:
        fmt = "HH:mm:ss" if self.config.get("clock_seconds", False) else "HH:mm"
        self.top_bar.clock_lbl.setText(QDateTime.currentDateTime().toString(fmt))

    def _refresh_weather(self) -> None:
        if not self.config.get("show_weather", True):
            self.top_bar.weather_lbl.hide()
            return
        self.top_bar.weather_lbl.show()
        city = self.config.get("city", "Toulon")
        stop_thread_safely(self.weather_worker, 300)
        self.weather_worker = WeatherFetchWorker(city)
        self.weather_worker.weather_ready.connect(self.top_bar.weather_lbl.setText)
        self.weather_worker.start()

    def show_toast(self, title: str, message: str) -> None:
        self.toast.show_toast(title, message)

    # ------------------------------------------------------------------
    # BARRE DES TÂCHES NOVA (TOUJOURS VISIBLE) & ALT+TAB
    # ------------------------------------------------------------------
    def _refresh_integrated_taskbar(self) -> None:
        my_hwnd = int(self.winId())
        tb_hwnd = int(self.taskbar_dock.winId())
        peek_hwnd = int(self.taskbar_dock.peek_handle.winId())
        alt_hwnd = int(self.alt_tab_overlay.winId())
        windows = [
            w for w in enumerate_open_windows(exclude_hwnd=my_hwnd)
            if w["hwnd"] not in (tb_hwnd, peek_hwnd, alt_hwnd)
        ]

        fg = 0
        if sys.platform == "win32" and _user32 is not None:
            try:
                fg = int(_user32.GetForegroundWindow() or 0)
            except Exception:
                fg = 0

        self.taskbar_dock.set_windows(windows, fg, nova_active=(fg == my_hwnd))
        self.taskbar_dock.set_tool_state({
            "explorer": self.explorer_win.isVisible(),
            "konsole": self.konsole_win.isVisible(),
            "notes": self.notes_win.isVisible(),
            "gemini": self.gemini_panel.isVisible(),
        })

    def _check_foreground_window_change(self) -> None:
        """Détecte instantanément un changement de fenêtre active au premier plan."""
        if sys.platform != "win32" or _user32 is None:
            return
        try:
            fg = int(_user32.GetForegroundWindow() or 0)
            if not fg or fg == self._last_fg_hwnd:
                return
            self._last_fg_hwnd = fg

            my_hwnd = int(self.winId())
            tb_hwnd = int(self.taskbar_dock.winId())
            peek_hwnd = int(self.taskbar_dock.peek_handle.winId())
            alt_hwnd = int(self.alt_tab_overlay.winId())
            if fg in (tb_hwnd, peek_hwnd, alt_hwnd):
                return

            if fg == my_hwnd:
                self.taskbar_dock.set_fullscreen_context(False, False, False)
            else:
                on_desk = self.taskbar_dock.is_desktop_window(fg)
                fs = False if on_desk else self.taskbar_dock.is_fullscreen_window(fg)
                self.taskbar_dock.set_fullscreen_context(fs, True, on_desk)
            self.taskbar_dock.request_refresh()
        except Exception:
            pass

    def _on_taskbar_window_selected(self, hwnd: int) -> None:
        if hwnd == int(self.winId()):
            self._return_to_novaos_from_desktop(open_menu=False)
        else:
            focus_native_window(hwnd)
        self.taskbar_dock.request_refresh()

    def _on_taskbar_nova_home(self) -> None:
        self._return_to_novaos_from_desktop(open_menu=False)

    def _on_taskbar_tool_triggered(self, tool_key: str) -> None:
        self._return_to_novaos_from_desktop(open_menu=False)
        if tool_key == "explorer":
            self.toggle_explorer()
        elif tool_key == "konsole":
            self.toggle_konsole()
        elif tool_key == "notes":
            self.toggle_notes_window()
        elif tool_key == "gemini":
            self.toggle_gemini_panel()
        self.taskbar_dock.request_refresh()

    def _on_taskbar_pin_toggled(self, pinned: bool) -> None:
        self.config["taskbar_pinned"] = pinned
        self.taskbar_dock.apply_state(True, not pinned)
        self._save_config()

    def _on_win_key_pressed(self) -> None:
        my_hwnd = int(self.winId())
        is_nova_fg = (
            sys.platform == "win32"
            and _user32 is not None
            and int(_user32.GetForegroundWindow()) == my_hwnd
        )
        if not self.isVisible() or self.isMinimized() or not is_nova_fg or self.desktop_mode:
            self._return_to_novaos_from_desktop(open_menu=True)
        else:
            self.toggle_left_drawer()

    def _on_win_shortcut_pressed(self, key_char: str) -> None:
        self._return_to_novaos_from_desktop(open_menu=False)
        if key_char == "I":
            self.open_settings_panel()
        elif key_char == "E":
            self.toggle_explorer()

    def _on_hook_alt_released(self) -> None:
        if self.alt_tab_overlay.isVisible():
            self.alt_tab_overlay.confirm_selection()

    def _return_to_novaos_from_desktop(self, open_menu: bool = False) -> None:
        self.desktop_mode = False
        self.monitor_worker.paused = False
        if self.config.get("hide_win_taskbar", True):
            set_windows_taskbar_visible(False)
        self.showFullScreen()
        force_bring_to_front(self)
        self.taskbar_dock.apply_state(
            True,
            not self.config.get("taskbar_pinned", True),
            bool(self.config.get("taskbar_hidden", False)),
        )
        if open_menu and not self.left_drawer.isVisible():
            self.toggle_left_drawer()

    def trigger_alt_tab(self, step: int = 1) -> None:
        if self.alt_tab_overlay.isVisible():
            self.alt_tab_overlay.cycle(step)
            return

        my_hwnd = int(self.winId())
        tb_hwnd = int(self.taskbar_dock.winId())
        peek_hwnd = int(self.taskbar_dock.peek_handle.winId())
        alt_hwnd = int(self.alt_tab_overlay.winId())
        windows = [
            w for w in enumerate_open_windows(exclude_hwnd=my_hwnd)
            if w["hwnd"] not in (tb_hwnd, peek_hwnd, alt_hwnd)
        ]

        shell_snap: QPixmap | None = None
        if self.isVisible() and not self.isMinimized():
            shell_snap = self.grab().scaled(
                QSize(192, 104),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

        windows.insert(0, {
            "hwnd": my_hwnd,
            "title": "Nova OS — Big Picture",
            "icon": make_monogram_icon("#1a9fff", "NOVA"),
            "class_name": "NovaDesktopShell",
            "is_pygame": False,
        })

        self.alt_tab_overlay.show_switcher(
            windows,
            step=step,
            shell_snapshot=shell_snap,
            shell_hwnd=my_hwnd,
        )

    def _on_alt_tab_window_selected(self, hwnd: int) -> None:
        if hwnd == int(self.winId()):
            self._return_to_novaos_from_desktop(open_menu=False)
        else:
            focus_native_window(hwnd)
        self.taskbar_dock.request_refresh()

    def _on_alt_tab_window_closed(self, hwnd: int) -> None:
        if hwnd == int(self.winId()):
            return
        close_native_window(hwnd)
        QTimer.singleShot(250, self._refresh_after_window_close)

    def _refresh_after_window_close(self) -> None:
        self.taskbar_dock.request_refresh()
        if self.alt_tab_overlay.isVisible():
            my_hwnd = int(self.winId())
            tb_hwnd = int(self.taskbar_dock.winId())
            peek_hwnd = int(self.taskbar_dock.peek_handle.winId())
            alt_hwnd = int(self.alt_tab_overlay.winId())
            windows = [
                w for w in enumerate_open_windows(exclude_hwnd=my_hwnd)
                if w["hwnd"] not in (tb_hwnd, peek_hwnd, alt_hwnd)
            ]
            shell_snap = self.grab().scaled(
                QSize(192, 104),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            windows.insert(0, {
                "hwnd": my_hwnd,
                "title": "Nova OS — Big Picture",
                "icon": make_monogram_icon("#1a9fff", "NOVA"),
                "class_name": "NovaDesktopShell",
                "is_pygame": False,
            })
            self.alt_tab_overlay.show_switcher(
                windows,
                step=0,
                shell_snapshot=shell_snap,
                shell_hwnd=my_hwnd,
            )

    def enter_windows_desktop_mode(self) -> None:
        """Bascule vers le Bureau Windows ; NovaOS et sa barre des tâches restent actifs."""
        self.left_drawer.hide()
        self.qam_drawer.hide()
        self.alt_tab_overlay.hide()
        self.desktop_mode = True
        self.monitor_worker.paused = True
        self.win_kb_hook.set_enabled(True)
        set_windows_taskbar_visible(True)
        self.showMinimized()

        # Envoie Win+D pour minimiser les fenêtres et révéler le bureau
        if sys.platform == "win32" and _user32 is not None:
            _user32.keybd_event(0x5B, 0, 0, 0)
            _user32.keybd_event(ord("D"), 0, 0, 0)
            _user32.keybd_event(ord("D"), 0, 2, 0)
            _user32.keybd_event(0x5B, 0, 2, 0)

        self.taskbar_dock.apply_state(
            True,
            not self.config.get("taskbar_pinned", True),
            bool(self.config.get("taskbar_hidden", False)),
        )

    # ------------------------------------------------------------------
    # GESTION DES PANNEAUX & TIROIRS AVEC ANIMATIONS FLUIDES
    # ------------------------------------------------------------------
    def _on_tab_changed(self, tab_key: str) -> None:
        self.active_category_filter = "all"
        self.rebuild_library_view()

    def _cycle_top_tab(self, delta: int) -> None:
        order = ["home", "desktop", "apps"]
        cur = self.top_bar.active_tab
        idx = (order.index(cur) + delta) % len(order) if cur in order else 0
        self.top_bar.set_active_tab(order[idx], emit=True)

    def _on_quick_theme_change(self, theme_name: str) -> None:
        self._apply_all_settings({"theme": theme_name}, rebuild_cards=True)

    def _apply_all_settings(self, updated: dict, rebuild_cards: bool = False) -> None:
        self.config.update(updated)
        self._save_config()

        self._sync_watched_desktop_dir()
        set_windows_taskbar_visible(not self.config.get("hide_win_taskbar", True))
        self.gamepad.rumble_enabled = bool(self.config.get("rumble_enabled", True))
        self.gamepad.mouse_speed = float(self.config.get("mouse_speed", 18))

        self.top_bar.user_badge.setText(self.config.get("username", "JOUEUR").upper())
        theme = self._get_effective_theme()

        self.top_bar.apply_theme(theme)
        self.footer_bar.apply_theme(theme)
        self.taskbar_dock.apply_theme(theme)
        self.explorer_win.apply_theme(theme)
        self.konsole_win.apply_theme(theme)
        self.notes_win.apply_theme(theme)
        self.command_palette.apply_theme(theme)
        self.gemini_panel.apply_theme(theme)
        self.gemini_panel.update_model_label()
        self.left_drawer.apply_theme(theme)
        self.qam_drawer.apply_theme(theme)
        self.settings_panel.apply_theme(theme)
        self.update_win.apply_theme(theme)
        self.alt_tab_overlay.apply_theme(theme)
        self.toast.apply_theme(theme)
        self.setup_wizard.apply_theme(theme)

        self.qam_drawer.combo_theme.blockSignals(True)
        self.qam_drawer.combo_theme.setCurrentText(self.config.get("theme", "Steam Big Picture"))
        self.qam_drawer.combo_theme.blockSignals(False)
        self.qam_drawer.set_win_taskbar_badge(bool(self.config.get("hide_win_taskbar", True)))
        self.qam_drawer.set_nova_taskbar_badge(bool(self.config.get("taskbar_hidden", False)))

        wp_path = self.config.get("wallpaper", "")
        if wp_path and os.path.exists(wp_path):
            self.wallpaper_pixmap = QPixmap(wp_path)
        else:
            self.wallpaper_pixmap = None
        self._cached_wp_key = None
        self._cached_grad_key = None

        self._refresh_weather()
        self.update()
        if rebuild_cards:
            self.rebuild_library_view()

    def open_setup_wizard(self) -> None:
        self.left_drawer.hide()
        self.settings_panel.hide()
        self.setup_wizard.setGeometry(0, 0, self.width(), self.height())
        self.setup_wizard._go_to_step(0)
        self.setup_wizard.start_app_scan()
        self.setup_wizard.show()
        self.setup_wizard.raise_()

    def _on_setup_completed(self, new_cfg: dict, selected_paths: list[str]) -> None:
        if selected_paths:
            install_items_batch_to_novashell_desktop(selected_paths)
        self._apply_all_settings(new_cfg, rebuild_cards=True)
        self.settings_panel.sync_from_config()
        self.show_toast("NovaOS prêt", f"Bienvenue {self.config.get('username', 'Joueur')} !")

    def open_update_manager(self) -> None:
        self.left_drawer.hide()
        self.settings_panel.hide()
        self.update_win.apply_theme(self._get_effective_theme())
        target = QRect(
            (self.width() - self.update_win.width()) // 2,
            (self.height() - self.update_win.height()) // 2,
            self.update_win.width(),
            self.update_win.height(),
        )
        self._animate_pop_in(self.update_win, target)

    def _auto_check_updates_on_startup(self) -> None:
        if self.config.get("auto_check_updates", True) and self.config.get("update_url", "").strip():
            self.update_win.check_for_updates(silent=True)

    def _on_left_drawer_action(self, action: str) -> None:
        self.left_drawer.hide()
        if action == "home":
            self.top_bar.set_active_tab("home", emit=True)
        elif action == "library":
            self.top_bar.set_active_tab("apps", emit=True)
        elif action == "explorer":
            self.toggle_explorer()
        elif action == "konsole":
            self.toggle_konsole()
        elif action == "notes":
            self.toggle_notes_window()
        elif action == "palette":
            self.toggle_command_palette()
        elif action == "gemini":
            self.toggle_gemini_panel()
        elif action == "windows":
            self.trigger_alt_tab(1)
        elif action == "toggle_taskbar":
            self.toggle_taskbar_hidden()
        elif action == "updates":
            self.open_update_manager()
        elif action == "settings":
            self.open_settings_panel()
        elif action == "win_settings":
            open_windows_settings()
        elif action == "setup":
            self.open_setup_wizard()
        elif action == "restore_win":
            self.enter_windows_desktop_mode()
        elif action in ("lock", "restart", "shutdown"):
            self._system_power_action(action)

    def _on_footer_action(self, action: str) -> None:
        if action == "confirm":
            self.on_gamepad_confirm()
        elif action == "back":
            self.on_gamepad_back()
        elif action == "explorer":
            self.toggle_explorer()
        elif action == "konsole":
            self.toggle_konsole()
        elif action == "gemini":
            self.toggle_gemini_panel()
        elif action == "tab_next":
            self._cycle_top_tab(1)
        elif action == "menu":
            self.toggle_left_drawer()
        elif action == "qam":
            self.toggle_qam_drawer()

    def _system_power_action(self, action: str) -> None:
        if sys.platform != "win32":
            return
        if action == "lock" and _user32 is not None:
            _user32.LockWorkStation()
            return
        if action == "sleep":
            subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], creationflags=NO_WINDOW_FLAG)
            return

        labels = {"restart": "redémarrer", "shutdown": "éteindre"}
        reply = QMessageBox.question(
            self,
            "Confirmation système",
            f"Voulez-vous vraiment {labels[action]} votre ordinateur ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            flag = "/r" if action == "restart" else "/s"
            subprocess.Popen(["shutdown", flag, "/t", "0"], creationflags=NO_WINDOW_FLAG)

    def toggle_left_drawer(self) -> None:
        if self.left_drawer.isVisible():
            self.left_drawer.hide()
        else:
            self.qam_drawer.hide()
            h = self.height() - 64 - 48
            self._animate_slide(
                self.left_drawer,
                QRect(-295, 64, 295, h),
                QRect(0, 64, 295, h),
            )

    def toggle_qam_drawer(self) -> None:
        if self.qam_drawer.isVisible():
            self.qam_drawer.hide()
        else:
            self.left_drawer.hide()
            self.qam_drawer.sync_hardware_states_async()
            h = self.height() - 64 - 48
            self._animate_slide(
                self.qam_drawer,
                QRect(self.width(), 64, 350, h),
                QRect(self.width() - 350, 64, 350, h),
            )

    def open_settings_panel(self) -> None:
        self.qam_drawer.hide()
        self.left_drawer.hide()
        self.settings_panel.sync_from_config()
        target = QRect(
            (self.width() - self.settings_panel.width()) // 2,
            (self.height() - self.settings_panel.height()) // 2,
            self.settings_panel.width(),
            self.settings_panel.height(),
        )
        self._animate_pop_in(self.settings_panel, target)

    def toggle_explorer(self, initial_dir: str | None = None) -> None:
        if self.explorer_win.isVisible() and initial_dir is None:
            self.explorer_win.close_explorer()
        else:
            w = min(1140, self.width() - 100)
            h = min(680, self.height() - 150)
            target = QRect((self.width() - w) // 2, (self.height() - h) // 2, w, h)
            self.explorer_win.load_directory(initial_dir or self.active_desktop_dir)
            self._animate_pop_in(self.explorer_win, target)

    def toggle_konsole(self, cwd: str | None = None) -> None:
        if self.konsole_win.isVisible() and cwd is None:
            self.konsole_win.hide()
        else:
            if cwd and os.path.isdir(cwd):
                self.konsole_win.cwd = cwd
                self.konsole_win.prompt_lbl.setText(f"{cwd}>")
            w = min(840, self.width() - 140)
            h = min(500, self.height() - 180)
            target = QRect((self.width() - w) // 2, (self.height() - h) // 2, w, h)
            self._animate_pop_in(self.konsole_win, target)
            self.konsole_win.cmd_input.setFocus()

    def _open_konsole_in_dir(self, directory: str) -> None:
        self.toggle_konsole(directory)

    def toggle_notes_window(self) -> None:
        if self.notes_win.isVisible():
            self.notes_win.hide()
        else:
            target = QRect(
                (self.width() - self.notes_win.width()) // 2,
                (self.height() - self.notes_win.height()) // 2,
                self.notes_win.width(),
                self.notes_win.height(),
            )
            self._animate_pop_in(self.notes_win, target)
            self.notes_win.editor.setFocus()

    def toggle_command_palette(self) -> None:
        if self.command_palette.isVisible():
            self.command_palette.hide()
        else:
            target = QRect((self.width() - 620) // 2, 110, 620, 380)
            self.command_palette.query_input.clear()
            self.command_palette._filter_items("")
            self._animate_pop_in(self.command_palette, target, offset_y=14)
            self.command_palette.query_input.setFocus()

    def _on_palette_command(self, action: str, arg: str) -> None:
        if action == "toggle_taskbar":
            self.toggle_taskbar_hidden()
        elif action == "explorer":
            self.toggle_explorer()
        elif action == "konsole":
            self.toggle_konsole()
        elif action == "notes":
            self.toggle_notes_window()
        elif action == "gemini":
            self.toggle_gemini_panel()
        elif action == "updates":
            self.open_update_manager()
        elif action == "settings":
            self.open_settings_panel()
        elif action == "win_settings":
            open_windows_settings()
        elif action == "setup":
            self.open_setup_wizard()
        elif action == "screenshot":
            self.take_screenshot()
        elif action == "mouse":
            self._toggle_gamepad_mouse_mode()
        elif action == "new_folder":
            self._create_desktop_folder()
        elif action == "help":
            self._show_shortcuts_help()
        elif action == "show_recent":
            self.top_bar.set_active_tab("home", emit=False)
            self._set_category_filter("recent")
        elif action == "clear_recent":
            self.config["recent"] = []
            self._save_config()
            self.rebuild_library_view()
            self.show_toast("Récents", "Historique effacé.")
        elif action == "open_desktop_dir":
            open_path(self.active_desktop_dir)
        elif action == "theme":
            self._apply_all_settings({"theme": arg}, rebuild_cards=True)
            self.show_toast("Thème appliqué", arg)
        elif action == "power":
            self._system_power_action(arg)
        elif action == "calc":
            cb = QApplication.clipboard()
            if cb:
                cb.setText(arg)
            self.show_toast("Calculatrice", f"Résultat copié : {arg}")
        elif action == "konsole_cmd":
            self.toggle_konsole()
            self.konsole_win.run_command(arg)
        elif action == "url":
            open_path(arg)

    def _on_explorer_closed(self) -> None:
        self.rebuild_library_view()

    def toggle_gemini_panel(self) -> None:
        if self.gemini_panel.isVisible():
            self.gemini_panel.hide()
        else:
            target = QRect(self.width() - 434, 80, 410, 560)
            self._animate_pop_in(self.gemini_panel, target)
            self.gemini_panel.prompt_input.setFocus()

    def _focus_search_bar(self) -> None:
        self.top_bar.search_input.setFocus()
        self.top_bar.search_input.selectAll()

    def take_screenshot(self) -> None:
        try:
            pics = Path.home() / "Pictures" / "NovaShell_Screenshots"
            pics.mkdir(parents=True, exist_ok=True)
            fname = pics / f"NovaOS_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            screen = QApplication.primaryScreen()
            if screen:
                pix = screen.grabWindow(0)
                pix.save(str(fname), "PNG")
                self.show_toast("Capture d'écran enregistrée", fname.name)
        except Exception as exc:
            self.show_toast("Erreur capture", str(exc))

    def _execute_ai_action(self, action: str, arg: str) -> None:
        if action == "OPEN_EXPLORER":
            self.toggle_explorer()
        elif action == "OPEN_KONSOLE":
            self.toggle_konsole()
            if arg.strip():
                self.konsole_win.run_command(arg.strip())
        elif action == "CREATE_FOLDER" and arg.strip():
            target = Path(self.active_desktop_dir) / arg.strip()
            target.mkdir(parents=True, exist_ok=True)
            self.rebuild_library_view()
        elif action == "SET_THEME":
            for t in THEMES:
                if arg.strip().lower() in t.lower():
                    self._apply_all_settings({"theme": t}, rebuild_cards=True)
                    break
        elif action == "SET_VOLUME":
            try:
                val = max(0, min(100, int(re.sub(r"\D", "", arg))))
                self.hw.set_volume(val)
                self.qam_drawer.sync_hardware_states_async()
            except ValueError:
                pass
        elif action == "OPEN_SETTINGS":
            self.open_settings_panel()

    def _trigger_live_search(self) -> None:
        q = self.top_bar.search_input.text().strip()
        if not q:
            self.global_search_files = []
            self.rebuild_library_view()
            return

        self.rebuild_library_view()
        if len(q) >= 2:
            if self.global_search_worker and self.global_search_worker.isRunning():
                self.global_search_worker.cancel()
            self.global_search_worker = GlobalFileSearchWorker(q, max_results=36)
            self.global_search_worker.results_ready.connect(self._on_global_search_files)
            self.global_search_worker.start()

    def _on_global_search_files(self, files: list[str]) -> None:
        self.global_search_files = files
        self.rebuild_library_view()

    def _scan_desktop_items(self) -> list[tuple[str, str, QIcon]]:
        desktop_dir = self.active_desktop_dir
        items: list[tuple[str, str, QIcon]] = []

        if os.path.exists(desktop_dir):
            try:
                entries = list(os.scandir(desktop_dir))
                entries.sort(key=lambda e: (not e.is_dir(), e.name.lower()))
                for entry in entries:
                    if entry.name.startswith(".") or entry.name.lower() == "desktop.ini":
                        continue
                    display_name = Path(entry.name).stem if entry.is_file() else entry.name
                    items.append((
                        display_name,
                        entry.path,
                        get_rich_file_icon(entry.path, self.icon_provider),
                    ))
            except OSError:
                pass

        if sys.platform == "win32":
            items.append((
                "Corbeille",
                RECYCLE_BIN_TOKEN,
                get_rich_file_icon(RECYCLE_BIN_TOKEN, self.icon_provider),
            ))
        return items

    def _set_category_filter(self, cat_key: str) -> None:
        self.active_category_filter = cat_key
        self.rebuild_library_view()

    def _matches_category(self, path: str) -> bool:
        f = self.active_category_filter
        if f == "all":
            return True
        if f == "fav":
            return path in self.config.get("favorites", [])
        if f == "recent":
            return path in self.config.get("recent", [])
        cat = detect_item_category(path)
        if f == "games":
            return cat == "JEU / STEAM"
        if f == "apps":
            return cat == "APPLICATION"
        if f == "folders":
            return cat == "DOSSIER"
        return True

    def _clear_layout(self, layout) -> None:
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                self._clear_layout(child.layout())

    def rebuild_library_view(self) -> None:
        self._clear_layout(self.content_layout)
        self.cards.clear()
        self.filter_pills.clear()

        theme = self._get_effective_theme()
        card_w = int(self.config.get("card_width", 176))
        radius = int(self.config.get("card_radius", 12))
        query = self.top_bar.search_input.text().strip().lower()
        tab = self.top_bar.active_tab

        desktop_items = self._scan_desktop_items()
        fav_set = set(self.config.get("favorites", []))
        stats = self.config.get("launch_stats", {})

        filtered_desktop = [
            it for it in desktop_items
            if (not query or query in it[0].lower()) and self._matches_category(it[1])
        ]
        filtered_apps = [
            (name, path, get_rich_file_icon(path, self.icon_provider))
            for name, path in self.installed_apps_cache
            if not query or query in name.lower()
        ]

        pill_row = QHBoxLayout()
        pill_row.setSpacing(8)
        filters = [
            ("all", "Tout"),
            ("fav", "Favoris"),
            ("recent", "Récents"),
            ("games", "Jeux / Steam"),
            ("apps", "Applications"),
            ("folders", "Dossiers"),
        ]
        for f_key, f_lbl in filters:
            btn = QPushButton(f_lbl)
            btn.setCheckable(True)
            btn.setChecked(self.active_category_filter == f_key)
            btn.setFixedHeight(32)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {theme['card_bg']};
                    color: {theme['text_muted']};
                    border: 1px solid {theme['border']};
                    border-radius: 16px;
                    padding: 4px 14px;
                    font-size: 12px;
                    font-weight: 700;
                }}
                QPushButton:checked {{
                    background-color: {theme['accent']};
                    color: #0b1118;
                    border-color: {theme['accent']};
                }}
            """)
            btn.clicked.connect(lambda _c, k=f_key: self._set_category_filter(k))
            pill_row.addWidget(btn)
            self.filter_pills[f_key] = btn

        pill_row.addStretch()

        btn_add_app = QPushButton("+ Épingler une app")
        btn_add_app.setFixedHeight(32)
        btn_add_app.setStyleSheet(f"""
            QPushButton {{
                background-color: {theme['accent_soft']};
                color: {theme['text']};
                border: 1px solid {theme['accent']};
                border-radius: 16px;
                padding: 4px 14px;
                font-size: 12px;
                font-weight: 700;
            }}
        """)
        btn_add_app.clicked.connect(self._prompt_pin_file_to_desktop)
        pill_row.addWidget(btn_add_app)
        self.content_layout.addLayout(pill_row)

        if query:
            self._add_section_header(f"RÉSULTATS SUR NOVADESKTOP ({len(filtered_desktop)})", theme)
            self._add_cards_grid(filtered_desktop, card_w, radius, theme, fav_set)

            if filtered_apps:
                self._add_section_header(f"APPLICATIONS INSTALLÉES ({len(filtered_apps[:24])})", theme)
                self._add_cards_grid(filtered_apps[:24], card_w, radius, theme, fav_set)

            if self.global_search_files:
                file_tuples = [
                    (Path(p).name, p, get_rich_file_icon(p, self.icon_provider))
                    for p in self.global_search_files
                ]
                self._add_section_header(f"FICHIERS TROUVÉS SUR LE PC ({len(file_tuples)})", theme)
                self._add_cards_grid(file_tuples, card_w, radius, theme, fav_set)

        elif tab == "apps":
            if not filtered_apps:
                self._add_empty_notice("Indexation des applications installées en cours...", theme)
            else:
                self._add_section_header(
                    f"TOUTES LES APPLICATIONS ({len(filtered_apps)})", theme
                )
                self._add_cards_grid(filtered_apps[:80], card_w, radius, theme, fav_set)

        elif tab == "desktop":
            self._add_section_header(
                f"NOVADESKTOP — {self.active_desktop_dir} ({len(filtered_desktop)})", theme
            )
            self._add_cards_grid(filtered_desktop, card_w, radius, theme, fav_set)

        else:
            sorted_desktop = sorted(
                filtered_desktop,
                key=lambda x: (
                    0 if x[1] in fav_set else 1,
                    -int(stats.get(x[1], 0)),
                    x[0].lower(),
                ),
            )
            if sorted_desktop:
                self._add_section_header("ACCÈS RAPIDE & FAVORIS", theme)
                self._add_horizontal_hero_strip(sorted_desktop[:8], card_w, radius, theme, fav_set)

            self._add_section_header(
                f"NOVADESKTOP ({len(filtered_desktop)} ÉLÉMENTS)", theme
            )
            self._add_cards_grid(filtered_desktop, card_w, radius, theme, fav_set)

        self.content_layout.addStretch()

        if self.cards:
            self.selected_idx = max(0, min(self.selected_idx, len(self.cards) - 1))
            self._apply_selection_visuals(ensure_visible=False)
        else:
            self.selected_idx = 0

    def _add_section_header(self, text: str, theme: dict) -> None:
        lbl = QLabel(text)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        lbl.setStyleSheet(
            f"color: {theme['text_muted']}; letter-spacing: 1px; padding-top: 4px;"
        )
        self.content_layout.addWidget(lbl)

    def _add_empty_notice(self, text: str, theme: dict) -> None:
        lbl = QLabel(text)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setFixedHeight(140)
        lbl.setStyleSheet(
            f"background-color: {theme['card_bg']}; color: {theme['text']}; "
            f"border: 1px solid {theme['border']}; border-radius: 14px; font-size: 14px;"
        )
        self.content_layout.addWidget(lbl)

    def _add_horizontal_hero_strip(
        self, items: list[tuple[str, str, QIcon]], card_w: int, radius: int, theme: dict, fav_set: set[str]
    ) -> None:
        row_widget = QWidget()
        row_widget.setStyleSheet("background: transparent;")
        h_layout = QHBoxLayout(row_widget)
        h_layout.setContentsMargins(0, 0, 0, 4)
        h_layout.setSpacing(16)

        for idx_in_strip, (name, path, icon) in enumerate(items):
            card_idx = len(self.cards)
            cat = "★ FAVORI" if path in fav_set else detect_item_category(path)
            card = BigPictureTileCard(
                index=card_idx,
                path=path,
                title=name,
                category=cat,
                icon=icon,
                card_width=card_w,
                is_hero=(idx_in_strip == 0),
                radius=radius,
            )
            card.apply_palette(theme, radius)
            card.focused_clicked.connect(self.select_card)
            card.activated.connect(self.launch_item)
            card.context_requested.connect(self.show_item_context_menu)
            h_layout.addWidget(card)
            self.cards.append(card)

        h_layout.addStretch()
        self.content_layout.addWidget(row_widget)

    def _add_cards_grid(
        self, items: list[tuple[str, str, QIcon]], card_w: int, radius: int, theme: dict, fav_set: set[str]
    ) -> None:
        grid_widget = QWidget()
        grid_widget.setStyleSheet("background: transparent;")
        grid = QGridLayout(grid_widget)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(16)

        cols = self._estimate_columns()
        for idx, (name, path, icon) in enumerate(items):
            card_idx = len(self.cards)
            cat = "★ FAVORI" if path in fav_set else detect_item_category(path)
            card = BigPictureTileCard(
                index=card_idx,
                path=path,
                title=name,
                category=cat,
                icon=icon,
                card_width=card_w,
                is_hero=False,
                radius=radius,
            )
            card.apply_palette(theme, radius)
            card.focused_clicked.connect(self.select_card)
            card.activated.connect(self.launch_item)
            card.context_requested.connect(self.show_item_context_menu)
            grid.addWidget(card, idx // cols, idx % cols)
            self.cards.append(card)

        self.content_layout.addWidget(grid_widget)

    def _estimate_columns(self) -> int:
        card_w = int(self.config.get("card_width", 176))
        avail = max(600, self.width() - 80)
        return max(3, avail // (card_w + 18))

    def select_card(self, idx: int) -> None:
        if 0 <= idx < len(self.cards):
            self.selected_idx = idx
            self._apply_selection_visuals(ensure_visible=True)

    def _apply_selection_visuals(self, ensure_visible: bool = True) -> None:
        if 0 <= self._applied_sel < len(self.cards) and self._applied_sel != self.selected_idx:
            self.cards[self._applied_sel].set_selected(False)
        if 0 <= self.selected_idx < len(self.cards):
            self.cards[self.selected_idx].set_selected(True)
            self._applied_sel = self.selected_idx
        if ensure_visible and 0 <= self.selected_idx < len(self.cards):
            card = self.cards[self.selected_idx]
            vp_h = self.scroll_area.viewport().height()
            target_y = card.y() - max(24, (vp_h - card.height()) // 2)
            self._smooth_scroll_to("v", target_y, duration_ms=190)

    def launch_item(self, path: str) -> None:
        if path != RECYCLE_BIN_TOKEN:
            stats = self.config.setdefault("launch_stats", {})
            stats[path] = int(stats.get(path, 0)) + 1

            recent = [p for p in self.config.get("recent", []) if p != path]
            recent.insert(0, path)
            self.config["recent"] = recent[:20]
            self._save_config()

        if os.path.isdir(path):
            self.toggle_explorer(path)
        else:
            open_path(path)
            self.show_toast("Lancement", Path(path).stem if path != RECYCLE_BIN_TOKEN else "Corbeille")

    def on_gamepad_navigate(self, dx: int, dy: int) -> None:
        if self.alt_tab_overlay.isVisible():
            step = dx if dx != 0 else dy
            self.alt_tab_overlay.cycle(step)
            return
        if self.qam_drawer.isVisible():
            self.qam_drawer.handle_gamepad_nav(dx, dy)
            return
        if self.explorer_win.isVisible():
            if dy != 0:
                self.explorer_win.handle_gamepad_nav(dy)
            return
        if not self.cards:
            return

        cols = self._estimate_columns()
        new_idx = self.selected_idx + dx + (dy * cols)
        new_idx = max(0, min(len(self.cards) - 1, new_idx))
        self.select_card(new_idx)

    def on_gamepad_page_scroll(self, direction: int) -> None:
        if not self.cards:
            return
        cols = self._estimate_columns()
        self.select_card(max(0, min(len(self.cards) - 1, self.selected_idx + direction * cols * 2)))

    def on_gamepad_confirm(self) -> None:
        if self.alt_tab_overlay.isVisible():
            self.alt_tab_overlay.confirm_selection()
            return
        if self.explorer_win.isVisible():
            self.explorer_win.handle_gamepad_confirm()
            return
        if 0 <= self.selected_idx < len(self.cards):
            self.launch_item(self.cards[self.selected_idx].path)

    def on_gamepad_back(self) -> None:
        if self.alt_tab_overlay.isVisible():
            self.alt_tab_overlay.hide()
            return
        if self.command_palette.isVisible():
            self.command_palette.hide()
        elif self.update_win.isVisible():
            self.update_win.hide()
        elif self.notes_win.isVisible():
            self.notes_win.hide()
        elif self.konsole_win.isVisible():
            self.konsole_win.hide()
        elif self.settings_panel.isVisible():
            self.settings_panel.hide()
        elif self.qam_drawer.isVisible():
            self.qam_drawer.hide()
        elif self.left_drawer.isVisible():
            self.left_drawer.hide()
        elif self.gemini_panel.isVisible():
            self.gemini_panel.hide()
        elif self.explorer_win.isVisible():
            self.explorer_win.go_back()
        elif self.top_bar.search_input.text():
            self.top_bar.search_input.clear()

    def show_item_context_menu(self, path: str, global_pos: QPoint) -> None:
        menu = QMenu(self)
        theme = self._get_effective_theme()
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {theme['panel_bg']};
                color: {theme['text']};
                border: 1px solid {theme['accent']};
                border-radius: 10px;
                padding: 6px;
            }}
            QMenu::item {{ padding: 8px 20px; border-radius: 6px; }}
            QMenu::item:selected {{ background-color: {theme['accent']}; color: #0b1118; font-weight: bold; }}
        """)

        if path == RECYCLE_BIN_TOKEN:
            count, total_bytes = get_recycle_bin_stats()
            act_open = menu.addAction(f"Ouvrir la Corbeille ({count} éléments • {format_size(total_bytes)})")
            act_empty = menu.addAction("Vider la Corbeille")
            chosen = menu.exec(global_pos)
            if chosen == act_open:
                open_path(RECYCLE_BIN_TOKEN)
            elif chosen == act_empty:
                empty_windows_recycle_bin(int(self.winId()))
                self.show_toast("Corbeille", "La Corbeille Windows a été vidée.")
            return

        favs = self.config.setdefault("favorites", [])
        is_fav = path in favs

        act_open = menu.addAction("Lancer / Ouvrir")
        act_fav = menu.addAction("Retirer des favoris" if is_fav else "Ajouter aux favoris")
        act_pin = None
        if not str(Path(path).parent).lower() == str(NOVASHELL_DESKTOP_DIR).lower():
            act_pin = menu.addAction("Épingler sur NovaDesktop")
        act_loc = menu.addAction("Ouvrir l'emplacement dans l'explorateur")
        menu.addSeparator()
        act_rename = menu.addAction("Renommer")
        act_del = menu.addAction("Déplacer vers la Corbeille")

        chosen = menu.exec(global_pos)
        if chosen == act_open:
            self.launch_item(path)
        elif chosen == act_fav:
            if is_fav:
                favs.remove(path)
            else:
                favs.append(path)
            self._save_config()
            self.rebuild_library_view()
        elif act_pin is not None and chosen == act_pin:
            if install_item_to_novashell_desktop(path):
                self.rebuild_library_view()
                self.show_toast("Épinglé", f"{Path(path).name} ajouté à NovaDesktop")
        elif chosen == act_loc:
            self.toggle_explorer(str(Path(path).parent))
        elif chosen == act_rename:
            old_p = Path(path)
            new_name, ok = QInputDialog.getText(self, "Renommer", "Nouveau nom :", text=old_p.name)
            if ok and new_name.strip():
                try:
                    old_p.rename(old_p.parent / new_name.strip())
                    self.rebuild_library_view()
                except Exception as exc:
                    QMessageBox.warning(self, "Erreur", str(exc))
        elif chosen == act_del:
            if move_to_recycle_bin(path):
                self.rebuild_library_view()
                self.show_toast("Corbeille", f"{Path(path).name} déplacé dans la Corbeille.")

    def _prompt_pin_file_to_desktop(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Sélectionner une application ou un fichier à épingler",
            str(Path.home()),
            "Tous les fichiers (*.*)",
        )
        if file_path and install_item_to_novashell_desktop(file_path):
            self.rebuild_library_view()
            self.show_toast("NovaDesktop", f"{Path(file_path).name} épinglé.")

    def _create_desktop_folder(self) -> None:
        name, ok = QInputDialog.getText(self, "Nouveau dossier", "Nom du dossier :")
        if ok and name.strip():
            try:
                (Path(self.active_desktop_dir) / name.strip()).mkdir(exist_ok=True)
                self.rebuild_library_view()
            except Exception as exc:
                QMessageBox.warning(self, "Erreur", str(exc))

    def choose_wallpaper(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choisir un fond d'écran",
            str(Path.home() / "Pictures"),
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        if file_path:
            self._apply_all_settings({"wallpaper": file_path}, rebuild_cards=False)

    def _show_shortcuts_help(self) -> None:
        QMessageBox.information(
            self,
            "Raccourcis clavier & Manette — NovaOS",
            "• Touche Windows : Ouvrir / fermer le menu NovaOS (ou revenir depuis le bureau)\n"
            "• Alt + Tab / Maj + Alt + Tab : Sélecteur de fenêtres centré à l'écran\n"
            "• Ctrl + B : Afficher / Cacher la barre des tâches Nova\n"
            "• Ctrl + P / Ctrl + K : Palette de commandes rapides\n"
            "• Ctrl + T : Ouvrir Nova Konsole (Terminal)\n"
            "• Ctrl + E / Win + E : Explorateur de fichiers\n"
            "• Ctrl + F : Recherche instantanée\n"
            "• F12 : Capture d'écran\n"
            "• Manette : D-Pad/Stick (Naviguer), A (Lancer), B (Retour), X (Fichiers), Y (Gemini), R3 (Souris)",
        )

    def contextMenuEvent(self, event) -> None:
        menu = QMenu(self)
        theme = self._get_effective_theme()
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {theme['panel_bg']};
                color: {theme['text']};
                border: 1px solid {theme['accent']};
                border-radius: 10px;
                padding: 6px;
            }}
            QMenu::item {{ padding: 8px 20px; border-radius: 6px; }}
            QMenu::item:selected {{ background-color: {theme['accent']}; color: #0b1118; font-weight: bold; }}
        """)
        act_folder = menu.addAction("Nouveau dossier sur NovaDesktop")
        act_pin = menu.addAction("Épingler une application...")
        act_konsole = menu.addAction("Ouvrir Nova Konsole")
        act_notes = menu.addAction("Ouvrir Bloc-notes rapide")
        act_tb = menu.addAction(
            "Afficher la barre des tâches" if self.taskbar_dock.manual_hidden else "Cacher la barre des tâches (Ctrl+B)"
        )
        act_updates = menu.addAction(f"Mises à jour Nova OS (v{NOVA_OS_VERSION})")
        act_wp = menu.addAction("Changer le fond d'écran...")
        act_settings = menu.addAction("Paramètres & Customisation")
        act_refresh = menu.addAction("Actualiser")

        chosen = menu.exec(event.globalPos())
        if chosen == act_folder:
            self._create_desktop_folder()
        elif chosen == act_pin:
            self._prompt_pin_file_to_desktop()
        elif chosen == act_konsole:
            self.toggle_konsole()
        elif chosen == act_notes:
            self.toggle_notes_window()
        elif chosen == act_tb:
            self.toggle_taskbar_hidden()
        elif chosen == act_updates:
            self.open_update_manager()
        elif chosen == act_wp:
            self.choose_wallpaper()
        elif chosen == act_settings:
            self.open_settings_panel()
        elif chosen == act_refresh:
            self.rebuild_library_view()

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        urls = event.mimeData().urls()
        paths = [u.toLocalFile() for u in urls if u.isLocalFile()]
        added = install_items_batch_to_novashell_desktop(paths)
        if added > 0:
            self.rebuild_library_view()
            self.show_toast("Glisser-déposer", f"{added} élément(s) épinglé(s) sur NovaDesktop.")

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.KeyPress:
            key = event.key()
            mods = event.modifiers()

            if self.alt_tab_overlay.isVisible() and key in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
                self.alt_tab_overlay.close_selected_window()
                return True

            if (mods & Qt.KeyboardModifier.ControlModifier) and key == Qt.Key.Key_B:
                self.toggle_taskbar_hidden()
                return True

            if (mods & Qt.KeyboardModifier.ControlModifier) and key in (Qt.Key.Key_P, Qt.Key.Key_K):
                self.toggle_command_palette()
                return True

            if (mods & Qt.KeyboardModifier.ControlModifier) and key == Qt.Key.Key_T:
                self.toggle_konsole()
                return True

            if (mods & Qt.KeyboardModifier.ControlModifier) and key == Qt.Key.Key_E:
                self.toggle_explorer()
                return True

            if (mods & Qt.KeyboardModifier.ControlModifier) and key == Qt.Key.Key_F:
                self._focus_search_bar()
                return True

            if key == Qt.Key.Key_F12:
                self.take_screenshot()
                return True

            if key == Qt.Key.Key_F1:
                self._show_shortcuts_help()
                return True

            if key == Qt.Key.Key_Escape:
                self.on_gamepad_back()
                return True

            focus_w = QApplication.focusWidget()
            if not isinstance(focus_w, (QLineEdit, QTextEdit)):
                if key == Qt.Key.Key_Left:
                    self.on_gamepad_navigate(-1, 0)
                    return True
                if key == Qt.Key.Key_Right:
                    self.on_gamepad_navigate(1, 0)
                    return True
                if key == Qt.Key.Key_Up:
                    self.on_gamepad_navigate(0, -1)
                    return True
                if key == Qt.Key.Key_Down:
                    self.on_gamepad_navigate(0, 1)
                    return True
                if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                    self.on_gamepad_confirm()
                    return True

        return super().eventFilter(obj, event)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.setup_wizard.isVisible():
            self.setup_wizard.setGeometry(0, 0, self.width(), self.height())
        if self.left_drawer.isVisible():
            self.left_drawer.setGeometry(0, 64, 295, self.height() - 64 - 48)
        if self.qam_drawer.isVisible():
            self.qam_drawer.setGeometry(self.width() - 350, 64, 350, self.height() - 64 - 48)
        if self.taskbar_dock.manual_hidden and self.taskbar_dock.peek_handle.isVisible():
            self.taskbar_dock.peek_handle.position_bottom_center()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        theme = self._get_effective_theme()
        w, h = self.width(), self.height()

        if self.wallpaper_pixmap and not self.wallpaper_pixmap.isNull():
            dim = int(self.config.get("wallpaper_dim", 35))
            wp_key = (id(self.wallpaper_pixmap), w, h, dim)
            if self._cached_wp_key != wp_key or self._cached_wp_rendered is None:
                rendered = QPixmap(w, h)
                p_wp = QPainter(rendered)
                scaled = self.wallpaper_pixmap.scaled(
                    w, h,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation,
                )
                x = (w - scaled.width()) // 2
                y = (h - scaled.height()) // 2
                p_wp.drawPixmap(x, y, scaled)
                alpha = int((dim / 100.0) * 230)
                p_wp.fillRect(0, 0, w, h, QColor(8, 12, 18, alpha))
                p_wp.end()
                self._cached_wp_rendered = rendered
                self._cached_wp_key = wp_key
            painter.drawPixmap(0, 0, self._cached_wp_rendered)
        else:
            grad_key = (w, h, theme["grad_1"], theme["grad_2"], theme["grad_3"])
            if self._cached_grad_key != grad_key or self._cached_grad_rendered is None:
                rendered = QPixmap(w, h)
                p_g = QPainter(rendered)
                grad = QLinearGradient(0, 0, w, h)
                grad.setColorAt(0.0, QColor(theme["grad_1"]))
                grad.setColorAt(0.55, QColor(theme["grad_2"]))
                grad.setColorAt(1.0, QColor(theme["grad_3"]))
                p_g.fillRect(0, 0, w, h, grad)
                p_g.end()
                self._cached_grad_rendered = rendered
                self._cached_grad_key = grad_key
            painter.drawPixmap(0, 0, self._cached_grad_rendered)

    def closeEvent(self, event) -> None:
        self._flush_config()
        set_windows_taskbar_visible(True)
        self.win_kb_hook.stop()
        self.gamepad.stop()
        self.taskbar_dock.shutdown()
        self.monitor_worker.stop()
        stop_thread_safely(self.weather_worker, 400)
        stop_thread_safely(self.app_scanner, 400)
        stop_thread_safely(self.global_search_worker, 400)
        super().closeEvent(event)


def main() -> None:
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    shell = NovaDesktopShell()
    shell.showFullScreen()
    force_bring_to_front(shell)

    if shell.is_first_launch or not shell.config.get("setup_completed", False):
        QTimer.singleShot(250, shell.open_setup_wizard)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()