"""Hello Activity Choice Sample - Trio Version

Demonstrates calling different activities based on workflow input.

Key differences from asyncio version:
- Activities must be async (defined with `async def`)
- Use trio.run() instead of asyncio.run()
"""

from dataclasses import dataclass
from datetime import timedelta
from enum import IntEnum
from typing import List

import trio
from temporalio.client import Client
from temporalio_trio import activity, workflow
from temporalio_trio.worker import Worker


# Activities that will be called by the workflow
@activity.defn
async def order_apples(amount: int) -> str:
    return f"Ordered {amount} Apples..."


@activity.defn
async def order_bananas(amount: int) -> str:
    return f"Ordered {amount} Bananas..."


@activity.defn
async def order_cherries(amount: int) -> str:
    return f"Ordered {amount} Cherries..."


@activity.defn
async def order_oranges(amount: int) -> str:
    return f"Ordered {amount} Oranges..."


# IntEnum for JSON serialization
class Fruit(IntEnum):
    APPLE = 1
    BANANA = 2
    CHERRY = 3
    ORANGE = 4


@dataclass
class ShoppingListItem:
    fruit: Fruit
    amount: int


@dataclass
class ShoppingList:
    items: List[ShoppingListItem]


@workflow.defn
class PurchaseFruitsWorkflow:
    @workflow.run
    async def run(self, shopping_list: ShoppingList) -> str:
        """Workflow that calls different activities based on input."""
        ordered: List[str] = []
        for item in shopping_list.items:
            # Choose activity based on fruit type
            if item.fruit is Fruit.APPLE:
                order_function = order_apples
            elif item.fruit is Fruit.BANANA:
                order_function = order_bananas
            elif item.fruit is Fruit.CHERRY:
                order_function = order_cherries
            elif item.fruit is Fruit.ORANGE:
                order_function = order_oranges
            else:
                raise ValueError(f"Unrecognized fruit: {item.fruit}")

            # Execute the chosen activity
            result = await workflow.execute_activity(
                order_function,
                item.amount,
                start_to_close_timeout=timedelta(seconds=5),
            )
            ordered.append(result)
        return "".join(ordered)


async def main():
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Create Trio-based worker
    async with Worker(
        client,
        task_queue="hello-activity-choice-task-queue",
        workflows=[PurchaseFruitsWorkflow],
        activities=[order_apples, order_bananas, order_cherries, order_oranges],
    ):
        # Execute the workflow with a shopping list
        result = await client.execute_workflow(
            PurchaseFruitsWorkflow.run,
            ShoppingList(
                [
                    ShoppingListItem(Fruit.APPLE, 8),
                    ShoppingListItem(Fruit.BANANA, 5),
                    ShoppingListItem(Fruit.CHERRY, 1),
                    ShoppingListItem(Fruit.ORANGE, 4),
                ]
            ),
            id="hello-activity-choice-workflow-id",
            task_queue="hello-activity-choice-task-queue",
        )
        print(f"Order result: {result}")


if __name__ == "__main__":
    trio.run(main)
