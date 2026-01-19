"""Hello Activity Retry Sample - Trio Version

Demonstrates activity retry behavior when activities fail.

Key differences from asyncio version:
- Activities must be async (defined with `async def`)
- Use trio.run() instead of asyncio.run()
"""

from dataclasses import dataclass
from datetime import timedelta

import trio
from temporalio.client import Client
from temporalio.common import RetryPolicy
from temporalio_trio import activity, workflow
from temporalio_trio.worker import Worker


@dataclass
class ComposeGreetingInput:
    greeting: str
    name: str


@activity.defn
async def compose_greeting(input: ComposeGreetingInput) -> str:
    """Activity that fails the first 3 attempts, then succeeds.

    This demonstrates retry behavior - the SDK will automatically retry
    failed activities according to the retry policy.
    """
    attempt = activity.info().attempt
    print(f"Invoking activity, attempt number {attempt}")
    # Fail the first 3 attempts, succeed the 4th
    if attempt < 4:
        raise RuntimeError("Intentional failure")
    return f"{input.greeting}, {input.name}!"


@workflow.defn
class GreetingWorkflow:
    @workflow.run
    async def run(self, name: str) -> str:
        """Workflow that calls an activity with a custom retry policy.

        By default activities will retry with exponential backoff for
        an unlimited amount of time. Here we customize the policy to
        limit the maximum interval between retries.
        """
        return await workflow.execute_activity(
            compose_greeting,
            ComposeGreetingInput("Hello", name),
            start_to_close_timeout=timedelta(seconds=10),
            retry_policy=RetryPolicy(maximum_interval=timedelta(seconds=2)),
        )


async def main():
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Create Trio-based worker
    async with Worker(
        client,
        task_queue="hello-activity-retry-task-queue",
        workflows=[GreetingWorkflow],
        activities=[compose_greeting],
    ):
        # Execute the workflow (will retry activity until it succeeds)
        result = await client.execute_workflow(
            GreetingWorkflow.run,
            "World",
            id="hello-activity-retry-workflow-id",
            task_queue="hello-activity-retry-task-queue",
        )
        print(f"Result: {result}")


if __name__ == "__main__":
    trio.run(main)
