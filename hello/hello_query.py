"""Hello Query Sample - Trio Version

Demonstrates querying a running workflow.

Key differences from asyncio version:
- Use workflow.sleep() instead of asyncio.sleep() inside workflows
- Use trio.sleep() instead of asyncio.sleep() outside workflows
- Use trio.run() instead of asyncio.run()
"""

import trio
from temporalio.client import Client
from temporalio_trio import workflow
from temporalio_trio.worker import Worker


@workflow.defn
class GreetingWorkflow:
    def __init__(self) -> None:
        self._greeting = "<no greeting>"

    @workflow.run
    async def run(self, name: str) -> None:
        """Workflow that sets a greeting, waits, then changes it.

        The greeting can be queried at any time, even after the
        workflow completes.
        """
        # Set the greeting, wait 2 seconds, then change it
        self._greeting = f"Hello, {name}!"
        await workflow.sleep(2)  # Use workflow.sleep inside workflows
        self._greeting = f"Goodbye, {name}!"
        # Workflow ends here, but queries still work

    @workflow.query
    def greeting(self) -> str:
        """Query handler that returns the current greeting."""
        return self._greeting


async def main():
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Create Trio-based worker
    async with Worker(
        client,
        task_queue="hello-query-task-queue",
        workflows=[GreetingWorkflow],
    ):
        # Start the workflow (don't wait for completion)
        handle = await client.start_workflow(
            GreetingWorkflow.run,
            "World",
            id="hello-query-workflow-id",
            task_queue="hello-query-task-queue",
        )

        # Query immediately - should see "Hello, World!"
        result = await handle.query(GreetingWorkflow.greeting)
        print(f"First greeting result: {result}")

        # Wait a few seconds, then query again
        await trio.sleep(3)  # Use trio.sleep outside workflows
        result = await handle.query(GreetingWorkflow.greeting)
        print(f"Second greeting result: {result}")


if __name__ == "__main__":
    trio.run(main)
