"""Check authorized local assets without deserialization, downloads or model fitting."""
from pathlib import Path
import argparse,json,hashlib,sys

def check(root,manifest,profiles,hashes=False):
    root=Path(root).resolve();entries=json.loads(Path(manifest).read_text(encoding='utf-8'))['entries'];missing=[];wrong=[];checked=0
    for row in entries:
        if row['profile'] not in profiles:continue
        path=(root/row['path']).resolve()
        if not path.is_relative_to(root):raise ValueError('Unsafe runtime manifest path')
        if not path.is_file():missing.append(row['path']);continue
        checked+=1
        if path.stat().st_size!=row['bytes']:wrong.append(row['path']);continue
        if hashes:
            with path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
            if digest!=row['sha256']:wrong.append(row['path'])
    return {'checked':checked,'missing':missing,'integrity_mismatches':wrong,'status':'PASS' if not missing and not wrong else 'INCOMPLETE'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',default=str(Path(__file__).resolve().parents[1]));parser.add_argument('--manifest');parser.add_argument('--profile',choices=['core','research','experimental','tests','preservation','all'],default='all');parser.add_argument('--hashes',action='store_true');args=parser.parse_args()
    root=Path(args.root);manifest=args.manifest or root/'docs/handover/runtime_manifest.json'
    profiles={'core','research','experimental','tests','preservation'} if args.profile=='all' else {args.profile}
    result=check(root,manifest,profiles,args.hashes);print(json.dumps(result,indent=2));sys.exit(0 if result['status']=='PASS' else 2)
