"""Hello Activity Async Sample - Trio Version

Demonstrates executing an async activity from a workflow.

Note: In the Trio SDK, ALL activities must be async. This sample shows
that activities can perform async I/O operations using trio.

Key differences from asyncio version:
- Activities use trio.sleep() instead of asyncio.sleep()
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
    """Async activity that performs async operations.

    In the Trio SDK, all activities are naturally async and can use
    trio's async primitives like trio.sleep(), trio.open_nursery(), etc.
    """
    activity.logger.info("Running async activity with parameter %s" % input)
    # Simulate async I/O operation
    await trio.sleep(0.1)
    return f"{input.greeting}, {input.name}!"


@workflow.defn
class GreetingWorkflow:
    @workflow.run
    async def run(self, name: str) -> str:
        """Workflow that calls an async activity."""
        return await workflow.execute_activity(
            compose_greeting,
            ComposeGreetingInput("Hello", name),
            start_to_close_timeout=timedelta(seconds=10),
        )


async def main():
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Create Trio-based worker
    async with Worker(
        client,
        task_queue="hello-activity-async-task-queue",
        workflows=[GreetingWorkflow],
        activities=[compose_greeting],
    ):
        # Execute the workflow and get result
        result = await client.execute_workflow(
            GreetingWorkflow.run,
            "World",
            id="hello-activity-async-workflow-id",
            task_queue="hello-activity-async-task-queue",
        )
        print(f"Result: {result}")


if __name__ == "__main__":
    trio.run(main)
