"""Private per-session standalone query, separate from immutable forecast evidence."""
from dataclasses import dataclass
from hashlib import sha256
import json

@dataclass
class SearchState:
    image_bytes: bytes | None=None
    filename: str=''
    image_fingerprint: str=''
    features: object=None
    text: str=''
    text_vector: object=None
    results: dict | None=None
    completed_fingerprint: str=''
    source_key: str=''
    source_record: dict | None=None
    def set_image(self,content,filename=''):
        content=bytes(content) if content else None
        fingerprint=sha256(content).hexdigest() if content else ''
        if fingerprint!=self.image_fingerprint:
            self.image_bytes=content;self.image_fingerprint=fingerprint;self.features=None
        self.filename=filename
    def set_text(self,text):
        if text!=self.text:self.text=text;self.text_vector=None
    def fingerprint(self,method,source,category,color,images_only):
        return sha256(json.dumps([method,source,self.image_fingerprint,self.text,category,color,images_only],sort_keys=True).encode()).hexdigest()
