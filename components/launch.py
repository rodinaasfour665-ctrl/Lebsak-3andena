"""Real HTML/CSS/JS component using Streamlit v2 trigger communication."""
from pathlib import Path
import streamlit.components.v2 as v2

ROOT = Path(__file__).resolve().parents[1]
launch_component = v2.component("trendpilot_launch",
    html='<div class="tp-launch"><span class="tp-label">FROM PRODUCT TO DECISION</span>'
         '<p>One product. Four weeks of perspective.</p>'
         '<button type="button">Start Analysis <span aria-hidden="true">↗</span></button>'
         '<span class="tp-status" role="status" aria-live="polite"></span></div>',
    css=(ROOT / "frontend/css/tokens.css").read_text(encoding="utf-8") + (ROOT / "frontend/css/components.css").read_text(encoding="utf-8"),
    js=(ROOT / "frontend/js/interactions.js").read_text(encoding="utf-8"))


def handle_launch(workspace, action):
    if action != "start_analysis":
        return None
    workspace.component_events += 1
    return "studio"


def launch_action():
    return launch_component(key="tp_launch", on_action_change=lambda: None)
