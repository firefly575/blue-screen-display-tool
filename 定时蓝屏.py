import ctypes
import random
import threading
import datetime
import time
from ctypes import (wintypes, c_void_p, c_int, c_uint, c_long, c_longlong,
                    c_float, c_wchar_p, POINTER, byref, sizeof, cast)

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32

#类型
HWND = c_void_p
HANDLE = c_void_p
HDC = c_void_p
HBRUSH = c_void_p
HFONT = c_void_p
WPARAM = c_void_p
LPARAM = c_void_p
LRESULT = c_longlong
UINT = c_uint
WNDPROC = ctypes.CFUNCTYPE(LRESULT, HWND, UINT, WPARAM, LPARAM)
# 键盘钩子函数的类型：3 个参数，注意不能用 4 参数的窗口过程
HOOKPROC = ctypes.CFUNCTYPE(LRESULT, c_int, WPARAM, LPARAM)
# 枚举窗口回调
WNDENUMPROC = ctypes.CFUNCTYPE(c_int, HWND, LPARAM)


def rgb(r, g, b):
    """把 RGB 转成 Windows COLORREF（BGR 顺序）。"""
    return ((b & 0xFF) << 16) | ((g & 0xFF) << 8) | (r & 0xFF)


# 常量
WS_VISIBLE = 0x10000000
WS_CHILD = 0x40000000
WS_BORDER = 0x00800000
WS_CAPTION = 0x00C00000
WS_SYSMENU = 0x00080000
WS_MINIMIZEBOX = 0x00020000
WS_TABSTOP = 0x00010000
WS_POPUP = 0x80000000
WS_VSCROLL = 0x00200000
WS_EX_TOPMOST = 0x00000008
ES_LEFT = 0x0000
ES_AUTOHSCROLL = 0x0080
ES_MULTILINE = 0x0004
ES_READONLY = 0x0800
BS_PUSHBUTTON = 0x0000
SS_LEFT = 0x0000

WM_CREATE = 0x0001
WM_DESTROY = 0x0002
WM_CLOSE = 0x0010
WM_QUERYENDSESSION = 0x0011
WM_COMMAND = 0x0111
WM_PAINT = 0x000F
WM_ERASEBKGND = 0x0014
WM_TIMER = 0x0113
WM_SETFONT = 0x0030
WM_SYSCOMMAND = 0x0112
SC_CLOSE = 0xF060
WM_APP = 0x8000

SW_HIDE = 0
SW_SHOW = 5
CS_HREDRAW = 0x0002
CS_VREDRAW = 0x0001
COLOR_BTNFACE = 15
LOGPIXELSY = 90
SM_CXSCREEN = 0
SM_CYSCREEN = 1
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_NOACTIVATE = 0x0010
HWND_TOPMOST = c_void_p(-1)
HWND_NOTOPMOST = c_void_p(-2)
DT_LEFT = 0x00000000
DT_CENTER = 0x00000001
DT_RIGHT = 0x00000002

# 托盘相关常量
WM_USER = 0x0400
WM_TRAYICON = WM_USER + 1
WM_RBUTTONUP = 0x0205
WM_LBUTTONDBLCLK = 0x0203
SW_RESTORE = 9
NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002
NIF_MESSAGE = 0x00000001
NIF_ICON = 0x00000002
NIF_TIP = 0x00000004
NIF_INFO = 0x00000010
NIIF_INFO = 0x00000001
TPM_RETURNCMD = 0x0100
MF_STRING = 0x00000000
IDI_APPLICATION = 32512
ID_TRAY_SHOW = 900
ID_TRAY_EXIT = 901
DT_WORDBREAK = 0x00000010
DT_CALCRECT = 0x00000400
DT_SINGLELINE = 0x00000020
DT_VCENTER = 0x00000004
TRANSPARENT = 1
MB_YESNO = 0x00000004
MB_ICONQUESTION = 0x00000020
MB_ICONERROR = 0x00000010
IDYES = 6
IDNO = 7
SRCCOPY = 0x00CC0020

# 自定义消息
MSG_UNLOCK = WM_APP + 1   # 解锁（Win+R）
MSG_EXIT = WM_APP + 2     # 退出（F10）
MSG_SHOW_BSOD = WM_APP + 3
MSG_STATUS = WM_APP + 4

# 控件 ID
ID_START = 101
ID_TEST = 102
ID_CANCEL = 103
ID_TYPE = 104

# 组合框（选择异常类型）相关
CBS_DROPDOWNLIST = 0x0003
CBS_HASSTRINGS = 0x0200
CB_ADDSTRING = 0x0143
CB_SETCURSEL = 0x014E
CB_GETCURSEL = 0x0147

NOTE_TEXT = ("说明：\n"
             "· 先在上方选择“异常类型”（蓝屏效果 / 违规外联）。\n"
             "· 设置后请保持本程序运行（可点最小化到任务栏），到点自动显示异常页面。\n"
             "· 异常页面期间键盘被锁定，仅 Win 与 R 可用。\n"
             "· 恢复：按 Win+R 打开“运行”，输入  shutdown /s /t 10  （10 秒后关机）。\n"
             "· 制作者紧急退出：异常页面下按 F10 直接退出本程序。")

BODY_TEXT = ("Your PC ran into a problem and needs to restart.\n"
             "We're just collecting some error info, and then we'll "
             "restart for you.")

INFO_TEXT = ("For more information about this issue and possible fixes, visit\n"
             "https://www.windows.com/stopcode\n\n"
             "If you call a support person, give them this info:\n"
             "Stop code: CRITICAL_PROCESS_DIED")

# 违规外联页面文字（参考图片：上方居中两行，右下角两行落款）
CONNECT_MAIN = ("此计算机因违规外联已被阻断\n"
                "请等待安全部门与你联系")
CONNECT_ATTR = ("中央保密委员会办公室\n"
                "中央密码工作领导小组办公室")

# 全局状态
lockdown = False
win_down = False
hook_installed = False
hook_id = None
hook_thread = None

hwnd_main = None
hwnd_edit = None
hwnd_status = None
hwnd_note = None
hwnd_bsod = None
hwnd_combo = None
hinst = None
ctrl_cb = None
bsod_cb = None
conn_cb = None

bsod_fonts = {}
connect_fonts = {}
bsod_pct = 0
bsod_unlocked = False
overlay_enabled = False
_overlay_thread = None
unlocked = False

# 当前选中的异常类型：bsod 是蓝屏，connect 是违规外联
anomaly_type = 'bsod'

target_time = None
status_text = "待命：请设定触发时间"
scheduler_thread = None
scheduler_stop = threading.Event()


# 结构定义
class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class PAINTSTRUCT(ctypes.Structure):
    _fields_ = [("hdc", HDC), ("fErase", c_int), ("rcPaint", RECT),
                ("fRestore", c_int), ("fIncUpdate", c_int),
                ("rgbReserved", ctypes.c_byte * 32)]


