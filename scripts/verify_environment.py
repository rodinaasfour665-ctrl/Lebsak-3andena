"""Validate the existing lock without modifying an environment or contacting indexes."""
from pathlib import Path
import importlib.metadata as metadata
import re,sys,json,struct

def verify(lock):
    mismatches=[];count=0
    for line in Path(lock).read_text(encoding='utf-8').splitlines():
        match=re.fullmatch(r'([A-Za-z0-9_.-]+)==([^ ;]+)',line.strip())
        if not match:continue
        name,expected=match.groups();count+=1
        try:actual=metadata.version(name)
        except metadata.PackageNotFoundError:actual='MISSING'
        if actual!=expected:mismatches.append({'package':name,'expected':expected,'actual':actual})
    compatible=sys.version_info[:2]==(3,13) and struct.calcsize('P')==8
    return {'python':sys.version,'verified_reference_python':'3.13.17 64-bit Windows',
            'python_compatible':compatible,'packages_checked':count,'mismatches':mismatches,
            'status':'PASS' if compatible and not mismatches else 'INCOMPLETE'}

if __name__=='__main__':
    result=verify(Path(__file__).resolve().parents[1]/'requirements-local-lock.txt')
    print(json.dumps(result,indent=2));sys.exit(0 if result['status']=='PASS' else 2)
