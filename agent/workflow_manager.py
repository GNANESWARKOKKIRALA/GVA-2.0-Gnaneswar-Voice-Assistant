"""
GVA 2.0 - Workflow Manager
CRUD for user-defined custom workflows stored as JSON.
"""

import json
from pathlib import Path
from typing import List
from utils.logger import get_logger

logger = get_logger(__name__)


class WorkflowManager(object):
    """Create, list, load, and delete custom workflow JSON files."""

    def __init__(self, settings, task_planner):
        self.wf_dir     = Path(str(settings.WORKFLOW_DIR))
        self.planner    = task_planner
        self.wf_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Workflow manager ready.")

    def create(self, name, steps):
        path = self.wf_dir / "{}.json".format(name)
        with open(str(path), "w") as f:
            json.dump({"name": name, "steps": steps}, f, indent=2)
        self.planner.register_workflow(name, steps)
        return "Workflow '{}' saved with {} steps.".format(name, len(steps))

    def delete(self, name):
        path = self.wf_dir / "{}.json".format(name)
        if path.exists():
            path.unlink()
            return "Workflow '{}' deleted.".format(name)
        return "No workflow named '{}' found.".format(name)

    def list_all(self):
        # type: () -> List[str]
        return [f.stem for f in self.wf_dir.glob("*.json")]

    def load(self, name):
        # type: (str) -> List[dict]
        path = self.wf_dir / "{}.json".format(name)
        if not path.exists():
            return []
        with open(str(path)) as f:
            return json.load(f).get("steps", [])