class MSG(ctypes.Structure):
    _fields_ = [("hwnd", HWND), ("message", c_uint), ("wParam", WPARAM),
                ("lParam", LPARAM), ("time", c_uint), ("pt", POINT),
                ("lPrivate", c_uint)]


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [("cbSize", c_uint), ("style", c_uint),
                ("lpfnWndProc", WNDPROC), ("cbClsExtra", c_int),
                ("cbWndExtra", c_int), ("hInstance", HANDLE),
                ("hIcon", HANDLE), ("hCursor", HANDLE),
                ("hbrBackground", HANDLE), ("lpszMenuName", c_wchar_p),
                ("lpszClassName", c_wchar_p), ("hIconSm", HANDLE)]


# ctypes 函数签名
kernel32.GetModuleHandleW.argtypes = [c_void_p]
kernel32.GetModuleHandleW.restype = HANDLE
user32.RegisterClassExW.argtypes = [POINTER(WNDCLASSEXW)]
user32.RegisterClassExW.restype = c_uint
user32.CreateWindowExW.argtypes = [c_uint, c_wchar_p, c_wchar_p, c_uint,
                                   c_int, c_int, c_int, c_int, HWND,
                                   c_void_p, HANDLE, c_void_p]
user32.CreateWindowExW.restype = HWND
user32.DefWindowProcW.argtypes = [HWND, UINT, WPARAM, LPARAM]
user32.DefWindowProcW.restype = LRESULT
user32.ShowWindow.argtypes = [HWND, c_int]
user32.ShowWindow.restype = c_int
user32.UpdateWindow.argtypes = [HWND]
user32.UpdateWindow.restype = c_int
user32.GetMessageW.argtypes = [POINTER(MSG), HWND, c_uint, c_uint]
user32.GetMessageW.restype = c_int
user32.TranslateMessage.argtypes = [POINTER(MSG)]
user32.TranslateMessage.restype = c_int
user32.DispatchMessageW.argtypes = [POINTER(MSG)]
user32.DispatchMessageW.restype = LRESULT
user32.PostQuitMessage.argtypes = [c_int]
user32.PostQuitMessage.restype = None
user32.BeginPaint.argtypes = [HWND, POINTER(PAINTSTRUCT)]
user32.BeginPaint.restype = HDC
user32.EndPaint.argtypes = [HWND, POINTER(PAINTSTRUCT)]
user32.EndPaint.restype = c_int
user32.GetClientRect.argtypes = [HWND, POINTER(RECT)]
user32.GetClientRect.restype = c_int
user32.InvalidateRect.argtypes = [HWND, c_void_p, c_int]
user32.InvalidateRect.restype = c_int
user32.SetWindowPos.argtypes = [HWND, c_void_p, c_int, c_int, c_int, c_int, c_uint]
user32.SetWindowPos.restype = c_int
user32.SendMessageW.argtypes = [HWND, UINT, WPARAM, LPARAM]
user32.SendMessageW.restype = LRESULT
user32.SetWindowTextW.argtypes = [HWND, c_wchar_p]
user32.SetWindowTextW.restype = c_int
user32.GetWindowTextW.argtypes = [HWND, c_wchar_p, c_int]
user32.GetWindowTextW.restype = c_int
user32.MessageBoxW.argtypes = [HWND, c_wchar_p, c_wchar_p, c_uint]
user32.MessageBoxW.restype = c_int
user32.SetTimer.argtypes = [HWND, c_uint, c_uint, c_void_p]
user32.SetTimer.restype = c_uint
user32.KillTimer.argtypes = [HWND, c_uint]
user32.KillTimer.restype = c_int
user32.GetSystemMetrics.argtypes = [c_int]
user32.GetSystemMetrics.restype = c_int
user32.SetProcessDPIAware.argtypes = []
user32.SetProcessDPIAware.restype = c_int
user32.PostMessageW.argtypes = [HWND, UINT, WPARAM, LPARAM]
user32.PostMessageW.restype = c_int
user32.DestroyWindow.argtypes = [HWND]
user32.DestroyWindow.restype = c_int
user32.LoadCursorW.argtypes = [HANDLE, c_void_p]
user32.LoadCursorW.restype = HANDLE

gdi32.CreateSolidBrush.argtypes = [c_uint]
gdi32.CreateSolidBrush.restype = HBRUSH
gdi32.DeleteObject.argtypes = [HANDLE]
gdi32.DeleteObject.restype = c_int
gdi32.SetBkMode.argtypes = [HDC, c_int]
gdi32.SetBkMode.restype = c_int
gdi32.SetTextColor.argtypes = [HDC, c_uint]
gdi32.SetTextColor.restype = c_uint
gdi32.CreateFontW.argtypes = [c_int, c_int, c_int, c_int, c_int,
                              c_uint, c_uint, c_uint, c_uint, c_uint,
                              c_uint, c_uint, c_uint, c_wchar_p]
gdi32.CreateFontW.restype = HFONT
gdi32.SelectObject.argtypes = [HDC, HANDLE]
gdi32.SelectObject.restype = HANDLE
gdi32.GetDeviceCaps.argtypes = [HDC, c_int]
gdi32.GetDeviceCaps.restype = c_int

user32.FillRect.argtypes = [HDC, POINTER(RECT), HBRUSH]
user32.FillRect.restype = c_int
user32.DrawTextW.argtypes = [HDC, c_wchar_p, c_int, POINTER(RECT), c_uint]
user32.DrawTextW.restype = c_int
user32.GetDC.argtypes = [HWND]
user32.GetDC.restype = HDC
user32.ReleaseDC.argtypes = [HWND, HDC]
user32.ReleaseDC.restype = c_int
user32.IsWindowVisible.argtypes = [HWND]
user32.IsWindowVisible.restype = c_int
user32.GetClassNameW.argtypes = [HWND, c_wchar_p, c_int]
user32.GetClassNameW.restype = c_int
user32.EnumWindows.argtypes = [WNDENUMPROC, LPARAM]
user32.EnumWindows.restype = c_int

# 系统托盘相关
class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

class NOTIFYICONDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", ctypes.c_ulong),
        ("hWnd", HWND),
        ("uID", ctypes.c_uint),
        ("uFlags", ctypes.c_uint),
        ("uCallbackMessage", ctypes.c_uint),
        ("hIcon", HANDLE),
        ("szTip", ctypes.c_wchar * 128),
        ("dwState", ctypes.c_ulong),
        ("dwStateMask", ctypes.c_ulong),
        ("szInfo", ctypes.c_wchar * 256),
        ("uVersion", ctypes.c_uint),     # 与 uTimeout 共用
        ("szInfoTitle", ctypes.c_wchar * 64),
        ("dwInfoFlags", ctypes.c_ulong),
        ("guidItem", ctypes.c_byte * 16),
        ("hBalloonIcon", HANDLE),
    ]

user32.LoadIconW.argtypes = [HANDLE, c_void_p]
user32.LoadIconW.restype = HANDLE
user32.SetForegroundWindow.argtypes = [HWND]
user32.SetForegroundWindow.restype = c_int
user32.GetCursorPos.argtypes = [POINTER(POINT)]
user32.GetCursorPos.restype = c_int
user32.CreatePopupMenu.argtypes = []
user32.CreatePopupMenu.restype = HANDLE
user32.DestroyMenu.argtypes = [HANDLE]
user32.DestroyMenu.restype = c_int
user32.AppendMenuW.argtypes = [HANDLE, c_uint, c_uint, c_wchar_p]
user32.AppendMenuW.restype = c_int
user32.TrackPopupMenu.argtypes = [HANDLE, c_uint, c_int, c_int, c_int, HWND, c_void_p]
user32.TrackPopupMenu.restype = c_uint

