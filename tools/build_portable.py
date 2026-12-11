"""Assemble a Windows one-file build from official CPython and pygame-ce wheels.
Build launcher first with Zig or MinGW; see README. No runtime downloads."""
import argparse,shutil,struct,zipfile
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('--python-zip',type=Path,required=True);p.add_argument('--pygame-wheel',type=Path,required=True);p.add_argument('--launcher',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
root=Path(__file__).resolve().parents[1]
files={}
for archive in (args.python_zip,args.pygame_wheel):
 with zipfile.ZipFile(archive) as z:
  for n in z.namelist():
   if n.endswith('/'):continue
   if n.startswith('pygame/') and any(s in n for s in ('/tests/','/examples/','/docs/')):continue
   files[n]=z.read(n)
files['python312._pth']=b'python312.zip\n.\nimport site\n'
for folder in ('core','assets'):
 for path in (root/folder).rglob('*'):
  if not path.is_file() or '__pycache__' in path.parts or 'referencias' in path.parts:continue
  files[path.relative_to(root).as_posix()]=path.read_bytes()
files['main.py']=(root/'main.py').read_bytes()
files['THIRD_PARTY.md']=(root/'THIRD_PARTY.md').read_bytes()
files['LEIA-ME.txt']=(root/'README.md').read_bytes()
args.output.parent.mkdir(parents=True,exist_ok=True)
with args.output.open('wb') as out:
 out.write(args.launcher.read_bytes());offset=out.tell();out.write(struct.pack('<I',len(files)))
 for name,data in sorted(files.items()):
  encoded=name.encode('utf-8');out.write(struct.pack('<IQ',len(encoded),len(data)));out.write(encoded);out.write(data)
 out.write(struct.pack('<Q',offset)+b'BBEACH01')
print(f'{args.output}: {len(files)} arquivos embutidos, {args.output.stat().st_size/1024/1024:.1f} MiB')
# Verify the entire appended file table against originals.
with args.output.open('rb') as f:
 f.seek(-16,2);pos,magic=struct.unpack('<Q8s',f.read(16));assert magic==b'BBEACH01';f.seek(pos)
 count,=struct.unpack('<I',f.read(4));assert count==len(files)
 for _ in range(count):
  length,size=struct.unpack('<IQ',f.read(12));name=f.read(length).decode();assert f.read(size)==files[name]
print('Integridade do executável e de todos os recursos: OK')
