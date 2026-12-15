"""UI orchestration only. All model and scientific operations use shared services."""
from uuid import uuid4
from application.state import AnalysisJob
from src import services


def recognize(analysis):
    if not analysis.image_bytes:
        raise ValueError("Upload a product image first.")
    if analysis.recognition_fingerprint != analysis.image_fingerprint:
        if analysis.image_features is None:
            analysis.image_features = services.image_features(analysis.image_bytes)
        result = services.recognize_product(analysis.image_bytes, top_k=3, features=analysis.image_features)
        analysis.recognition_result = result
        analysis.recognition_fingerprint = analysis.image_fingerprint
        if not analysis.product_type:
            analysis.product_type = result["suggested_type"]
    return analysis.recognition_result


def prepare_job(workspace):
    a = workspace.current
    if a.has_current_result():
        return "SUCCESS"
    try:
        if not a.image_bytes:
            raise ValueError("Upload a product image first.")
        services.load_image(a.image_bytes)
        category = services.validate_product_inputs(a.product_name, a.product_type, a.description, a.launch_date)
        recognize(a)
        if not category or not a.category_confirmed:
            a.analysis_status = "CONFIRMATION_REQUIRED"
            a.error_message = "Confirm the selected category before generating a forecast."
            return a.analysis_status
        if a.image_features is None:
            a.image_features=services.image_features(a.image_bytes)
        validation = services.check_product_consistency(a.image_bytes, a.product_name, category, a.description, features=a.image_features)
        a.validation_result = validation
        a.validation_fingerprint = a.fingerprint()
        if not validation["can_continue"] and not a.review_acknowledged:
            a.analysis_status = "REVIEW_REQUIRED"
            a.error_message = "Review the consistency warnings and correct the inputs or explicitly acknowledge your correction."
            return a.analysis_status
        a.pending_job = AnalysisJob(uuid4().hex, a.analysis_id, a.fingerprint(), a.image_bytes,
            a.product_name, category, a.description, a.launch_date, a.category_confirmed, a.review_acknowledged, a.image_features)
        a.analysis_status = "VALIDATED"
        a.error_message = ""
    except Exception as error:
        a.pending_job = None
        a.analysis_status = "DRAFT" if isinstance(error, (ValueError, OSError)) else "FAILED"
        a.error_message = str(error)
    return a.analysis_status


def execute_pending(workspace, progress=None):
    """Claim before inference. Reruns never automatically repeat a claimed job.

    Interrupted PROCESSING jobs require an explicit retry (new job ID). No
    background thread/global job store retains private user data.
    """
    with workspace.job_lock:
        a = workspace.current
        job = a.pending_job
        if a.has_current_result():
            return "SUCCESS"
        if not job or job.analysis_id != a.analysis_id or job.fingerprint != a.fingerprint():
            return "NO_PENDING_JOB"
        if job.job_id in a.attempted_jobs:
            return "INTERRUPTED" if a.analysis_status == "PROCESSING" else a.analysis_status
        if a.analysis_status != "VALIDATED":
            return "NO_PENDING_JOB"
        a.attempted_jobs.add(job.job_id)
        a.analysis_status = "PROCESSING"
        workspace.inference_calls += 1
    try:
        def report(event):
            a.processing_events.append(dict(event))
            if progress:progress(event)
        result = services.predict_validated_product(image=job.image_bytes, product_name=job.product_name,
            product_type=job.product_type, description=job.description, launch_date=job.launch_date,
            category_confirmed=job.category_confirmed, review_acknowledged=job.review_acknowledged, features=job.features,
            **({'progress_callback':report} if progress is not None else {}))
        # A cancelled script may finish after a reset/edit. Never attach its
        # result to a different draft or a newly prepared retry job.
        if (workspace.current is not a or a.pending_job is not job
            or a.fingerprint() != job.fingerprint):
            return "OUTDATED"
        a.recognition_result = result.get("recognition", a.recognition_result)
        a.validation_result = result.get("validation", a.validation_result)
        if result.get("status") != "SUCCESS":
            a.analysis_status = result.get("status", "FAILED")
            a.error_message = "The backend requires category confirmation or a consistency review. Return to the Studio."
            return a.analysis_status
        a.forecast_result = result
        a.completed_fingerprint = job.fingerprint
        a.completed_analysis_id = job.analysis_id
        a.completed_job_id = job.job_id
        a.analysis_status = "SUCCESS"
        a.error_message = ""
        workspace.remember()
        from application.persistence import save_analysis
        try:
            save_analysis(a)
        except Exception as error:
            a.error_message = f'Forecast completed, but local storage failed: {error}'
    except Exception as error:
        if workspace.current is a and a.pending_job is job:
            a.analysis_status = "FAILED"
            a.error_message = f"Analysis could not finish: {error}"
            if progress is not None and a.processing_events and a.processing_events[-1]['status']=='running':
                report({'stage':a.processing_events[-1]['stage'],'status':'failed','detail':'Operation failed; review the error below.'})
    return a.analysis_status
