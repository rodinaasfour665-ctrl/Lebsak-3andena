"""Storage adapters. Business metadata stays outside the forecasting schema."""
from datetime import date
from application.state import Analysis
from src.workspace_store import WorkspaceStore

def save_product(a):
    metadata={key:getattr(a,key) for key in ['product_name','product_type','description','launch_date','image_filename','business_inputs','recognition_result','recognition_fingerprint']}
    a.product_id=WorkspaceStore().save_product(a.image_bytes,metadata,a.product_id,a.visual_result)
    return a.product_id

def reopen(record):
    a=Analysis();a.set_image(WorkspaceStore().image(record['image_hash']),record['metadata'].get('image_filename',''))
    for key,value in record['metadata'].items():
        setattr(a,key,date.fromisoformat(value) if key=='launch_date' else value)
    a.product_id=record['id']
    a.visual_result=WorkspaceStore().visual_result(a.product_id,a.image_fingerprint)
    return a

def save_analysis(a):
    if not a.has_current_result():raise ValueError('A current completed analysis is required')
    store=WorkspaceStore()
    if store.analysis_exists(a.completed_job_id):return
    if not a.product_id:return
    snapshot={key:getattr(a,key) for key in ['analysis_id','product_name','product_type','description','launch_date','category_confirmed','review_acknowledged','image_fingerprint','forecast_result','business_inputs','visual_result']}
    from src.model_identity import model_identity
    snapshot.update(scientific_production_approved=False,model_provenance='Original immutable Phase 01 artifacts; 437 raw / 594 transformed features',model_versions=model_identity())
    WorkspaceStore().save_analysis(a.completed_job_id,a.product_id,snapshot)

def reopen_analysis(record):
    snapshot=record['snapshot'];a=Analysis()
    a.set_image(WorkspaceStore().image(snapshot['image_fingerprint']),'Saved product')
    for key,value in snapshot.items():
        if key in ['analysis_id','product_name','product_type','description','category_confirmed','review_acknowledged','forecast_result','business_inputs','visual_result']:
            setattr(a,key,value)
    a.launch_date=date.fromisoformat(snapshot['launch_date'])
    a.product_id=record['product_id'];a.completed_job_id=record['id']
    a.completed_analysis_id=a.analysis_id;a.completed_fingerprint=a.fingerprint();a.analysis_status='SUCCESS'
    a.recognition_result=a.forecast_result.get('recognition')
    a.recognition_fingerprint=a.image_fingerprint if a.recognition_result else ''
    return a
