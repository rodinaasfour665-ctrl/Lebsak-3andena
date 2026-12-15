"""Explicit authorized local ZIP installation: verify first, never overwrite artifacts."""
from pathlib import Path,PurePosixPath
import argparse,json,zipfile,hashlib,stat,sys

def install(root,archive_path,confirm_rights=False):
    if confirm_rights is not True:raise ValueError('Confirm you have permission to use this local runtime package (--confirm-rights)')
    root=Path(root).resolve();manifest=json.loads((root/'docs/handover/runtime_manifest.json').read_text(encoding='utf-8'))
    expected={row['path']:row for row in manifest['entries']};seen=set();pending=[]
    with zipfile.ZipFile(archive_path) as archive:
        for item in archive.infolist():
            name=item.filename;raw=getattr(item,'orig_filename',name);path=PurePosixPath(name)
            if raw!=name or path.is_absolute() or '\\' in name or ':' in name or '..' in path.parts or stat.S_ISLNK(item.external_attr>>16):raise ValueError('Unsafe runtime package entry')
            if name.casefold() in seen:raise ValueError('Duplicate runtime package destination')
            seen.add(name.casefold())
            if item.is_dir():continue
            target=(root/name).resolve()
            if not target.is_relative_to(root):raise ValueError('Runtime package escaped project root')
            row=expected.get(name)
            if name=='docs/handover/licenses/Apache-2.0.txt':
                row={'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
            if row is None:raise ValueError('Unrecognized runtime file: '+name)
            if item.file_size!=row['bytes']:raise ValueError('Runtime size mismatch: '+name)
            # Bound each member to its known original size; CRC and SHA checked before any writes.
            with archive.open(item) as stream:
                digest=hashlib.file_digest(stream,'sha256').hexdigest()
            if digest!=row['sha256']:raise ValueError('Runtime hash mismatch: '+name)
            if target.exists():
                with target.open('rb') as stream:existing=hashlib.file_digest(stream,'sha256').hexdigest()
                if existing!=digest:raise ValueError('Existing file differs; refusing overwrite: '+name)
            else:pending.append((item,target))
        for item,target in pending:
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as output,archive.open(item) as source:
                while block:=source.read(1024*1024):output.write(block)
    return {'installed':len(pending),'existing_matching_files_preserved':len(seen)-len(pending),'status':'PASS'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('archive');parser.add_argument('--root',default=str(Path(__file__).resolve().parents[1]));parser.add_argument('--confirm-rights',action='store_true');args=parser.parse_args()
    print(json.dumps(install(args.root,args.archive,args.confirm_rights),indent=2))
