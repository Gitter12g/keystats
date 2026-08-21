# Windows Virtual Key code constants
VK_LBUTTON = 0x01
VK_RBUTTON = 0x02
VK_MBUTTON = 0x04
VK_BACK = 0x08
VK_TAB = 0x09
VK_RETURN = 0x0D
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12  # Alt
VK_PAUSE = 0x13
VK_CAPITAL = 0x14  # CapsLock
VK_ESCAPE = 0x1B
VK_SPACE = 0x20
VK_PRIOR = 0x21  # PageUp
VK_NEXT = 0x22   # PageDown
VK_END = 0x23
VK_HOME = 0x24
VK_LEFT = 0x25
VK_UP = 0x26
VK_RIGHT = 0x27
VK_DOWN = 0x28
VK_SNAPSHOT = 0x2C  # PrtSc
VK_INSERT = 0x2D
VK_DELETE = 0x2E
VK_LWIN = 0x5B
VK_RWIN = 0x5C
VK_APPS = 0x5D  # Menu
VK_NUMPAD0 = 0x60
VK_NUMPAD1 = 0x61
VK_NUMPAD2 = 0x62
VK_NUMPAD3 = 0x63
VK_NUMPAD4 = 0x64
VK_NUMPAD5 = 0x65
VK_NUMPAD6 = 0x66
VK_NUMPAD7 = 0x67
VK_NUMPAD8 = 0x68
VK_NUMPAD9 = 0x69
VK_MULTIPLY = 0x6A
VK_ADD = 0x6B
VK_SEPARATOR = 0x6C  # Num,
VK_SUBTRACT = 0x6D
VK_DECIMAL = 0x6E
VK_DIVIDE = 0x6F
VK_F1 = 0x70
VK_F24 = 0x87
VK_NUMLOCK = 0x90
VK_SCROLL = 0x91
VK_LSHIFT = 0xA0
VK_RSHIFT = 0xA1
VK_LCONTROL = 0xA2
VK_RCONTROL = 0xA3
VK_LMENU = 0xA4
VK_RMENU = 0xA5
VK_OEM_1 = 0xBA      # ;
VK_OEM_2 = 0xBF      # /
VK_OEM_3 = 0xC0      # `
VK_OEM_4 = 0xDB      # [
VK_OEM_5 = 0xDC      # backslash
VK_OEM_6 = 0xDD      # ]
VK_OEM_7 = 0xDE      # '
VK_OEM_102 = 0xE2    # backslash (extra)
VK_OEM_COMMA = 0xBC  # ,
VK_OEM_PERIOD = 0xBE # .
VK_OEM_MINUS = 0xBD  # -
VK_OEM_PLUS = 0xBB   # =
VK_BROWSER_BACK = 0xA6
VK_BROWSER_FORWARD = 0xA7
VK_BROWSER_REFRESH = 0xA8
VK_BROWSER_SEARCH = 0xAA
VK_BROWSER_HOME = 0xAC
VK_VOLUME_MUTE = 0xAD
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_STOP = 0xB2
VK_MEDIA_PLAY_PAUSE = 0xB3


# vkCode -> display name mapping
VK_TO_NAME = {
    VK_SPACE: "Space",
    VK_RETURN: "Enter",
    VK_TAB: "Tab",
    VK_ESCAPE: "Esc",
    VK_BACK: "Backspace",
    VK_DELETE: "Delete",
    VK_INSERT: "Insert",
    VK_HOME: "Home",
    VK_END: "End",
    VK_PRIOR: "PageUp",
    VK_NEXT: "PageDown",
    VK_LEFT: "\u2190",
    VK_RIGHT: "\u2192",
    VK_UP: "\u2191",
    VK_DOWN: "\u2193",
    VK_SHIFT: "Shift",
    VK_LSHIFT: "LShift",
    VK_RSHIFT: "RShift",
    VK_CONTROL: "Ctrl",
    VK_LCONTROL: "LCtrl",
    VK_RCONTROL: "RCtrl",
    VK_MENU: "Alt",
    VK_LMENU: "LAlt",
    VK_RMENU: "RAlt",
    VK_CAPITAL: "CapsLock",
    VK_NUMLOCK: "NumLock",
    VK_SCROLL: "ScrollLock",
    VK_LWIN: "LWin",
    VK_RWIN: "RWin",
    VK_SNAPSHOT: "PrtSc",
    VK_PAUSE: "Pause",
    VK_DECIMAL: "Num.",
    VK_MULTIPLY: "Num*",
    VK_ADD: "Num+",
    VK_SUBTRACT: "Num-",
    VK_DIVIDE: "Num/",
    VK_SEPARATOR: "Num,",
    VK_OEM_COMMA: ",",
    VK_OEM_PERIOD: ".",
    VK_OEM_MINUS: "-",
    VK_OEM_PLUS: "=",
    VK_OEM_1: ";",
    VK_OEM_2: "/",
    VK_OEM_3: "`",
    VK_OEM_4: "[",
    VK_OEM_5: "\\",
    VK_OEM_6: "]",
    VK_OEM_7: "'",
    VK_OEM_102: "\\",
    VK_APPS: "Menu",
    VK_BROWSER_BACK: "Back",
    VK_BROWSER_FORWARD: "Forward",
    VK_BROWSER_REFRESH: "Refresh",
    VK_BROWSER_SEARCH: "Search",
    VK_BROWSER_HOME: "HomePg",
    VK_VOLUME_MUTE: "Mute",
    VK_VOLUME_DOWN: "Vol-",
    VK_VOLUME_UP: "Vol+",
    VK_MEDIA_NEXT_TRACK: "Next",
    VK_MEDIA_PREV_TRACK: "Prev",
    VK_MEDIA_STOP: "Stop",
    VK_MEDIA_PLAY_PAUSE: "Play",
}

# display name -> vkCode reverse mapping
NAME_TO_VK = {v: k for k, v in VK_TO_NAME.items()}


def key_name(vk_code: int) -> str:
    """Convert a virtual key code to its display name."""
    # A-Z
    if 0x41 <= vk_code <= 0x5A:
        return chr(vk_code)
    # 0-9
    if 0x30 <= vk_code <= 0x39:
        return chr(vk_code)
    # Numpad 0-9
    if VK_NUMPAD0 <= vk_code <= VK_NUMPAD9:
        return f"Num{vk_code - VK_NUMPAD0}"
    # F1-F24
    if VK_F1 <= vk_code <= VK_F24:
        return f"F{vk_code - VK_F1 + 1}"
    # Lookup table
    name = VK_TO_NAME.get(vk_code)
    if name is not None:
        return name
    # Fallback
    return f"0x{vk_code:02X}"


def find_vk_code_by_name(name: str) -> int:
    """Convert a display name back to its virtual key code."""
    if not name:
        return 0
    # Single character
    if len(name) == 1:
        c = name[0]
        if c.isalpha():
            return ord(c.upper())
        if c.isdigit():
            return ord(c)
    # Reverse lookup
    vk = NAME_TO_VK.get(name)
    if vk is not None:
        return vk
    # Num0-9
    if name.startswith("Num") and len(name) == 4:
        n = ord(name[3]) - ord('0')
        if 0 <= n <= 9:
            return VK_NUMPAD0 + n
    # F1-F24
    if name.startswith("F") and 2 <= len(name) <= 3:
        try:
            n = int(name[1:])
            if 1 <= n <= 24:
                return VK_F1 + n - 1
        except ValueError:
            pass
    # 0xNN
    if name.startswith("0x") and len(name) == 4:
        try:
            return int(name[2:], 16)
        except ValueError:
            pass
    return 0
