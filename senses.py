import ctypes
import os
import sys
import time

import psutil


def read_battery():
    battery = psutil.sensors_battery()
    if battery is None:
        return None, None
    return round(battery.percent), battery.power_plugged


def read_temperature():
    # psutil can't read temperatures on Windows or macOS
    if not hasattr(psutil, "sensors_temperatures"):
        return None
    temps = psutil.sensors_temperatures()
    for name in ("coretemp", "k10temp", "cpu_thermal"):
        if temps.get(name):
            return max(t.current for t in temps[name])
    return None


def count_apps():
    """Number of app windows that would show on the taskbar (Windows only)."""
    if sys.platform != "win32":
        return 0
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
    dwmapi = ctypes.WinDLL("dwmapi")
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
    user32.GetWindow.restype = wintypes.HWND
    user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    dwmapi.DwmGetWindowAttribute.argtypes = [
        wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]

    count = 0

    def check(window, _):
        nonlocal count
        if not user32.IsWindowVisible(window) or not user32.GetWindowTextLengthW(window):
            return True
        if user32.GetWindow(window, 4):  # pop-up owned by another window
            return True
        if user32.GetWindowLongW(window, -20) & 0x80:  # tool window
            return True
        hidden = wintypes.DWORD()  # background Store apps are "cloaked"
        dwmapi.DwmGetWindowAttribute(window, 14, ctypes.byref(hidden), ctypes.sizeof(hidden))
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(window, ctypes.byref(owner))
        if not hidden.value and owner.value != os.getpid():  # don't count the pet
            count += 1
        return True

    user32.EnumWindows(callback_type(check), 0)
    return count


def read_senses():
    percent, plugged = read_battery()
    return {
        "battery": percent,
        "plugged": plugged,
        "cpu": psutil.cpu_percent(interval=1),
        "temp": read_temperature(),
        "apps": count_apps(),
    }


if __name__ == "__main__":
    while True:
        print(read_senses())
        time.sleep(2)
