#!/usr/bin/env python3
"""One line on how hard the Mac is working: processor, heat warnings, memory, disk, graphics chip.

    python extra/machine_check.py            # prints the line and appends it to machine.log
    python extra/machine_check.py --quiet    # appends only

Reads what macOS reports without administrator rights. It warns when macOS has recorded a heat or
performance warning, when memory or disk run short, or when more jobs are waiting than there are cores.
The tool computes on the processor only; the graphics chip is listed to show that it is idle.
"""
import os, re, shutil, subprocess, sys, time


def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return ''


def snapshot():
    cores = os.cpu_count() or 1
    load = os.getloadavg()
    top = run('top -l 1 -n 0')
    m = re.search(r'CPU usage: ([\d.,]+)% user, ([\d.,]+)% sys, ([\d.,]+)% idle', top)
    idle = float(m.group(3).replace(',', '.')) if m else float('nan')
    therm = [l.replace('Note: ', '').strip() for l in run('pmset -g therm').splitlines() if l.strip()]
    warned = [l for l in therm if not l.startswith('No ')]
    m = re.search(r'free percentage: (\d+)%', run('memory_pressure'))
    mem_free = int(m.group(1)) if m else -1
    m = re.search(r'used = ([\d.,]+)M', run('sysctl -n vm.swapusage'))
    swap_gb = float(m.group(1).replace(',', '.')) / 1024 if m else float('nan')
    disk_gb = shutil.disk_usage(os.path.dirname(os.path.abspath(__file__))).free / 1e9
    m = re.search(r'"Device Utilization %"=(\d+)', run('ioreg -r -d 1 -w 0 -c IOAccelerator'))
    gpu = int(m.group(1)) if m else -1
    ours = [l for l in run('ps -Ao pcpu,comm').splitlines() if 'flarestack/.venv' in l]
    busy = sum(float(l.split()[0].replace(',', '.')) for l in ours) / 100 if ours else 0.0
    power = 'battery' if 'Battery Power' in run('pmset -g batt') else 'mains'
    flags = []
    if warned:
        flags.append('macOS heat or performance warning: ' + '; '.join(warned))
    if load[0] > 1.5 * cores:
        flags.append('more jobs waiting than cores')
    if 0 <= mem_free < 15:
        flags.append('memory short')
    if disk_gb < 20:
        flags.append('disk below 20 GB')
    line = '%s  load %.1f/%.1f/%.1f on %d cores, %2.0f%% idle, our jobs use %.1f cores | heat: %s | memory free %d%%, swap %.1f GB | disk free %.0f GB | graphics chip %d%% | %s | %s' % (
        time.strftime('%Y-%m-%d %H:%M:%S'), load[0], load[1], load[2], cores, idle, busy, 'no warning' if not warned else 'WARNING', mem_free, swap_gb, disk_gb, gpu, power,
        'OK' if not flags else 'CHECK: ' + '; '.join(flags))
    return line, flags


if __name__ == '__main__':
    line, flags = snapshot()
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'machine.log'), 'a') as fh:
        fh.write(line + '\n')
    if '--quiet' not in sys.argv:
        print(line)
    sys.exit(1 if flags else 0)
