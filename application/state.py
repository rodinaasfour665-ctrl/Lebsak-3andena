"""Pure session state and job lifecycle. Never put Workspace in a shared cache."""
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from uuid import uuid4
from threading import RLock
from application.similarity_state import SearchState

HISTORY_LIMIT = 10
INPUT_FIELDS = {"product_name", "product_type", "description", "launch_date", "category_confirmed", "review_acknowledged"}


@dataclass(frozen=True)
class AnalysisJob:
    job_id: str
    analysis_id: str
    fingerprint: str
    image_bytes: bytes
    product_name: str
    product_type: str
    description: str
    launch_date: date
    category_confirmed: bool
    review_acknowledged: bool
    features: object = None


@dataclass
class Analysis:
    analysis_id: str = field(default_factory=lambda: uuid4().hex)
    image_bytes: bytes | None = None
    image_filename: str = ""
    image_fingerprint: str = ""
    product_name: str = ""
    product_type: str = ""
    description: str = ""
    launch_date: date = field(default_factory=date.today)
    recognition_result: dict | None = None
    recognition_fingerprint: str = ""
    category_confirmed: bool = False
    validation_result: dict | None = None
    validation_fingerprint: str = ""
    review_acknowledged: bool = False
    forecast_result: dict | None = None  # complete validated service envelope
    completed_fingerprint: str = ""
    completed_analysis_id: str = ""
    analysis_status: str = "EMPTY"
    error_message: str = ""
    pending_job: AnalysisJob | None = None
    attempted_jobs: set = field(default_factory=set)
    completed_job_id: str = ""
    metadata: dict = field(default_factory=dict)
    product_id: str | None = None
    business_inputs: dict = field(default_factory=dict)
    image_features: object = None
    visual_result: dict | None = None
    processing_events: list = field(default_factory=list)

    def fingerprint(self):
        values = {"image": self.image_fingerprint, **{name: getattr(self, name) for name in sorted(INPUT_FIELDS)}}
        return sha256(json.dumps(values, sort_keys=True, default=str).encode()).hexdigest()

    def invalidate(self):
        had_result = self.forecast_result is not None or self.analysis_status == "OUTDATED"
        self.forecast_result = None
        self.completed_fingerprint = ""
        self.completed_analysis_id = ""
        self.pending_job = None
        self.processing_events = []
        self.validation_result = None
        self.validation_fingerprint = ""
        self.metadata = {}
        self.error_message = ""
        self.analysis_status = "OUTDATED" if had_result else "DRAFT"

    def update(self, **changes):
        if not set(changes).issubset(INPUT_FIELDS):
            raise ValueError("Unknown analysis field")
        changed = {key: value for key, value in changes.items() if getattr(self, key) != value}
        if not changed:
            return
        self.invalidate()
        if set(changed) - {"review_acknowledged"}:
            self.review_acknowledged = False
        if "product_type" in changed:
            self.category_confirmed = False
        for key, value in changed.items():
            setattr(self, key, value)

    def set_image(self, content, filename=""):
        content = bytes(content) if content else None
        fingerprint = sha256(content).hexdigest() if content else ""
        if fingerprint == self.image_fingerprint:
            self.image_filename = filename
            return
        self.invalidate()
        self.image_bytes, self.image_filename = content, filename
        self.image_fingerprint = fingerprint
        self.recognition_result = None
        self.image_features = None
        self.visual_result = None
        self.recognition_fingerprint = ""
        self.product_type = ""
        self.category_confirmed = False
        self.review_acknowledged = False
        if not content and not self.product_name:
            self.analysis_status = "EMPTY"

    def has_current_result(self):
        return (self.analysis_status == "SUCCESS" and self.forecast_result is not None
                and self.forecast_result.get("status") == "SUCCESS"
                and self.completed_analysis_id == self.analysis_id
                and self.completed_fingerprint == self.fingerprint())


@dataclass
class Workspace:
    current: Analysis = field(default_factory=Analysis)
    prediction_history: list = field(default_factory=list)
    inference_calls: int = 0
    component_events: int = 0
    job_lock: object = field(default_factory=RLock, repr=False, compare=False)
    similarity: SearchState = field(default_factory=SearchState)

    def new_analysis(self):
        self.current = Analysis()

    def remember(self):
        a = self.current
        if not a.has_current_result():
            raise ValueError("Cannot save an incomplete or outdated forecast")
        if any(item["job_id"] == a.completed_job_id for item in self.prediction_history):
            return
        self.prediction_history.append({"job_id": a.completed_job_id,
            "completed_at": datetime.now(timezone.utc).isoformat(), "analysis": deepcopy(a)})
        self.prediction_history[:] = self.prediction_history[-HISTORY_LIMIT:]

    def open_history(self, job_id):
        entry = next(item for item in self.prediction_history if item["job_id"] == job_id)
        self.current = deepcopy(entry["analysis"])
