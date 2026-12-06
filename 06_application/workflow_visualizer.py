
import time
from datetime import datetime, timezone

import chainlit as cl


def utc_now() -> str:

    return datetime.now(timezone.utc).isoformat()


class WorkflowVisualizer:

    def __init__(self):

        self.parent = None
        self.active_steps = {}
        self.completed_steps = []
        self.start_time = None
        self.statuses = []

    # 1. Initialize the parent workflow
    async def start(self):

        self.start_time = time.perf_counter()

        self.parent = cl.Step(
            name="Financial Multi-Agent Workflow",
            type="run",
        )

        self.parent.start = utc_now()

        self.parent.output = "Initializing workflow..."

        await self.parent.send()

    # 2. Display workflow status
    async def status(self, content: str):

        self.statuses.append(content)

        self.parent.output = "\n".join(
            self.statuses
        )

        await self.parent.update()

    # 3. Create a specialist execution step
    async def agent_start(
        self,
        agent: str,
        task: str,
    ):

        step = cl.Step(
            name=f"{agent.title()} Agent",
            type="tool",
            parent_id=self.parent.id,
        )

        step.start = utc_now()
        step.input = task
        step.output = "Executing..."

        await step.send()

        self.active_steps[agent] = {
            "step": step,
            "start_time": time.perf_counter(),
        }

    # 4. Complete a specialist execution step
    async def agent_end(self, agent: str):

        item = self.active_steps.pop(
            agent,
            None,
        )

        if item is None:
            return

        step = item["step"]

        elapsed = (
            time.perf_counter()
            - item["start_time"]
        )

        step.output = (
            "Execution completed.\n\n"
            f"Observed duration: {elapsed:.2f}s"
        )

        step.end = utc_now()

        await step.update()

        self.completed_steps.append({
            "agent": agent,
            "step": step,
            "elapsed": elapsed,
        })

    # 5. Add specialist results from the final event
    async def attach_results(self, results: list):

        for item, result in zip(
            self.completed_steps,
            results,
        ):

            if item["agent"] != result["agent"]:
                continue

            step = item["step"]

            step.output = (
                f"{result.get('answer', '')}\n\n"
                "---\n"
                f"Observed duration: "
                f"{item['elapsed']:.2f}s"
            )

            await step.update()

    # 6. Finalize the workflow
    async def finish(self, result: dict):

        elapsed = (
            time.perf_counter()
            - self.start_time
        )

        self.parent.output = (
            "\n".join(self.statuses)
            + "\n\nWorkflow completed.\n\n"
            + f"Specialist executions: "
            f"{result['specialist_executions']}\n"
            + f"Server execution time: "
            f"{result['execution_time_seconds']:.2f}s\n"
            + f"Observed total duration: "
            f"{elapsed:.2f}s"
        )

        self.parent.end = utc_now()

        await self.parent.update()

    # 7. Mark unfinished steps as failed
    async def fail(self, reason: str):

        for item in self.active_steps.values():

            step = item["step"]
            step.is_error = True
            step.output = reason
            step.end = utc_now()

            await step.update()

        self.active_steps.clear()

        self.parent.is_error = True
        self.parent.output = reason
        self.parent.end = utc_now()

        await self.parent.update()