try:
    shell32 = ctypes.windll.shell32
    shell32.Shell_NotifyIconW.argtypes = [c_uint, POINTER(NOTIFYICONDATA)]
    shell32.Shell_NotifyIconW.restype = c_int
except Exception:
    shell32 = None

_tray_nid = None   # 托盘图标数据，None 表示当前没显示


def _tray_add(hwnd):
    """在系统托盘添加/刷新图标。"""
    global _tray_nid
    if shell32 is None:
        return
    if _tray_nid is None:
        nid = NOTIFYICONDATA()
        nid.cbSize = sizeof(NOTIFYICONDATA)
        nid.hWnd = hwnd
        nid.uID = 1
        nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        nid.uCallbackMessage = WM_TRAYICON
        nid.hIcon = user32.LoadIconW(None, c_void_p(IDI_APPLICATION))
        nid.szTip = "电脑异常显示工具（定时运行中）"
        shell32.Shell_NotifyIconW(NIM_ADD, byref(nid))
        _tray_nid = nid
    else:
        _tray_nid.uFlags = NIF_TIP
        _tray_nid.szTip = "电脑异常显示工具（定时运行中）"
        shell32.Shell_NotifyIconW(NIM_MODIFY, byref(_tray_nid))


def _tray_remove():
    global _tray_nid
    if shell32 is not None and _tray_nid is not None:
        shell32.Shell_NotifyIconW(NIM_DELETE, byref(_tray_nid))
    _tray_nid = None


def _tray_menu(hwnd):
    """弹出托盘右键菜单，返回所选命令（ID_TRAY_SHOW / ID_TRAY_EXIT / 0）。"""
    hmenu = user32.CreatePopupMenu()
    user32.AppendMenuW(hmenu, MF_STRING, ID_TRAY_SHOW, "显示窗口")
    user32.AppendMenuW(hmenu, MF_STRING, ID_TRAY_EXIT, "退出")
    pt = POINT()
    user32.GetCursorPos(byref(pt))
    user32.SetForegroundWindow(hwnd)
    cmd = user32.TrackPopupMenu(hmenu, TPM_RETURNCMD,
                               pt.x, pt.y, 0, hwnd, None)
    user32.DestroyMenu(hmenu)
    return cmd

# 双缓冲相关
gdi32.CreateCompatibleDC.argtypes = [HDC]
gdi32.CreateCompatibleDC.restype = HDC
gdi32.CreateCompatibleBitmap.argtypes = [HDC, c_int, c_int]
gdi32.CreateCompatibleBitmap.restype = HANDLE
gdi32.DeleteDC.argtypes = [HDC]
gdi32.DeleteDC.restype = c_int
gdi32.BitBlt.argtypes = [HDC, c_int, c_int, c_int, c_int, HDC, c_int, c_int, c_uint]
gdi32.BitBlt.restype = c_int

# 键盘钩子常量
WH_KEYBOARD_LL = 13
user32.SetWindowsHookExW.argtypes = [c_int, HOOKPROC, HANDLE, c_uint]
user32.SetWindowsHookExW.restype = HANDLE
user32.CallNextHookEx.argtypes = [HANDLE, c_int, WPARAM, LPARAM]
user32.CallNextHookEx.restype = LRESULT
user32.UnhookWindowsHookEx.argtypes = [HANDLE]
user32.UnhookWindowsHookEx.restype = c_int


# 键盘钩子函数
class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", wintypes.DWORD), ("scanCode", wintypes.DWORD),
                ("flags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", POINTER(wintypes.ULONG))]


WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105
VK_LWIN = 0x5B
VK_RWIN = 0x5C
VK_R = 0x52
VK_F10 = 0x79

_keyboard_proc = None


def _low_level_keyboard_proc(nCode, wParam, lParam):
    global win_down
    if nCode >= 0:
        kb = cast(lParam, POINTER(KBDLLHOOKSTRUCT)).contents
        vk = kb.vkCode
        is_down = wParam in (WM_KEYDOWN, WM_SYSKEYDOWN)
        is_up = wParam in (WM_KEYUP, WM_SYSKEYUP)

        if vk in (VK_LWIN, VK_RWIN):
            if is_down:
                win_down = True
            elif is_up:
                win_down = False

        # 制作者紧急退出键 F10：仅在蓝屏显示时有效
        if vk == VK_F10 and is_down and hwnd_bsod:
            if hwnd_main:
                user32.PostMessageW(hwnd_main, MSG_EXIT, 0, 0)
            return user32.CallNextHookEx(hook_id, nCode, wParam, lParam)

        if lockdown:
            if vk in (VK_LWIN, VK_RWIN, VK_R):
                # 放行 Win 和 R；检测到 Win+R 就解锁，让运行框浮到蓝屏之上
                if vk == VK_R and win_down and is_down and hwnd_main:
                    user32.PostMessageW(hwnd_main, MSG_UNLOCK, 0, 0)
                return user32.CallNextHookEx(hook_id, nCode, wParam, lParam)
            else:
                return 1  # 拦截其它所有按键
    return user32.CallNextHookEx(hook_id, nCode, wParam, lParam)


def install_hook():
    global hook_installed, hook_thread, _keyboard_proc, hook_id
    if hook_installed:
        return
    _keyboard_proc = HOOKPROC(_low_level_keyboard_proc)
    hook_thread = threading.Thread(target=_hook_run, daemon=True)
    hook_thread.start()
    # 给钩子线程一点时间完成安装
    hook_thread.join(timeout=0.2)
    if not hook_installed:
        user32.MessageBoxW(None,
                           "键盘钩子安装失败，蓝屏期间将无法锁定按键。\n"
                           "请以管理员身份运行，或检查杀毒软件拦截。",
                           "警告", MB_ICONERROR)


def _hook_run():
    global hook_id, hook_installed
    try:
        hook_id = user32.SetWindowsHookExW(WH_KEYBOARD_LL, _keyboard_proc, None, 0)
    except Exception:
        hook_id = None
    if not hook_id:
        hook_installed = False
        return
    hook_installed = True
    msg = MSG()
    while user32.GetMessageW(byref(msg), None, 0, 0) > 0:
        user32.TranslateMessage(byref(msg))
        user32.DispatchMessageW(byref(msg))


def uninstall_hook():
    global hook_installed, hook_id
    if hook_installed and hook_id:
        try:
            user32.UnhookWindowsHookEx(hook_id)
        except Exception:
            pass
        hook_id = None
    hook_installed = False


# 字体与绘图辅助
def _make_font(pt, weight=400, face="Microsoft YaHei"):
    hdc = user32.GetDC(0)
    dpi = gdi32.GetDeviceCaps(hdc, LOGPIXELSY)
    user32.ReleaseDC(0, hdc)
    h = -int(pt * dpi / 72)
    return gdi32.CreateFontW(h, 0, 0, 0, weight, 0, 0, 0, 0, 0, 0, 0, 0, face)


