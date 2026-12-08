from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys, tempfile

r = Path(__file__).resolve().parents[1]
m = r / 'MANIFEST.json'
parser = argparse.ArgumentParser(description='Rebuild the package manifest only for explicitly listed changes.')
parser.add_argument('--allow-change', action='append', default=[], metavar='PATH', help='Exact package-relative changed path; repeat for each addition, modification or deletion.')
args = parser.parse_args()

def entry(p):
    b = p.read_bytes()
    return {'path': p.relative_to(r).as_posix(), 'sizeBytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def index(items):
    result = {x['path']: x for x in items}
    if len(result) != len(items):
        raise SystemExit('duplicate manifest entry')
    return result

for p in r.rglob('*'):
 rel=p.relative_to(r)
 if '.git' in rel.parts:continue
 if p.is_symlink() or any(x in ('__pycache__','.DS_Store','.pytest_cache') for x in rel.parts) or p.name.endswith(('.pyc','.pyo')) or p.name.startswith('.manifest-'):
  raise SystemExit('unsafe or temporary package path: '+rel.as_posix())

old = index(json.loads(m.read_text(encoding='utf8'))['files'])
items = [entry(p) for p in sorted(r.rglob('*')) if p.is_file() and '.git' not in p.relative_to(r).parts and p != m]
new = index(items)
changed = {p for p in old.keys() | new.keys() if old.get(p) != new.get(p)}
allowed = set(args.allow_change)
if changed != allowed:
    raise SystemExit('change scope mismatch; unlisted: ' + repr(sorted(changed - allowed)) + '; unchanged/unknown: ' + repr(sorted(allowed - changed)))
# Verify existing reference inventories; never refresh their hashes implicitly.
subprocess.run([sys.executable, '-B', str(r / '08-QA/VERIFY_RESOURCE_SYNC.py')], check=True)
if not changed:
    print('manifest unchanged:', len(items), 'files; no approval changed')
    raise SystemExit(0)
# Atomic replacement in the same directory; no partial manifest on failure.
fd, name = tempfile.mkstemp(prefix='.manifest-', dir=r)
try:
    with os.fdopen(fd, 'w', encoding='utf8') as f:
        f.write(json.dumps({'files': items}, ensure_ascii=False, indent=2) + '\n')
    os.chmod(name, m.stat().st_mode & 0o777)
    os.replace(name, m)
finally:
    Path(name).unlink(missing_ok=True)
print('manifest:', len(items), 'files; no approval changed')
