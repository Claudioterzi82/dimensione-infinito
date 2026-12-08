#!/usr/bin/env python3
import hashlib, json, pathlib, sys
root=pathlib.Path(__file__).resolve().parent
m=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
for row in m['files']:
 p=root/row['path']
 if not p.is_file() or p.is_symlink() or p.stat().st_size!=row['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:
  print('FAIL',row['path']);sys.exit(1)
print('PASS',len(m['files']),'files')