# 二维码
# 二维码内容用和真实蓝屏一样的网址，用 qrcode 库生成可扫描图案；
# 如果这个库用不了，就退化为随机图案，保证不崩溃。
QR_PAYLOAD = "https://www.windows.com/stopcode"
_QR_MATRIX = None
try:
    import qrcode as _qrcode
    _qr = _qrcode.QRCode(version=None,
                         error_correction=_qrcode.constants.ERROR_CORRECT_M,
                         box_size=1, border=1)
    _qr.add_data(QR_PAYLOAD)
    _qr.make(fit=True)
    _QR_MATRIX = _qr.get_matrix()   # list[list[bool]]，含 1 模块静区
except Exception:
    _QR_MATRIX = None


def _draw_qr(hdc, ox, oy, module):
    """绘制真实二维码：内容 = QR_PAYLOAD（与真实蓝屏一致，可扫描）。"""
    hbr_white = gdi32.CreateSolidBrush(rgb(255, 255, 255))
    hbr_black = gdi32.CreateSolidBrush(rgb(0, 0, 0))
    if _QR_MATRIX:
        n = len(_QR_MATRIX)
        total = module * n
        r = RECT(ox, oy, ox + total, oy + total)
        user32.FillRect(hdc, byref(r), hbr_white)
        for row in range(n):
            for col in range(n):
                if _QR_MATRIX[row][col]:
                    cell = RECT(ox + col * module, oy + row * module,
                                ox + (col + 1) * module, oy + (row + 1) * module)
                    user32.FillRect(hdc, byref(cell), hbr_black)
    else:
        # 降级：随机图案（仅在 qrcode 库缺失时）
        n = 25
        total = module * n
        r = RECT(ox, oy, ox + total, oy + total)
        user32.FillRect(hdc, byref(r), hbr_white)
        rnd = random.Random(20231104)
        for row in range(n):
            for col in range(n):
                finder = _is_finder(row, col, n)
                if finder is True or (finder is None and rnd.random() < 0.45):
                    cell = RECT(ox + col * module, oy + row * module,
                                ox + (col + 1) * module, oy + (row + 1) * module)
                    user32.FillRect(hdc, byref(cell), hbr_black)
    gdi32.DeleteObject(hbr_white)
    gdi32.DeleteObject(hbr_black)


def _is_finder(r, c, n=21):
    for (fr, fc) in [(0, 0), (0, n - 7), (n - 7, 0)]:
        if fr <= r < fr + 7 and fc <= c < fc + 7:
            lr, lc = r - fr, c - fc
            if lr in (0, 6) or lc in (0, 6):
                return True
            if 2 <= lr <= 4 and 2 <= lc <= 4:
                return True
            return False
    return None


# 控制面板
def _ctrl_create(hwnd):
    global hwnd_edit, hwnd_status, hwnd_note, hwnd_combo
    ft = _make_font(18, 700)
    fn = _make_font(12)
    fnn = _make_font(9)

    def ctrl(child_class, text, style, x, y, w, h, cid):
        return user32.CreateWindowExW(0, child_class, text, style,
                                      x, y, w, h, hwnd, c_void_p(cid), hinst, None)

    h = ctrl("STATIC", "电脑异常显示工具", WS_CHILD | WS_VISIBLE | SS_LEFT,
             20, 14, 440, 34, 204)
    user32.SendMessageW(h, WM_SETFONT, c_void_p(ft), c_void_p(1))
    h = ctrl("STATIC", "到点后全屏显示电脑异常仿真页面（仅显示，不破坏系统）",
             WS_CHILD | WS_VISIBLE | SS_LEFT, 20, 52, 440, 22, 205)
    user32.SendMessageW(h, WM_SETFONT, c_void_p(fn), c_void_p(1))

    # 异常类型选择（组合框）
    h = ctrl("STATIC", "异常类型：", WS_CHILD | WS_VISIBLE | SS_LEFT,
             20, 92, 110, 24, 206)
    user32.SendMessageW(h, WM_SETFONT, c_void_p(fn), c_void_p(1))
    hwnd_combo = ctrl("COMBOBOX", "",
                      WS_CHILD | WS_VISIBLE | CBS_DROPDOWNLIST |
                      CBS_HASSTRINGS | WS_VSCROLL | WS_TABSTOP,
                      140, 90, 230, 24, ID_TYPE)
    user32.SendMessageW(hwnd_combo, WM_SETFONT, c_void_p(fn), c_void_p(1))
    user32.SendMessageW(hwnd_combo, CB_ADDSTRING, 0, c_wchar_p("蓝屏效果"))
    user32.SendMessageW(hwnd_combo, CB_ADDSTRING, 0, c_wchar_p("违规外联"))
    user32.SendMessageW(hwnd_combo, CB_SETCURSEL, 0, 0)  # 默认：蓝屏效果

    # 触发时间
    h = ctrl("STATIC", "触发时间 (HH:MM)：", WS_CHILD | WS_VISIBLE | SS_LEFT,
             20, 130, 200, 24, 207)
    user32.SendMessageW(h, WM_SETFONT, c_void_p(fn), c_void_p(1))
    hwnd_edit = ctrl("EDIT", "14:30",
                     WS_CHILD | WS_VISIBLE | WS_BORDER | ES_LEFT |
                     ES_AUTOHSCROLL | WS_TABSTOP, 220, 128, 120, 24, 201)
    user32.SendMessageW(hwnd_edit, WM_SETFONT, c_void_p(fn), c_void_p(1))
    user32.SendMessageW(hwnd_edit, 0x00C5, c_void_p(5), c_void_p(0))  # EM_SETLIMITTEXT

    b1 = ctrl("BUTTON", "启动定时",
              WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON | WS_TABSTOP,
              20, 168, 130, 30, ID_START)
    user32.SendMessageW(b1, WM_SETFONT, c_void_p(fn), c_void_p(1))
    b2 = ctrl("BUTTON", "立即测试",
              WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON | WS_TABSTOP,
              170, 168, 130, 30, ID_TEST)
    user32.SendMessageW(b2, WM_SETFONT, c_void_p(fn), c_void_p(1))
    b3 = ctrl("BUTTON", "取消定时",
              WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON | WS_TABSTOP,
              320, 168, 130, 30, ID_CANCEL)
    user32.SendMessageW(b3, WM_SETFONT, c_void_p(fn), c_void_p(1))

    hwnd_status = ctrl("STATIC", status_text, WS_CHILD | WS_VISIBLE | SS_LEFT,
                       20, 214, 440, 24, 202)
    user32.SendMessageW(hwnd_status, WM_SETFONT, c_void_p(fn), c_void_p(1))

    hwnd_note = ctrl("EDIT", NOTE_TEXT,
                     WS_CHILD | WS_VISIBLE | WS_BORDER | ES_MULTILINE |
                     ES_READONLY | WS_VSCROLL | ES_LEFT,
                     20, 250, 440, 150, 203)
    user32.SendMessageW(hwnd_note, WM_SETFONT, c_void_p(fnn), c_void_p(1))


def _scheduler_active():
    return (scheduler_thread is not None and scheduler_thread.is_alive()
            and not scheduler_stop.is_set())


