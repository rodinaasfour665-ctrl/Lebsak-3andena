"""Independently verify the supplied archive, then extract exactly one local copy."""
import csv,hashlib,io,json,re,stat,sys,time,zipfile
from pathlib import Path,PurePosixPath
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
EXPECTED='eb50038b9d359cd2e6369de8ab155557dd99cadf68c2e7820f89635e2080ccb4'
ROOT=Path(__file__).resolve().parents[1]

def safe_members(infos):
    seen=set();files=set()
    for entry in infos:
        name=entry.filename;path=PurePosixPath(name)
        if getattr(entry,'orig_filename',name)!=name:raise ValueError('Noncanonical raw archive name: '+str(entry.orig_filename))
        if not name or '\\' in name or ':' in name or path.is_absolute() or any(part in {'..','.'} for part in name.rstrip('/').split('/')):
            raise ValueError('Unsafe archive path: '+name)
        if stat.S_ISLNK(entry.external_attr>>16):raise ValueError('Archive symlinks are forbidden')
        key=str(path).casefold()
        if key in seen:raise ValueError('Duplicate archive destination: '+name)
        if any(part.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(1,10)],*[f'LPT{i}' for i in range(1,10)]} or part.endswith((' ','.')) for part in path.parts):
            raise ValueError('Unsafe Windows destination: '+name)
        seen.add(key)
        if not entry.is_dir():files.add(key)
    for key in seen:
        if any(str(parent) in files for parent in PurePosixPath(key).parents if str(parent)!='.'):
            raise ValueError('Archive file/directory conflict')

def verify_extract():
    import pandas as pd
    from PIL import Image
    started=time.perf_counter();archive=ROOT/'updates/Lebsak_Historical_Thumbnails.zip'
    with archive.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
    if digest!=EXPECTED:raise ValueError('Archive SHA-256 mismatch; extraction blocked')
    final=ROOT/'assets/historical_catalog';stage=ROOT/'assets/.historical_catalog_extracting'
    destination=final if final.exists() else stage
    destination.mkdir(parents=True,exist_ok=True);resolved=destination.resolve()
    verified=0;headers=0;image_bytes=0;crc=0
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist();safe_members(entries)
        if len(entries)!=105105 or sum(e.file_size for e in entries)>1024**3:raise ValueError('Unexpected archive scope')
        records=list(csv.DictReader(io.StringIO(z.read('image_manifest.csv').decode('utf-8-sig'))))
        crc+=1
        ids=[row['article_id'] for row in records]
        if len(ids)!=105542 or len(set(ids))!=len(ids) or not all(re.fullmatch(r'\d{10}',aid) for aid in ids):raise ValueError('Invalid catalog article identities')
        catalog=pd.read_parquet(ROOT/'artifacts/multimodal_catalog.parquet',columns=['article_id'])
        if set(ids)!=set(catalog.article_id.astype(str)):raise ValueError('Manifest/catalog identity mismatch')
        available=[row for row in records if row['image_available']=='True']
        missing={row['article_id'] for row in records if row['image_available']=='False'}
        missing_file={row['article_id'] for row in csv.DictReader(io.StringIO(z.read('missing_image_ids.csv').decode('utf-8-sig')))}
        crc+=1
        if len(available)!=105100 or len(missing)!=442 or missing!=missing_file:raise ValueError('Availability/missing identity mismatch')
        paths={row['thumbnail_path'] for row in available}
        metadata={'image_manifest.csv','missing_image_ids.csv','thumbnail_config.json','IMAGE_EXPORT_REPORT.json','README.md'}
        if {e.filename for e in entries}!=paths|metadata:raise ValueError('Unexpected/missing archive entries')
        for name in metadata:
            data=z.read(name)
            target=destination/name
            if target.exists() and target.read_bytes()!=data:raise ValueError('Existing package metadata differs')
            if not target.exists():target.write_bytes(data)
        crc+=3  # the other metadata entries were read and CRC checked
        for row in available:
            aid=row['article_id'];name=row['thumbnail_path']
            if name!=f'catalog_images/{aid[:3]}/{aid}.webp':raise ValueError('Image/ID path mismatch: '+aid)
            target=(destination/name).resolve()
            if resolved not in target.parents:raise ValueError('Extraction escaped package')
            # Reading the ZIP member independently checks its CRC; trusted SHA anchors the whole export.
            data=z.read(name);crc+=1
            if len(data)!=int(row['file_size_bytes']) or hashlib.sha256(data).hexdigest()!=row['sha256']:raise ValueError('Thumbnail content mismatch: '+aid)
            with Image.open(io.BytesIO(data)) as image:
                if image.format!='WEBP' or image.size!=(int(row['width']),int(row['height'])) or max(image.size)>320:raise ValueError('Thumbnail format/dimensions mismatch: '+aid)
                image.verify();headers+=1
            if target.exists():
                if hashlib.sha256(target.read_bytes()).hexdigest()!=row['sha256']:raise ValueError('Existing thumbnail mismatch: '+aid)
            else:
                target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
            image_bytes+=len(data);verified+=1
            if verified%10000==0:print(f'Verified/extracted {verified:,} thumbnails',flush=True)
        report=json.loads(z.read('IMAGE_EXPORT_REPORT.json'))
    if destination==stage:stage.rename(final)
    # Verify final locations, including all original missing rows, after the atomic directory rename.
    assert all((final/row['thumbnail_path']).is_file() for row in available)
    result={'status':'PASS','archive_sha256':digest,'archive_entries':len(entries),'crc_verified_entries':crc,
        'safe_paths':True,'duplicate_destinations':0,'manifest_catalog_identity_match':True,
        'catalog_records':len(ids),'verified_thumbnails':verified,'original_missing':len(missing),
        'coverage_pct':100*verified/len(ids),'image_bytes':image_bytes,'thumbnail_header_checks':headers,
        'all_file_sizes_and_sha256_verified':True,'export_report_archive_verified_flag':report['archive_verified'],
        'export_report_modified':False,'package_directory':'assets/historical_catalog','seconds':time.perf_counter()-started,
        'image_redistribution_rights_verified':False,'local_integration_only':True}
    (ROOT/'docs/design_evidence/phase05/archive_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':verify_extract()
