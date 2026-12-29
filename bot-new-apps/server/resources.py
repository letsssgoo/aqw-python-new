import ctypes
import os
import sys
import threading
import time


def _windows_ram_mb():
    from ctypes import wintypes

    class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    counters = PROCESS_MEMORY_COUNTERS()
    counters.cb = ctypes.sizeof(counters)
    handle = ctypes.windll.kernel32.GetCurrentProcess()
    if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
        return counters.WorkingSetSize / (1024 * 1024)
    return None


def _linux_ram_mb():
    try:
        with open("/proc/self/statm", "r", encoding="utf-8") as handle:
            parts = handle.read().split()
        pages = int(parts[1])
        page_size = os.sysconf("SC_PAGE_SIZE")
        return pages * page_size / (1024 * 1024)
    except Exception:
        return None


def current_ram_mb():
    if sys.platform.startswith("win"):
        try:
            value = _windows_ram_mb()
            if value is not None:
                return value
        except Exception:
            pass
    if sys.platform.startswith("linux"):
        value = _linux_ram_mb()
        if value is not None:
            return value
    try:
        import resource
        usage = resource.getrusage(resource.RUSAGE_SELF)
        value = usage.ru_maxrss
        if sys.platform == "darwin":
            return value / (1024 * 1024)
        return value / 1024
    except Exception:
        return None


class ResourceMonitor:
    def __init__(self):
        self._lock = threading.Lock()
        self._cpu = None
        self._ram = current_ram_mb()
        self._updated_at = int(time.time() * 1000)
        self._stop = threading.Event()
        self._thread = None
        self._last_cpu_time = time.process_time()
        self._last_wall = time.monotonic()

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _sample(self):
        now_cpu = time.process_time()
        now_wall = time.monotonic()
        wall_delta = now_wall - self._last_wall
        cpu_delta = now_cpu - self._last_cpu_time
        self._last_wall = now_wall
        self._last_cpu_time = now_cpu
        cpu = None
        if wall_delta > 0:
            cores = os.cpu_count() or 1
            cpu = max(0.0, min(100.0, (cpu_delta / wall_delta) / cores * 100.0))
        ram = current_ram_mb()
        with self._lock:
            if cpu is not None:
                self._cpu = round(cpu, 1)
            self._ram = round(ram, 1) if ram is not None else None
            self._updated_at = int(time.time() * 1000)

    def _loop(self):
        while not self._stop.is_set():
            try:
                self._sample()
            except Exception:
                pass
            self._stop.wait(1.0)

    def snapshot(self):
        with self._lock:
            return {
                "cpu": self._cpu,
                "ramMb": self._ram,
                "updatedAt": self._updated_at,
            }
