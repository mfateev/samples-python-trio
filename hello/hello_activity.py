"""Hello Activity Sample - Trio Version

Demonstrates executing an activity from a workflow using the Trio async runtime.

Key differences from asyncio version:
- Activities must be async (defined with `async def`)
- Use trio.run() instead of asyncio.run()
- Import workflow from temporalio_trio instead of temporalio
- Import Worker from temporalio_trio.worker instead of temporalio.worker
"""

from dataclasses import dataclass
from datetime import timedelta

import trio
from temporalio.client import Client
from temporalio_trio import activity, workflow
from temporalio_trio.worker import Worker


# Input dataclass for the activity - same as asyncio version
@dataclass
class ComposeGreetingInput:
    greeting: str
    name: str


# Activity must be async in Trio SDK (no ThreadPoolExecutor needed)
@activity.defn
async def compose_greeting(input: ComposeGreetingInput) -> str:
    """Activity that composes a greeting message."""
    activity.logger.info("Running activity with parameter %s" % input)
    return f"{input.greeting}, {input.name}!"


# Workflow definition - same as asyncio version
@workflow.defn
class GreetingWorkflow:
    @workflow.run
    async def run(self, name: str) -> str:
        """Workflow that calls the compose_greeting activity."""
        return await workflow.execute_activity(
            compose_greeting,
            ComposeGreetingInput("Hello", name),
            start_to_close_timeout=timedelta(seconds=10),
        )


async def main():
    # Connect to Temporal server (uses standard asyncio client)
    client = await Client.connect("localhost:7233")

    # Create Trio-based worker
    async with Worker(
        client,
        task_queue="hello-activity-task-queue",
        workflows=[GreetingWorkflow],
        activities=[compose_greeting],
        # No activity_executor needed - Trio SDK uses async activities only
    ):
        # Execute the workflow and get result
        result = await client.execute_workflow(
            GreetingWorkflow.run,
            "World",
            id="hello-activity-workflow-id",
            task_queue="hello-activity-task-queue",
        )
        print(f"Result: {result}")


if __name__ == "__main__":
    trio.run(main)
