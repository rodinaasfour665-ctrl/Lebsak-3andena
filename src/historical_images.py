"""Exact article-ID thumbnail lookup. Public manifest only; bounded immutable cache."""
import csv,json,re
from pathlib import Path
from functools import lru_cache
from types import MappingProxyType
from typing import NamedTuple
ROOT=Path(__file__).resolve().parents[1]/'assets/historical_catalog'

class Thumbnail(NamedTuple):
    path: str | None
    available: bool
    width: int=0
    height: int=0
    size: int=0
    sha256: str=''

@lru_cache(maxsize=2)
def _manifest(filename,modified,size):
    path=Path(filename)
    if path.suffix=='.json':
        values=json.loads(path.read_text(encoding='utf-8'))
        return MappingProxyType({key:Thumbnail(value,True) for key,value in values.items() if isinstance(value,str)})
    records={}
    with path.open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            aid=row['article_id']
            if not re.fullmatch(r'\d{10}',aid) or aid in records:raise ValueError('Invalid or duplicate manifest article ID')
            available=row['image_available']=='True'
            records[aid]=Thumbnail(row['thumbnail_path'] if available else None,available,
                int(row['width']) if available else 0,int(row['height']) if available else 0,
                int(row['file_size_bytes']) if available else 0,row['sha256'] if available else '')
    return MappingProxyType(records)

def image_manifest(root=None):
    folder=Path(root or ROOT);path=folder/'image_manifest.csv'
    if not path.is_file():path=folder/'manifest.json'
    if not path.is_file():return MappingProxyType({})
    info=path.stat()
    return _manifest(str(path.resolve()),info.st_mtime_ns,info.st_size)

def thumbnails_available():return (ROOT/'image_manifest.csv').is_file()

def resolve_thumbnail(article_id,root=None):
    folder=Path(root or ROOT).resolve()
    try:
        record=image_manifest(folder).get(str(article_id))
        if not record or not record.available or not record.path:return None
        if '\\' in record.path or ':' in record.path:return None
        path=(folder/record.path).resolve()
        if folder not in path.parents or path.suffix.lower() not in {'.jpg','.jpeg','.png','.webp'}:return None
        return path if path.is_file() else None
    except (ValueError,OSError):return None

@lru_cache(maxsize=2)
def _available(filename,modified,size):
    return frozenset(aid for aid,row in _manifest(filename,modified,size).items() if row.available)

def available_article_ids():
    path=ROOT/'image_manifest.csv'
    if not path.is_file():return frozenset()
    info=path.stat()
    return _available(str(path.resolve()),info.st_mtime_ns,info.st_size)
