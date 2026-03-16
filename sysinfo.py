#!/usr/bin/env python3
"""sysinfo - System information reporter."""
import os, sys, platform, json, argparse, subprocess, shutil

def get_info():
    uname = platform.uname()
    info = {
        'system': uname.system,
        'node': uname.node,
        'release': uname.release,
        'version': uname.version,
        'machine': uname.machine,
        'processor': platform.processor(),
        'python': platform.python_version(),
        'python_impl': platform.python_implementation(),
    }
    # CPU count
    try: info['cpu_count'] = os.cpu_count()
    except: pass
    # Memory (platform-specific)
    if sys.platform == 'darwin':
        try:
            mem = subprocess.check_output(['sysctl', '-n', 'hw.memsize'], text=True).strip()
            info['memory_gb'] = round(int(mem) / 1073741824, 1)
        except: pass
    elif sys.platform == 'linux':
        try:
            with open('/proc/meminfo') as f:
                for line in f:
                    if line.startswith('MemTotal'):
                        kb = int(line.split()[1])
                        info['memory_gb'] = round(kb / 1048576, 1)
                        break
        except: pass
    # Disk
    try:
        usage = shutil.disk_usage('/')
        info['disk_total_gb'] = round(usage.total / 1073741824, 1)
        info['disk_free_gb'] = round(usage.free / 1073741824, 1)
        info['disk_used_pct'] = round(usage.used / usage.total * 100, 1)
    except: pass
    # Env
    info['shell'] = os.environ.get('SHELL', '')
    info['user'] = os.environ.get('USER', '')
    info['home'] = os.path.expanduser('~')
    info['cwd'] = os.getcwd()
    info['path_dirs'] = len(os.environ.get('PATH', '').split(':'))
    return info

def main():
    p = argparse.ArgumentParser(description='System information')
    p.add_argument('-j', '--json', action='store_true')
    p.add_argument('-f', '--field', help='Show specific field')
    args = p.parse_args()
    
    info = get_info()
    if args.json:
        print(json.dumps(info, indent=2))
    elif args.field:
        print(info.get(args.field, '(unknown)'))
    else:
        labels = {
            'system': 'OS', 'node': 'Hostname', 'release': 'Kernel',
            'machine': 'Arch', 'processor': 'CPU', 'cpu_count': 'Cores',
            'memory_gb': 'Memory', 'python': 'Python',
            'disk_total_gb': 'Disk Total', 'disk_free_gb': 'Disk Free',
            'disk_used_pct': 'Disk Used', 'shell': 'Shell', 'user': 'User',
        }
        for key, label in labels.items():
            if key in info:
                val = info[key]
                if 'gb' in key: val = f"{val} GB"
                elif key == 'disk_used_pct': val = f"{val}%"
                print(f"  {label:<12} {val}")

if __name__ == '__main__':
    main()
