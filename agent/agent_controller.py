"""
GVA 2.0 - Agent Controller
Orchestrates multi-step task planning and execution.
"""

from utils.logger import get_logger

logger = get_logger(__name__)


class AgentController(object):
    """
    Receives a planning intent, gets steps from TaskPlanner,
    previews the plan, executes via AutomationEngine, logs to memory.
    """

    def __init__(self, task_planner, executor, automation_engine, memory_manager):
        self.planner    = task_planner
        self.executor   = executor
        self.automation = automation_engine
        self.memory     = memory_manager
        logger.info("Agent controller ready.")

    def execute(self, intent, raw_input=""):
        """Plan and run a workflow. Returns final response string."""
        workflow_name = intent.get("workflow", "generic_session")
        logger.info("Agent: executing workflow '%s'", workflow_name)

        steps = self.planner.plan(intent)
        if not steps:
            return "I could not find a plan for {}.".format(
                workflow_name.replace("_", " ")
            )

        # Show plan
        preview = self.automation.preview_workflow(steps)
        print("\n🗺️   Plan: {}\n".format(preview))

        # Execute
        result = self.automation.run_workflow(workflow_name, steps)

        # Log
        self.memory.log_message("user", raw_input)
        self.memory.log_message("assistant", result)

        return result

    def available_workflows(self):
        names = self.planner.list_workflows()
        friendly = [n.replace("_", " ") for n in names]
        return "Available workflows: " + ", ".join(friendly) + "."
