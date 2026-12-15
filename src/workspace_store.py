"""Local workspace storage, without authentication or cloud durability guarantees."""
from pathlib import Path
from contextlib import contextmanager
from hashlib import sha256
from datetime import datetime, timezone
from uuid import uuid4
import json, os, sqlite3
from src.input_validation import load_image

class WorkspaceStore:
    def __init__(self, root=None):
        self.root=Path(root or os.environ.get('LEBSAK_WORKSPACE_DIR',Path(__file__).resolve().parents[1]/'workspace_data'))
        self.root.mkdir(parents=True,exist_ok=True)
        (self.root/'uploads').mkdir(exist_ok=True)
        with self.connect() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS products(id TEXT PRIMARY KEY, metadata TEXT NOT NULL, image_hash TEXT NOT NULL, updated TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS visual_results(product_id TEXT, image_hash TEXT, result TEXT, PRIMARY KEY(product_id,image_hash));
            CREATE TABLE IF NOT EXISTS analyses(id TEXT PRIMARY KEY, product_id TEXT, snapshot TEXT NOT NULL, created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS scenarios(id TEXT PRIMARY KEY, analysis_id TEXT, snapshot TEXT NOT NULL, created TEXT NOT NULL);''')
            columns={row[1] for row in db.execute('PRAGMA table_info(products)')}
            for name in ['created','deleted_at']:
                if name not in columns:db.execute('ALTER TABLE products ADD COLUMN '+name+' TEXT')
            db.execute('CREATE INDEX IF NOT EXISTS analyses_product ON analyses(product_id,created)')
            db.execute('CREATE INDEX IF NOT EXISTS scenarios_analysis ON scenarios(analysis_id,created)')
            db.execute('PRAGMA user_version=2')
    @contextmanager
    def connect(self):
        db=sqlite3.connect(self.root/'workspace.sqlite3',timeout=15)
        try:
            yield db;db.commit()
        finally:db.close()
    def save_product(self,content,metadata,product_id=None,visual=None):
        load_image(content)
        pid=product_id or uuid4().hex; digest=sha256(content).hexdigest()
        target=self.root/'uploads'/digest
        if not target.exists():
            temporary=self.root/'uploads'/('.'+uuid4().hex+'.tmp')
            temporary.write_bytes(content)
            temporary.replace(target)
        with self.connect() as db:
            existing=db.execute('SELECT deleted_at FROM products WHERE id=?',(pid,)).fetchone()
            if existing and existing[0] is not None:raise ValueError('This product was removed from the active collection. Create a new product instead of silently restoring it.')
            now=datetime.now(timezone.utc).isoformat()
            db.execute('''INSERT INTO products(id,metadata,image_hash,updated,created,deleted_at) VALUES(?,?,?,?,?,NULL)
                ON CONFLICT(id) DO UPDATE SET metadata=excluded.metadata,image_hash=excluded.image_hash,updated=excluded.updated''',
                (pid,json.dumps(metadata,default=str),digest,now,now))
            if visual is not None:db.execute('INSERT OR REPLACE INTO visual_results VALUES(?,?,?)',(pid,digest,json.dumps(visual)))
        return pid
    def products(self,include_deleted=False):
        with self.connect() as db:
            rows=db.execute('SELECT id,metadata,image_hash,updated,created,deleted_at FROM products '+('' if include_deleted else 'WHERE deleted_at IS NULL ')+'ORDER BY updated DESC').fetchall()
        return [dict(id=r[0],metadata=json.loads(r[1]),image_hash=r[2],updated=r[3],created=r[4],deleted_at=r[5]) for r in rows]
    def image(self,digest):
        if len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):raise ValueError('Invalid image identifier')
        return (self.root/'uploads'/digest).read_bytes()
    def visual_result(self,product_id,digest):
        with self.connect() as db:row=db.execute('SELECT result FROM visual_results WHERE product_id=? AND image_hash=?',(product_id,digest)).fetchone()
        return json.loads(row[0]) if row else None
    def save_analysis(self,identifier,product_id,snapshot):
        with self.connect() as db:db.execute('INSERT OR IGNORE INTO analyses VALUES(?,?,?,?)',(identifier,product_id,json.dumps(snapshot,default=str),datetime.now(timezone.utc).isoformat()))
    def analysis_exists(self,identifier):
        with self.connect() as db:return db.execute('SELECT 1 FROM analyses WHERE id=?',(identifier,)).fetchone() is not None
    def delete_product(self,product_id,*,confirmed=False):
        if confirmed is not True:raise ValueError('Explicit deletion confirmation is required')
        # Soft deletion: snapshots, scenarios and content-addressed images remain reviewable.
        with self.connect() as db:
            cursor=db.execute('UPDATE products SET deleted_at=? WHERE id=? AND deleted_at IS NULL',(datetime.now(timezone.utc).isoformat(),product_id))
            if not cursor.rowcount:raise ValueError('Product is missing or already removed')
    def analyses(self):
        with self.connect() as db:rows=db.execute('SELECT id,product_id,snapshot,created FROM analyses ORDER BY created DESC').fetchall()
        return [dict(id=r[0],product_id=r[1],snapshot=json.loads(r[2]),created=r[3]) for r in rows]
    def save_scenario(self,analysis_id,snapshot):
        identifier=uuid4().hex
        with self.connect() as db:db.execute('INSERT INTO scenarios VALUES(?,?,?,?)',(identifier,analysis_id,json.dumps(snapshot,default=str),datetime.now(timezone.utc).isoformat()))
        return identifier
    def scenarios(self,analysis_id):
        with self.connect() as db:rows=db.execute('SELECT id,snapshot,created FROM scenarios WHERE analysis_id=? ORDER BY created DESC',(analysis_id,)).fetchall()
        return [dict(id=r[0],snapshot=json.loads(r[1]),created=r[2]) for r in rows]
