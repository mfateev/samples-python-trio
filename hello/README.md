# Hello Samples (Trio)

These samples show basic workflow and activity features using the Trio async runtime.

To run, first see [README.md](../README.md) for prerequisites. Then, run the following from the root directory:

```bash
uv run hello/hello_activity.py
```

The result will be:

```
Result: Hello, World!
```

Replace `hello/hello_activity.py` in the command with any other example filename to run it.

## Samples

* [hello_activity](hello_activity.py) - Execute an activity from a workflow
* [hello_activity_async](hello_activity_async.py) - Execute an async activity from a workflow
* [hello_activity_choice](hello_activity_choice.py) - Execute activities based on dynamic input
* [hello_activity_heartbeat](hello_activity_heartbeat.py) - Demonstrate usage of heartbeat timeouts
* [hello_activity_retry](hello_activity_retry.py) - Activity retry on failure
* [hello_parallel_activity](hello_parallel_activity.py) - Execute multiple activities at once (using Trio nursery)
* [hello_query](hello_query.py) - Query a workflow

## Key Differences from asyncio Samples

1. Use `trio.run(main)` instead of `asyncio.run(main())`
2. Import `workflow` from `temporalio_trio` instead of `temporalio`
3. Import `Worker` from `temporalio_trio.worker` instead of `temporalio.worker`
4. Use `trio.sleep()` outside workflows, `workflow.sleep()` inside workflows
