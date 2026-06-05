"""
GVA 2.0 - Automation Engine
Runs ordered lists of workflow steps with progress display.
"""

import time
from utils.logger import get_logger

logger = get_logger(__name__)


class AutomationEngine(object):
    """
    Executes multi-step workflow plans returned by TaskPlanner.
    Each step is handed to CommandExecutor.
    """

    def __init__(self, settings, executor):
        self.settings   = settings
        self.executor   = executor
        self.step_delay = 0.6   # seconds between steps
        logger.info("Automation engine ready.")

    def run_workflow(self, workflow_name, steps=None):
        """Run all steps and return a final summary string."""
        if not steps:
            return "No steps found for workflow: {}".format(workflow_name)

        logger.info("Running workflow '%s' (%d steps)", workflow_name, len(steps))
        last_speech = ""

        for i, step in enumerate(steps, 1):
            desc = step.get("description", step.get("action", "Step {}".format(i)))
            print("   ⚙️   [{}/{}] {}".format(i, len(steps), desc))

            try:
                result = self.executor.execute_step(step)
                if result:
                    if step.get("action") == "speak":
                        last_speech = result
            except Exception as e:
                logger.error("Step %d failed: %s", i, e)

            time.sleep(self.step_delay)

        summary = last_speech or "Workflow {} complete. Ran {} steps.".format(
            workflow_name.replace("_", " "), len(steps)
        )
        logger.info("Workflow '%s' finished.", workflow_name)
        return summary

    def preview_workflow(self, steps):
        """Return a spoken description of what will happen."""
        if not steps:
            return "No steps in this workflow."
        descriptions = [
            step.get("description", step.get("action", "?"))
            for step in steps
        ]
        return "Here is what I will do: " + ", then ".join(descriptions) + "."
