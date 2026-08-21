import ctypes
import ctypes.wintypes as wintypes

import win32api

# Windows hook constants
WH_KEYBOARD_LL = 13
WH_MOUSE_LL = 14

# Keyboard message constants
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105

# Mouse message constants
WM_LBUTTONDOWN = 0x0201
WM_RBUTTONDOWN = 0x0204
WM_MBUTTONDOWN = 0x0207

# Virtual key codes for mouse buttons
VK_LBUTTON = 0x01
VK_RBUTTON = 0x02
VK_MBUTTON = 0x04


class KBDLLHOOKSTRUCT(ctypes.Structure):
    """Keyboard low-level hook structure."""
    _fields_ = [
        ("vkCode", wintypes.DWORD),
        ("scanCode", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_void_p),  # ULONG_PTR = pointer-sized
    ]


# Callback function type
HOOKPROC = ctypes.WINFUNCTYPE(
    ctypes.c_long,
    ctypes.c_int,
    wintypes.WPARAM,
    wintypes.LPARAM,
)

# Configure SetWindowsHookExW for 64-bit compatibility
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.SetWindowsHookExW.restype = ctypes.c_void_p
_user32.SetWindowsHookExW.argtypes = [
    ctypes.c_int,     # idHook
    HOOKPROC,         # lpfn
    ctypes.c_void_p,  # hmod
    wintypes.DWORD,   # dwThreadId
]
_user32.UnhookWindowsHookEx.restype = wintypes.BOOL
_user32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
_user32.CallNextHookEx.restype = ctypes.c_long
_user32.CallNextHookEx.argtypes = [
    ctypes.c_void_p, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM,
]
_user32.SetWindowPos.restype = wintypes.BOOL
_user32.SetWindowPos.argtypes = [
    wintypes.HWND,   # hWnd
    wintypes.HWND,   # hWndInsertAfter
    ctypes.c_int,    # X
    ctypes.c_int,    # Y
    ctypes.c_int,    # cx
    ctypes.c_int,    # cy
    ctypes.c_uint,   # uFlags
]


class WindowsHooks:
    """Manages Windows low-level keyboard and mouse hooks via ctypes."""

    def __init__(self):
        self._kb_hook = None
        self._ms_hook = None
        self._key_callback = None   # Must hold reference to prevent GC
        self._mouse_callback = None  # Must hold reference to prevent GC
        self._key_handler = None
        self._mouse_handler = None

    def install(self, key_callback, mouse_callback):
        """Install keyboard and mouse hooks.

        Args:
            key_callback: Called with (vk_code: int, is_down: bool)
            mouse_callback: Called with (button_vk: int)
        """
        if self._kb_hook is not None:
            return  # Already installed

        self._key_handler = key_callback
        self._mouse_handler = mouse_callback

        # IMPORTANT: WINFUNCTYPE callbacks must wrap plain closures, NOT bound methods.
        key_handler = self._key_handler
        mouse_handler = self._mouse_handler

        def _kb_proc(n_code, w_param, l_param):
            if n_code >= 0:
                if w_param in (WM_KEYDOWN, WM_SYSKEYDOWN):
                    kb = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    key_handler(kb.vkCode, True)
                elif w_param in (WM_KEYUP, WM_SYSKEYUP):
                    kb = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    key_handler(kb.vkCode, False)
            return _user32.CallNextHookEx(None, n_code, w_param, l_param)

        def _ms_proc(n_code, w_param, l_param):
            if n_code >= 0:
                if w_param == WM_LBUTTONDOWN:
                    mouse_handler(VK_LBUTTON)
                elif w_param == WM_RBUTTONDOWN:
                    mouse_handler(VK_RBUTTON)
                elif w_param == WM_MBUTTONDOWN:
                    mouse_handler(VK_MBUTTON)
            return _user32.CallNextHookEx(None, n_code, w_param, l_param)

        # Store as instance attributes to prevent GC
        self._key_callback = HOOKPROC(_kb_proc)
        self._mouse_callback = HOOKPROC(_ms_proc)

        # Use win32api.GetModuleHandle to get a proper integer handle
        # (ctypes.windll.kernel32.GetModuleHandleW returns a ctypes object
        # that causes SetWindowsHookExW to fail with error 126 on Python 3.14)
        h_inst = win32api.GetModuleHandle(None)

        self._kb_hook = _user32.SetWindowsHookExW(
            WH_KEYBOARD_LL, self._key_callback, h_inst, 0
        )
        self._ms_hook = _user32.SetWindowsHookExW(
            WH_MOUSE_LL, self._mouse_callback, h_inst, 0
        )

    def uninstall(self):
        """Remove keyboard and mouse hooks."""
        if self._kb_hook is not None:
            _user32.UnhookWindowsHookEx(self._kb_hook)
            self._kb_hook = None
        if self._ms_hook is not None:
            _user32.UnhookWindowsHookEx(self._ms_hook)
            self._ms_hook = None
        self._key_callback = None
        self._mouse_callback = None
