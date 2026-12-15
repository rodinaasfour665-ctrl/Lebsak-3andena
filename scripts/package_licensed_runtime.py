"""Package only the locally saved Apache-declared text model; no weight downloads."""
from pathlib import Path
import json,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1]

def main():
    model=ROOT/'artifacts/encoder_weights/sentence_bert'
    if 'license: apache-2.0' not in (model/'README.md').read_text(encoding='utf-8'):raise ValueError('Expected model-card license declaration absent')
    license_file=ROOT/'docs/handover/licenses/Apache-2.0.txt'
    if 'TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION' not in license_file.read_text(encoding='utf-8'):raise ValueError('Apache license text missing')
    files=sorted(p for p in model.rglob('*') if p.is_file())+[license_file]
    target=ROOT/'distribution/Lebsak-SentenceBERT-Apache2-runtime.zip';target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for file in files:archive.write(file,file.relative_to(ROOT).as_posix())
    with target.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
    result={'bundle':target.name,'bytes':target.stat().st_size,'sha256':digest,'license':'Apache-2.0 declared by local/upstream model card; notices retained',
      'complete_application_runtime':False,'no_weights_downloaded':True,'files':[p.relative_to(ROOT).as_posix() for p in files],
      'excluded':'All H&M photos/data, learned project artifacts, embeddings and other weights pending separate rights review'}
    (ROOT/'docs/handover/allowed_runtime_bundle.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2))
if __name__=='__main__':main()
