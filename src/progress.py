"""Optional synchronous instrumentation. Events report work actually reached."""
STAGES = [('visual','Visual Recognition'),('validation','Product Validation'),
          ('text','Text Understanding'),('retrieval','Historical Similarity Retrieval'),
          ('fusion','Multimodal Feature Preparation'),('forecast','Demand Forecasting'),
          ('weekly','Weekly Forecast Reconciliation'),('uncertainty','Uncertainty Estimation')]

def emit(callback, stage, status, detail=''):
    if callback is not None:
        callback({'stage':stage,'status':status,'detail':detail})
