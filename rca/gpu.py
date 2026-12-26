"""Sample dedicated process-group allocations on WDDM and total board use via NVML."""

import ctypes as C
import os
import re
import sys
import threading
import time
from ctypes import byref
from ctypes import c_int64 as I64
from ctypes import c_uint32 as U32
from ctypes import c_void_p as Ptr
from ctypes import c_wchar_p as W

import psutil


class Memory(C.Structure):
    _fields_ = [("total", I64), ("free", I64), ("used", I64)]


class Value(C.Structure):
    _fields_ = [("status", U32), ("value", I64)]


class Item(C.Structure):
    _fields_ = [("name", W), ("fmt", Value)]


class Device:
    def __init__(self):
        self.nv = C.WinDLL("nvml.dll") if os.name == "nt" else C.CDLL("libnvidia-ml.so.1")
        self.dev = Ptr()
        self.mem = Memory()
        if self.nv.nvmlInit_v2() or self.nv.nvmlDeviceGetHandleByIndex_v2(0, byref(self.dev)):
            raise OSError("NVML failed")
        self.pdh = None
        if os.name == "nt":
            self.pdh = C.WinDLL("pdh.dll")
            self.q = Ptr()
            self.counter = Ptr()
            if self.pdh.PdhOpenQueryW(None, 0, byref(self.q)) or self.pdh.PdhAddEnglishCounterW(
                self.q, W(r"\GPU Process Memory(*)\Dedicated Usage"), 0, byref(self.counter)
            ):
                self.pdh = None

    def used(self):
        if self.nv.nvmlDeviceGetMemoryInfo(self.dev, byref(self.mem)):
            raise OSError("NVML reading failed")
        return self.mem.used / 1048576

    def processes(self):
        if not self.pdh:
            return {}
        if self.pdh.PdhCollectQueryData(self.q):
            return {}
        size = U32()
        count = U32()
        get = self.pdh.PdhGetFormattedCounterArrayW
        get(self.counter, 0x400, byref(size), byref(count), None)
        if not 0 < size.value < 2**23:
            return {}
        size.value += 8192
        buf = C.create_string_buffer(size.value)
        if get(self.counter, 0x400, byref(size), byref(count), byref(buf)):
            return {}
        items = C.cast(buf, C.POINTER(Item))
        ret = {}
        for i in range(count.value):
            entry = items[i]
            m = re.match(r"pid_(\d+)_", entry.name or "")
            if m and entry.fmt.status in (0, 1):
                key = int(m[1])
                ret[key] = ret.get(key, 0) + entry.fmt.value / 1048576
        return ret

    def close(self):
        if self.pdh:
            self.pdh.PdhCloseQuery(self.q)
        self.nv.nvmlShutdown()


class Meter:
    def __init__(self, pid, baseline):
        self.pid = pid
        self.baseline = baseline
        self.window = []
        self.dev = Device()
        self.stop = threading.Event()
        self.pids = {self.pid}
        self.board = None
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.thread.start()

    def watch(self):
        i = 0
        while not self.stop.is_set():
            try:
                if i % 10 == 0:
                    self.pids = {self.pid} | {
                        p.pid for p in psutil.Process(self.pid).children(recursive=True)
                    }
                self.board = self.dev.used()
                raw = self.dev.processes()
                own = sum(raw.get(pid, 0) for pid in self.pids)
                self.window.append((self.board, own))
                i += 1
            except Exception:
                pass
            self.stop.wait(0.25)

    def reset(self):
        self.window = self.window[-1:]

    def values(self):
        samples = self.window[:]
        peak = max((s[0] for s in samples), default=0)
        own = max((s[1] for s in samples), default=0)
        return dict(
            gpu_peak=round(peak, 1),
            gpu_delta=round(own if own else max(0, peak - self.baseline), 1),
            gpu_method="WDDM PID" if own else "NVML delta",
            gpu_n=len(samples),
            gpu_baseline=round(self.baseline, 1),
        )

    def close(self):
        self.stop.set()
        self.thread.join(3)
        self.dev.close()


if __name__ == "__main__":
    d = Device()
    for i in range(2):
        r = d.processes()
        print(round(d.used(), 1), len(r), {pid: round(r.get(int(pid), 0), 2) for pid in sys.argv[1:]})
        time.sleep(0.3)
    d.close()
