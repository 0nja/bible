"""Lightweight system metrics (CPU / RAM / GPU) using stdlib only — économe.

No psutil dependency: RAM comes from /proc/meminfo, CPU from /proc/stat, and GPU
(if any) from nvidia-smi. Used by /api/system to power the home-screen monitor.
"""
from __future__ import annotations

import os
import subprocess
import time


def _meminfo() -> dict:
    info = {}
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                key, _, rest = line.partition(":")
                info[key] = int(rest.split()[0])  # kB
    except Exception:
        return {"total_mb": 0, "used_mb": 0, "percent": 0.0}
    total = info.get("MemTotal", 0)
    avail = info.get("MemAvailable", info.get("MemFree", 0))
    used = max(0, total - avail)
    return {
        "total_mb": total // 1024,
        "used_mb": used // 1024,
        "percent": round(used * 100 / total, 1) if total else 0.0,
    }


def _process_ram_mb():
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) // 1024
    except Exception:
        pass
    return None


def _cpu_percent(interval: float = 0.12) -> float:
    def snapshot():
        with open("/proc/stat") as f:
            nums = [int(x) for x in f.readline().split()[1:]]
        idle = nums[3] + (nums[4] if len(nums) > 4 else 0)
        return idle, sum(nums)

    try:
        i1, t1 = snapshot()
        time.sleep(interval)
        i2, t2 = snapshot()
        dt, di = t2 - t1, i2 - i1
        return round((1 - di / dt) * 100, 1) if dt > 0 else 0.0
    except Exception:
        return 0.0


def _gpu():
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.used,memory.total,utilization.gpu",
             "--format=csv,noheader,nounits"],
            capture_output=True, timeout=2, text=True,
        )
        if out.returncode == 0 and out.stdout.strip():
            name, used, total, util = [x.strip() for x in out.stdout.strip().splitlines()[0].split(",")]
            return {
                "name": name,
                "vram_used_mb": int(float(used)),
                "vram_total_mb": int(float(total)),
                "util_percent": float(util),
            }
    except Exception:
        pass
    return None


def stats() -> dict:
    return {
        "cpu_percent": _cpu_percent(),
        "cpu_cores": os.cpu_count(),
        "ram": _meminfo(),
        "process_ram_mb": _process_ram_mb(),
        "gpu": _gpu(),  # None when there's no NVIDIA GPU — inference is CPU anyway
    }