def start_schedule():
    global target_time, status_text, scheduler_thread
    buf = ctypes.create_unicode_buffer(32)
    user32.GetWindowTextW(hwnd_edit, buf, 32)
    t = buf.value.strip()
    try:
        hh, mm = map(int, t.split(":"))
        if not (0 <= hh <= 23 and 0 <= mm <= 59):
            raise ValueError
    except Exception:
        user32.MessageBoxW(hwnd_main, "请输入正确的时间，格式为 HH:MM，例如 14:30",
                           "格式错误", MB_ICONERROR)
        return
    now = datetime.datetime.now()
    target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if target <= now:
        target += datetime.timedelta(days=1)
    target_time = target
    scheduler_stop.clear()
    status_text = "已设定：%s 触发（若已过则顺延至明日）" % target.strftime("%Y-%m-%d %H:%M")
    user32.SetWindowTextW(hwnd_status, status_text)
    if scheduler_thread and scheduler_thread.is_alive():
        return
    scheduler_thread = threading.Thread(target=_scheduler_loop, daemon=True)
    scheduler_thread.start()


def _scheduler_loop():
    global status_text
    while not scheduler_stop.is_set():
        if target_time is None:
            return
        remaining = (target_time - datetime.datetime.now()).total_seconds()
        if remaining <= 0:
            user32.PostMessageW(hwnd_main, MSG_SHOW_BSOD, 0, 0)
            return
        m = int(remaining // 60)
        s = int(remaining % 60)
        status_text = "倒计时：%02d:%02d" % (m, s)
        user32.PostMessageW(hwnd_main, MSG_STATUS, 0, 0)
        scheduler_stop.wait(1)


def cancel_schedule():
    scheduler_stop.set()
    global status_text
    status_text = "已取消定时，回到待命"
    user32.SetWindowTextW(hwnd_status, status_text)


# 系统静音控制
# 蓝屏出现时把系统音频静音，F10 退出时恢复为原来的静音状态。
# 使用 IAudioEndpointVolume，纯 ctypes 调用 COM，无第三方依赖。
import uuid as _uuid_mod

class _GUID(ctypes.Structure):
    _fields_ = [("Data1", ctypes.c_uint32),
                ("Data2", ctypes.c_uint16),
                ("Data3", ctypes.c_uint16),
                ("Data4", ctypes.c_uint8 * 8)]

def _make_guid(s):
    u = _uuid_mod.UUID(s)
    d4 = (ctypes.c_uint8 * 8)(*u.bytes[8:16])
    return _GUID(u.fields[0], u.fields[1], u.fields[2], d4)

_CLSID_MMDEV_ENUM = _make_guid("BCDE0395-E52F-467C-8E3D-C4579291692E")
_IID_MMDEV_ENUM = _make_guid("A95664D2-9614-4F35-A746-DE8DB63617E6")
_IID_AEV = _make_guid("5CDF2C82-841E-4546-9722-0CF74078229A")
_CLASSCTX_ALL = 0x17

# 记下每台播放设备原来的静音与音量，退出时逐台恢复
_audio_saved = []


def _com_vtbl(p_iface, count):
    # COM 接口指针指向的是虚表指针，要先解一层引用才是函数表
    return ctypes.cast(p_iface,
        POINTER(POINTER(c_void_p * count))).contents.contents


def _audio_log(text):
    # 把静音过程写到临时目录，方便排查；写失败不影响主流程
    try:
        import os
        path = os.path.join(os.environ.get('TEMP', ''), 'bsod_audio.log')
        with open(path, 'a', encoding='utf-8') as f:
            f.write(datetime.datetime.now().strftime('%H:%M:%S ') + text + '\n')
    except Exception:
        pass


def _all_volumes():
    # 取出所有正在使用的播放设备的音量接口，不能只动默认设备
    try:
        ole32 = ctypes.windll.ole32
        ole32.CoInitialize.argtypes = [c_void_p]
        ole32.CoInitialize.restype = c_long
        r = ole32.CoInitialize(None)
        if r < 0 and r != -2147417850:
            return []
        ole32.CoCreateInstance.argtypes = [_GUID, c_void_p, c_uint, _GUID, c_void_p]
        ole32.CoCreateInstance.restype = c_long
        p_enum = c_void_p()
        hr = ole32.CoCreateInstance(_CLSID_MMDEV_ENUM, None, _CLASSCTX_ALL,
                                    _IID_MMDEV_ENUM, byref(p_enum))
        if hr < 0 or not p_enum:
            _audio_log('创建设备枚举器失败')
            return []

        ev = _com_vtbl(p_enum, 8)
        # IMMDeviceEnumerator 序号 3 是 EnumAudioEndpoints，4 是 GetDefaultAudioEndpoint
        enum_dev = ctypes.CFUNCTYPE(c_long, c_void_p, c_uint, c_uint,
                                    POINTER(c_void_p))(ev[3])
        p_col = c_void_p()
        devices = []
        # eRender=0，DEVICE_STATE_ACTIVE=1
        hr = enum_dev(p_enum, 0, 1, byref(p_col))
        if hr >= 0 and p_col:
            cv = _com_vtbl(p_col, 8)
            get_count = ctypes.CFUNCTYPE(c_long, c_void_p, POINTER(c_uint))(cv[3])
            item = ctypes.CFUNCTYPE(c_long, c_void_p, c_uint,
                                    POINTER(c_void_p))(cv[4])
            n = c_uint()
            if get_count(p_col, byref(n)) >= 0:
                for i in range(n.value):
                    d = c_void_p()
                    if item(p_col, i, byref(d)) >= 0 and d:
                        devices.append(d)
        if not devices:
            # 枚举不到就退回默认设备
            get_def = ctypes.CFUNCTYPE(c_long, c_void_p, c_uint, c_uint,
                                       POINTER(c_void_p))(ev[4])
            d = c_void_p()
            if get_def(p_enum, 0, 0, byref(d)) >= 0 and d:
                devices.append(d)

        # IMMDevice 序号 3 是 Activate
        activate = ctypes.CFUNCTYPE(c_long, c_void_p, _GUID, c_uint,
                                    c_void_p, POINTER(c_void_p))
        out = []
        for d in devices:
            try:
                dv = _com_vtbl(d, 8)
                pv = c_void_p()
                if activate(dv[3])(d, _IID_AEV, _CLASSCTX_ALL, None, byref(pv)) >= 0 and pv:
                    out.append(pv)
            except Exception:
                pass
        return out
    except Exception:
        return []


def mute_on():
    # 异常页面出现时，把所有播放设备都静音并记下原状态
    global _audio_saved
    _audio_saved = []
    vols = _all_volumes()
    _audio_log('mute_on 找到 %d 个播放设备' % len(vols))
    for pv in vols:
        try:
            # IAudioEndpointVolume 虚表：7 设主音量，9 读主音量，14 设静音，15 读静音
            vt = _com_vtbl(pv, 24)
            get_mute = ctypes.CFUNCTYPE(c_long, c_void_p, POINTER(c_int))(vt[15])
            set_mute = ctypes.CFUNCTYPE(c_long, c_void_p, c_int, c_void_p)(vt[14])
            get_vol = ctypes.CFUNCTYPE(c_long, c_void_p, POINTER(c_float))(vt[9])
            set_vol = ctypes.CFUNCTYPE(c_long, c_void_p, c_float, c_void_p)(vt[7])
            b = c_int()
            v = c_float()
            get_mute(pv, byref(b))
            get_vol(pv, byref(v))
            _audio_saved.append((pv, b.value, v.value))
            # 静音标志和主音量都压下去，双保险
            set_mute(pv, 1, None)
            set_vol(pv, c_float(0.0), None)
            cb = c_int()
            cv2 = c_float()
            get_mute(pv, byref(cb))
            get_vol(pv, byref(cv2))
            _audio_log('  原 mute=%s vol=%.3f -> 现在 mute=%s vol=%.3f'
                       % (b.value, v.value, cb.value, cv2.value))
        except Exception:
            pass


def mute_restore():
    # 退出异常页面时，把每台设备的声音恢复成原来的样子
    global _audio_saved
    if not _audio_saved:
        return
    _audio_log('mute_restore 恢复 %d 个设备' % len(_audio_saved))
    for pv, om, ov in _audio_saved:
        try:
            vt = _com_vtbl(pv, 24)
            set_mute = ctypes.CFUNCTYPE(c_long, c_void_p, c_int, c_void_p)(vt[14])
            set_vol = ctypes.CFUNCTYPE(c_long, c_void_p, c_float, c_void_p)(vt[7])
            set_vol(pv, c_float(ov), None)
            set_mute(pv, om, None)
        except Exception:
            pass
    _audio_saved = []


def show_anomaly(atype=None):
    """显示异常全屏页面。atype 可强制指定 'bsod' / 'connect'，
    否则按组合框当前选择决定（默认蓝屏效果）。"""
    global lockdown, hwnd_bsod, anomaly_type
    if atype is not None:
        anomaly_type = atype
    elif hwnd_combo:
        idx = user32.SendMessageW(hwnd_combo, CB_GETCURSEL, 0, 0)
        anomaly_type = 'connect' if idx == 1 else 'bsod'
    if hwnd_bsod:
        return
    lockdown = True
    mute_on()  # 异常页面出现即静音，退出时会恢复
    user32.ShowWindow(hwnd_main, SW_HIDE)
    cx = user32.GetSystemMetrics(SM_CXSCREEN)
    cy = user32.GetSystemMetrics(SM_CYSCREEN)
    cls = "BSOD" if anomaly_type == 'bsod' else "ILLECONN"
    hwnd_bsod = user32.CreateWindowExW(WS_EX_TOPMOST, cls, None,
                                       WS_POPUP | WS_VISIBLE, 0, 0, cx, cy,
                                       None, None, hinst, None)
    user32.SetWindowPos(hwnd_bsod, HWND_TOPMOST, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)


def unlock():
    global lockdown, overlay_enabled, unlocked
    # Win+R 之后：蓝屏继续全屏，解除键盘锁定方便输入命令，
    # 只允许运行框和 cmd 浮在蓝屏上面，只有 F10 能退出。
    lockdown = False
    unlocked = True
    overlay_enabled = True
    _start_overlay()


def _start_overlay():
    global _overlay_thread
    if _overlay_thread and _overlay_thread.is_alive():
        return
    _overlay_thread = threading.Thread(target=_overlay_run, daemon=True)
    _overlay_thread.start()


def _enum_overlay_proc(hwnd, lparam):
    if not user32.IsWindowVisible(hwnd):
        return 1
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    cls = buf.value
    title = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(hwnd, title, 256)
    t = title.value
    is_run = (cls == "#32770") and (t in ("运行", "Run"))
    is_cmd = cls in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS")
    if is_run or is_cmd:
        # 让“运行”与 cmd 始终位于蓝屏（topmost）之上
        user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
    return 1


def _overlay_run():
    global overlay_enabled
    proc = WNDENUMPROC(_enum_overlay_proc)
    while overlay_enabled and hwnd_bsod:
        try:
            user32.EnumWindows(proc, 0)
        except Exception:
            pass
        time.sleep(0.2)


def cleanup():
    global lockdown, overlay_enabled
    scheduler_stop.set()
    lockdown = False
    overlay_enabled = False
    mute_restore()  # 恢复蓝屏前的声音
    uninstall_hook()
    if hwnd_bsod:
        try:
            user32.DestroyWindow(hwnd_bsod)
        except Exception:
            pass


def ctrl_wndproc(hwnd, msg, wParam, lParam):
    if msg == WM_CREATE:
        _ctrl_create(hwnd)
        return 0
    if msg == WM_COMMAND:
        cid = wParam & 0xFFFF
        notify = (wParam >> 16) & 0xFFFF
        if notify == 0:
            if cid == ID_START:
                start_schedule()
            elif cid == ID_TEST:
                show_anomaly()
            elif cid == ID_CANCEL:
                cancel_schedule()
        return 0
    if msg == WM_CLOSE:
        # 定时进行中：点右上角关闭 → 最小化到托盘，定时继续运行（不退出）。
        if _scheduler_active():
            _tray_add(hwnd)
            user32.ShowWindow(hwnd, SW_HIDE)
            return 0
        # 无定时：正常退出。
        _tray_remove()
        cleanup()
        user32.DestroyWindow(hwnd)
        return 0
    if msg == WM_TRAYICON:
        if lParam == WM_RBUTTONUP:
            cmd = _tray_menu(hwnd)
            if cmd == ID_TRAY_SHOW:
                user32.ShowWindow(hwnd, SW_RESTORE)
                user32.SetForegroundWindow(hwnd)
                _tray_remove()
            elif cmd == ID_TRAY_EXIT:
                _tray_remove()
                cleanup()
                user32.DestroyWindow(hwnd)
            return 0
        if lParam == WM_LBUTTONDBLCLK:
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)
            _tray_remove()
            return 0
        return 0
    if msg == WM_QUERYENDSESSION:
        mute_restore()  # 关机/注销前尽量恢复声音，避免静音残留
        return 1
    if msg == WM_DESTROY:
        _tray_remove()
        user32.PostQuitMessage(0)
        return 0
    if msg == MSG_UNLOCK:
        unlock()
        return 0
    if msg == MSG_EXIT:
        cleanup()
        user32.DestroyWindow(hwnd)
        return 0
    if msg == MSG_SHOW_BSOD:
        show_anomaly()
        return 0
    if msg == MSG_STATUS:
        user32.SetWindowTextW(hwnd_status, status_text)
        return 0
    return user32.DefWindowProcW(hwnd, msg, wParam, lParam)


