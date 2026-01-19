"""Hello Parallel Activity Sample - Trio Version

Demonstrates executing multiple activities in parallel.

Key differences from asyncio version:
- Uses Trio nursery pattern instead of asyncio.gather
- Activities must be async (defined with `async def`)
- Use trio.run() instead of asyncio.run()
"""

from datetime import timedelta
from typing import List

import trio
from temporalio.client import Client
from temporalio_trio import activity, workflow
from temporalio_trio.worker import Worker


@activity.defn
async def say_hello_activity(name: str) -> str:
    return f"Hello, {name}!"


@workflow.defn
class SayHelloWorkflow:
    @workflow.run
    async def run(self) -> List[str]:
        """Workflow that runs 5 activities in parallel using Trio nursery."""
        results: List[str] = []

        # Helper to capture result from activity
        async def run_activity(name: str) -> None:
            result = await workflow.execute_activity(
                say_hello_activity, name, start_to_close_timeout=timedelta(seconds=5)
            )
            results.append(result)

        # Run 5 activities at the same time using Trio nursery
        async with trio.open_nursery() as nursery:
            nursery.start_soon(run_activity, "user1")
            nursery.start_soon(run_activity, "user2")
            nursery.start_soon(run_activity, "user3")
            nursery.start_soon(run_activity, "user4")
            nursery.start_soon(run_activity, "user5")

        # Sort the results because they can complete in any order
        return list(sorted(results))


async def main():
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Create Trio-based worker
    async with Worker(
        client,
        task_queue="hello-parallel-activity-task-queue",
        workflows=[SayHelloWorkflow],
        activities=[say_hello_activity],
    ):
        # Execute the workflow
        result = await client.execute_workflow(
            SayHelloWorkflow.run,
            id="hello-parallel-activity-workflow-id",
            task_queue="hello-parallel-activity-task-queue",
        )
        print(f"Result: {result}")


if __name__ == "__main__":
    trio.run(main)
