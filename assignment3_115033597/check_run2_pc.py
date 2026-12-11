"""Offline Run2 readiness checks. Never print private key contents."""
from pathlib import Path
import shutil
import stat
import ast


def main():
    root = Path(__file__).resolve().parent
    ok = True
    for command in ('ssh', 'scp', 'ssh-keygen'):
        found = shutil.which(command)
        print(f'{command}: {"OK" if found else "MISSING"}')
        ok &= bool(found)
    key = Path.home() / '.ssh' / 'course_run2_ed25519'
    exists = key.is_file() and not key.is_symlink()
    safe = exists and stat.S_IMODE(key.stat().st_mode) == 0o600
    print('Dedicated course key: ' + ('OK (mode 600)' if safe else 'MISSING or unsafe permissions'))
    ok &= safe
    source = root / 'run2_local' / 'uiview.teacher.py'
    if source.is_file():
        ast.parse(source.read_text(encoding='utf-8'))
        print('Local teacher uiview backup: OK (syntax only; device compatibility NOT tested)')
    else:
        print('Local teacher uiview backup: MISSING (not distributed in public repository)')
        ok = False
    print('Hardware SSH login: NOT TESTED (device not borrowed yet)')
    print('Device software version: NOT CHECKED')
    print('Run2 UI and green path: NOT RUN')
    print('PC preparation: ' + ('PASS' if ok else 'INCOMPLETE'))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
