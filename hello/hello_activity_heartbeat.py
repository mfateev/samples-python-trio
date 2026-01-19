"""Hello Activity Heartbeat Sample - Trio Version

Demonstrates activity heartbeating for long-running activities.

Key differences from asyncio version:
- Activities must be async (defined with `async def`)
- Use trio.sleep() instead of time.sleep() inside activities
- Use trio.run() instead of asyncio.run()
"""

from dataclasses import dataclass
from datetime import timedelta

import trio
from temporalio.client import Client
from temporalio_trio import activity, workflow
from temporalio_trio.worker import Worker


@dataclass
class ComposeGreetingInput:
    greeting: str
    name: str


@activity.defn
async def compose_greeting(input: ComposeGreetingInput) -> str:
    """Activity that heartbeats while doing work.

    All long-running activities should heartbeat to:
    1. Report progress to the server
    2. Detect cancellation requests
    """
    # Simulate long-running work with heartbeating
    for i in range(3):
        print(f"Heartbeating activity (iteration {i + 1}/3)")
        activity.heartbeat()
        await trio.sleep(1)  # Use trio.sleep in async activities

    return f"{input.greeting}, {input.name}!"


@workflow.defn
class GreetingWorkflow:
    @workflow.run
    async def run(self, name: str) -> str:
        """Workflow that calls a long-running activity with heartbeat timeout."""
        return await workflow.execute_activity(
            compose_greeting,
            ComposeGreetingInput("Hello", name),
            start_to_close_timeout=timedelta(seconds=10),
            # Always set a heartbeat timeout for long-running activities
            heartbeat_timeout=timedelta(seconds=2),
        )


async def main():
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Create Trio-based worker
    async with Worker(
        client,
        task_queue="hello-activity-heartbeating-task-queue",
        workflows=[GreetingWorkflow],
        activities=[compose_greeting],
    ):
        # Execute the workflow
        result = await client.execute_workflow(
            GreetingWorkflow.run,
            "World",
            id="hello-activity-heartbeating-workflow-id",
            task_queue="hello-activity-heartbeating-task-queue",
        )
        print(f"Result: {result}")


if __name__ == "__main__":
    trio.run(main)