# 蓝屏页面
def _bsod_create(hwnd):
    global bsod_pct, bsod_unlocked
    bsod_pct = random.randint(0, 4)
    bsod_unlocked = False
    hdc = user32.GetDC(0)
    dpi = gdi32.GetDeviceCaps(hdc, LOGPIXELSY)
    cy = user32.GetSystemMetrics(SM_CYSCREEN)
    s = max(0.6, min(1.6, cy / 1080.0))   # 按屏幕高度缩放字号，避免重叠
    user32.ReleaseDC(0, hdc)

    def f(pt, weight=400):
        h = -int(pt * s * dpi / 72)
        return gdi32.CreateFontW(h, 0, 0, 0, weight, 0, 0, 0, 0, 0, 0, 0, 0, "Segoe UI")

    bsod_fonts['face'] = f(85, 700)    # :( 表情
    bsod_fonts['body'] = f(18)          # 主说明文字
    bsod_fonts['prog'] = f(15)          # 进度百分比
    bsod_fonts['info'] = f(12)          # 访问/停止码说明
    user32.SetTimer(hwnd, 1, 450, None)


def _bsod_paint(hwnd):
    global bsod_pct
    ps = PAINTSTRUCT()
    hdc = user32.BeginPaint(hwnd, byref(ps))
    rect = RECT()
    user32.GetClientRect(hwnd, byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    # 双缓冲：先在内存里画好，再一次性贴到屏幕，避免闪烁
    memdc = gdi32.CreateCompatibleDC(hdc)
    hbmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    old = gdi32.SelectObject(memdc, hbmp)

    # 蓝色背景（颜色是按 BGR 顺序存的）
    hbr = gdi32.CreateSolidBrush(rgb(0, 120, 215))
    r0 = RECT(0, 0, w, h)
    user32.FillRect(memdc, byref(r0), hbr)
    gdi32.DeleteObject(hbr)
    gdi32.SetBkMode(memdc, TRANSPARENT)
    gdi32.SetTextColor(memdc, rgb(255, 255, 255))

    margin = int(w * 0.07)
    maxw = int(w * 0.80)
    x = margin
    y = int(h * 0.14)

    def draw_block(font, text, gap, maxwidth=maxw):
        nonlocal y
        gdi32.SelectObject(memdc, font)
        rr = RECT(x, y, x + maxwidth, y)
        # 先用 DT_CALCRECT 量出实际高度，再真正绘制，保证各块不重叠
        user32.DrawTextW(memdc, text, -1, byref(rr), DT_CALCRECT | DT_LEFT | DT_WORDBREAK)
        user32.DrawTextW(memdc, text, -1, byref(rr), DT_LEFT | DT_WORDBREAK)
        y = rr.bottom + gap

    draw_block(bsod_fonts['face'], ":( ", int(h * 0.05))
    draw_block(bsod_fonts['body'], BODY_TEXT, int(h * 0.07))
    draw_block(bsod_fonts['prog'], "%d%% complete" % bsod_pct, int(h * 0.07))

    # 左下角画二维码，紧挨着的右边是说明文字，两者顶端对齐
    qr_n = len(_QR_MATRIX) if _QR_MATRIX else 25
    qr_total = int(min(w, h) * 0.13)     # 二维码整体边长（含静区），与图片大小相近
    qr_mod = max(2, qr_total // qr_n)
    qr_x = margin
    qr_y = h - qr_total - int(h * 0.16)   # 上移，距底部留出更大空白
    _draw_qr(memdc, qr_x, qr_y, qr_mod)

    info_x = qr_x + qr_total + int(w * 0.02)
    gdi32.SelectObject(memdc, bsod_fonts['info'])
    rr = RECT(info_x, qr_y, x + maxw, qr_y)
    user32.DrawTextW(memdc, INFO_TEXT, -1, byref(rr), DT_CALCRECT | DT_LEFT | DT_WORDBREAK)
    user32.DrawTextW(memdc, INFO_TEXT, -1, byref(rr), DT_LEFT | DT_WORDBREAK)

    # 一次性贴到屏幕
    gdi32.BitBlt(hdc, 0, 0, w, h, memdc, 0, 0, SRCCOPY)
    gdi32.SelectObject(memdc, old)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(memdc)
    user32.EndPaint(hwnd, byref(ps))


def bsod_wndproc(hwnd, msg, wParam, lParam):
    if msg == WM_CREATE:
        _bsod_create(hwnd)
        return 0
    if msg == WM_ERASEBKGND:
        # 自己用蓝色擦背景，避免默认白底闪烁
        rect = RECT()
        user32.GetClientRect(hwnd, byref(rect))
        hbr = gdi32.CreateSolidBrush(rgb(0, 120, 215))
        user32.FillRect(wParam, byref(rect), hbr)
        gdi32.DeleteObject(hbr)
        return 1
    if msg == WM_PAINT:
        _bsod_paint(hwnd)
        return 0
    if msg == WM_TIMER:
        global bsod_pct
        if wParam == 1:
            if bsod_pct < 100:
                bsod_pct += random.randint(1, 3)
                if bsod_pct > 100:
                    bsod_pct = 100
            user32.InvalidateRect(hwnd, None, 0)
        return 0
    if msg == WM_CLOSE:
        return 0  # 禁止关闭
    if msg == WM_SYSCOMMAND:
        if (wParam & 0xFFF0) == SC_CLOSE:
            return 0
        return user32.DefWindowProcW(hwnd, msg, wParam, lParam)
    if msg == WM_DESTROY:
        global hwnd_bsod, bsod_unlocked
        user32.KillTimer(hwnd, 1)
        for f in bsod_fonts.values():
            try:
                gdi32.DeleteObject(f)
            except Exception:
                pass
        bsod_fonts.clear()
        hwnd_bsod = None
        bsod_unlocked = False
        bsod_pct = 0
        return 0
    return user32.DefWindowProcW(hwnd, msg, wParam, lParam)


# 违规外联页面
def _connect_create(hwnd):
    global connect_fonts
    hdc = user32.GetDC(0)
    dpi = gdi32.GetDeviceCaps(hdc, LOGPIXELSY)
    cy = user32.GetSystemMetrics(SM_CYSCREEN)
    s = max(0.6, min(1.6, cy / 1080.0))   # 按屏幕高度缩放字号，避免重叠
    user32.ReleaseDC(0, hdc)

    def f(pt, weight=400, face="Microsoft YaHei"):
        h = -int(pt * s * dpi / 72)
        return gdi32.CreateFontW(h, 0, 0, 0, weight, 0, 0, 0, 0, 0, 0, 0, 0, face)

    connect_fonts['main'] = f(44, 700)   # 主警示两行（居中大字）
    connect_fonts['attr'] = f(18, 400)   # 右下角落款两行（小字）


def _connect_paint(hwnd):
    ps = PAINTSTRUCT()
    hdc = user32.BeginPaint(hwnd, byref(ps))
    rect = RECT()
    user32.GetClientRect(hwnd, byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    # 双缓冲，避免闪烁
    memdc = gdi32.CreateCompatibleDC(hdc)
    hbmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    old = gdi32.SelectObject(memdc, hbmp)

    # 蓝底（和蓝屏同一个蓝）
    hbr = gdi32.CreateSolidBrush(rgb(0, 120, 215))
    r0 = RECT(0, 0, w, h)
    user32.FillRect(memdc, byref(r0), hbr)
    gdi32.DeleteObject(hbr)
    gdi32.SetBkMode(memdc, TRANSPARENT)
    gdi32.SetTextColor(memdc, rgb(255, 255, 255))

    margin = int(w * 0.07)

    # 上半部居中两行主警示文字
    # 先用 DT_CALCRECT 量出文字高度（此时 right 会被缩成文字宽度），
    # 量完必须把 right 改回整行宽度，否则居中/右对齐就失效了。
    gdi32.SelectObject(memdc, connect_fonts['main'])
    main_y = int(h * 0.30)
    mr = RECT(margin, main_y, w - margin, main_y)
    user32.DrawTextW(memdc, CONNECT_MAIN, -1, byref(mr),
                     DT_CALCRECT | DT_LEFT | DT_WORDBREAK)
    mr.right = w - margin
    user32.DrawTextW(memdc, CONNECT_MAIN, -1, byref(mr),
                     DT_CENTER | DT_WORDBREAK)

    # 右下角落款：同样先量高度，再把 right 改回整行宽度，绘制时右对齐
    gdi32.SelectObject(memdc, connect_fonts['attr'])
    ar = RECT(int(w * 0.30), int(h * 0.82), w - margin, int(h * 0.82))
    user32.DrawTextW(memdc, CONNECT_ATTR, -1, byref(ar),
                     DT_CALCRECT | DT_LEFT | DT_WORDBREAK)
    ar.right = w - margin
    user32.DrawTextW(memdc, CONNECT_ATTR, -1, byref(ar),
                     DT_RIGHT | DT_WORDBREAK)

    gdi32.BitBlt(hdc, 0, 0, w, h, memdc, 0, 0, SRCCOPY)
    gdi32.SelectObject(memdc, old)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(memdc)
    user32.EndPaint(hwnd, byref(ps))


def connect_wndproc(hwnd, msg, wParam, lParam):
    if msg == WM_CREATE:
        _connect_create(hwnd)
        return 0
    if msg == WM_ERASEBKGND:
        rect = RECT()
        user32.GetClientRect(hwnd, byref(rect))
        hbr = gdi32.CreateSolidBrush(rgb(0, 120, 215))
        user32.FillRect(wParam, byref(rect), hbr)
        gdi32.DeleteObject(hbr)
        return 1
    if msg == WM_PAINT:
        _connect_paint(hwnd)
        return 0
    if msg == WM_CLOSE:
        return 0  # 禁止关闭
    if msg == WM_SYSCOMMAND:
        if (wParam & 0xFFF0) == SC_CLOSE:
            return 0
        return user32.DefWindowProcW(hwnd, msg, wParam, lParam)
    if msg == WM_DESTROY:
        global hwnd_bsod
        for f in connect_fonts.values():
            try:
                gdi32.DeleteObject(f)
            except Exception:
                pass
        connect_fonts.clear()
        hwnd_bsod = None
        return 0
    return user32.DefWindowProcW(hwnd, msg, wParam, lParam)


# 入口
def main():
    # 注：故意不调用 SetProcessDPIAware。窗口/控件坐标与字体均在 96 DPI 逻辑像素下设计，
    # 交由 Windows 的 DPI 虚拟化把整个窗口等比放大，避免高分屏上字体放大而控件不变导致的裁切。
    global hinst, ctrl_cb, bsod_cb, conn_cb, hwnd_main
    hinst = kernel32.GetModuleHandleW(None)

    ctrl_cb = WNDPROC(ctrl_wndproc)
    bsod_cb = WNDPROC(bsod_wndproc)
    conn_cb = WNDPROC(connect_wndproc)

    wc1 = WNDCLASSEXW()
    wc1.cbSize = sizeof(WNDCLASSEXW)
    wc1.style = CS_HREDRAW | CS_VREDRAW
    wc1.lpfnWndProc = ctrl_cb
    wc1.hInstance = hinst
    wc1.hbrBackground = c_void_p(COLOR_BTNFACE + 1)
    wc1.hCursor = user32.LoadCursorW(None, c_void_p(32512))  # IDC_ARROW
    wc1.lpszClassName = "CtrlPanel"
    user32.RegisterClassExW(byref(wc1))

    wc2 = WNDCLASSEXW()
    wc2.cbSize = sizeof(WNDCLASSEXW)
    wc2.style = CS_HREDRAW | CS_VREDRAW
    wc2.lpfnWndProc = bsod_cb
    wc2.hInstance = hinst
    wc2.hbrBackground = c_void_p(COLOR_BTNFACE + 1)  # 仅作占位，实际由 WM_ERASEBKGND 填蓝
    wc2.hCursor = user32.LoadCursorW(None, c_void_p(32512))
    wc2.lpszClassName = "BSOD"
    user32.RegisterClassExW(byref(wc2))

    wc3 = WNDCLASSEXW()
    wc3.cbSize = sizeof(WNDCLASSEXW)
    wc3.style = CS_HREDRAW | CS_VREDRAW
    wc3.lpfnWndProc = conn_cb
    wc3.hInstance = hinst
    wc3.hbrBackground = c_void_p(COLOR_BTNFACE + 1)  # 仅作占位，实际由 WM_ERASEBKGND 填蓝
    wc3.hCursor = user32.LoadCursorW(None, c_void_p(32512))
    wc3.lpszClassName = "ILLECONN"
    user32.RegisterClassExW(byref(wc3))

    install_hook()

    cx = user32.GetSystemMetrics(SM_CXSCREEN)
    cy = user32.GetSystemMetrics(SM_CYSCREEN)
    main_style = WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX | WS_VISIBLE
    hwnd_main = user32.CreateWindowExW(0, "CtrlPanel", "电脑异常显示工具",
                                       main_style, (cx - 480) // 2,
                                       (cy - 470) // 2, 480, 470,
                                       None, None, hinst, None)
    user32.UpdateWindow(hwnd_main)

    msg = MSG()
    while user32.GetMessageW(byref(msg), None, 0, 0) > 0:
        user32.TranslateMessage(byref(msg))
        user32.DispatchMessageW(byref(msg))
    uninstall_hook()


def audio_check():
    # 单独检查静音是否正常，不进入主界面
    import os
    gm = ctypes.CFUNCTYPE(c_long, c_void_p, POINTER(c_int))
    gv = ctypes.CFUNCTYPE(c_long, c_void_p, POINTER(c_float))

    def snap(vols):
        out = []
        for pv in vols:
            try:
                vt = _com_vtbl(pv, 24)
                b = c_int()
                v = c_float()
                gm(vt[15])(pv, byref(b))
                gv(vt[9])(pv, byref(v))
                out.append((b.value, round(v.value, 2)))
            except Exception:
                out.append(('?', '?'))
        return out

    vols = _all_volumes()
    before = snap(vols)
    mute_on()
    after = snap(vols)
    mute_restore()
    back = snap(vols)
    ok = (len(vols) > 0
          and all(x[0] == 1 and x[1] == 0 for x in after)
          and back == before)
    log = os.path.join(os.environ.get('TEMP', ''), 'bsod_audio.log')
    _audio_log('自检 ok=%s before=%s after=%s back=%s' % (ok, before, after, back))
    text = ("播放设备数：%d\n\n静音前：%s\n静音后：%s\n退出恢复后：%s\n\n结论：%s\n\n日志：%s"
            % (len(vols), before, after, back,
               "正常，异常页面会静音、退出会恢复" if ok else "异常，请把日志发给作者",
               log))
    user32.MessageBoxW(None, text, "音频自检", 0x40)


if __name__ == "__main__":
    try:
        import sys
        if len(sys.argv) > 1 and sys.argv[1].lower() in (
                '/audio-check', '--audio-check', '-audio-check'):
            audio_check()
        else:
            main()
    except Exception as e:
        try:
            user32.MessageBoxW(None, "启动失败：\n%s" % e, "错误", MB_ICONERROR)
        except Exception:
            pass
