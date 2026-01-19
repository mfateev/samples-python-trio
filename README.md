# Temporal Python SDK Samples (Trio)

This is a collection of samples showing how to use the [Temporal Python SDK](https://github.com/temporalio/sdk-python) with the experimental [Trio async runtime](https://trio.readthedocs.io/).

These samples mirror the official [samples-python](https://github.com/temporalio/samples-python) but use Trio instead of asyncio.

> **Note**: This is experimental and not production-ready. The Trio-based SDK is a proof of concept.

## Prerequisites

* [uv](https://docs.astral.sh/uv/)
* [Temporal CLI installed](https://docs.temporal.io/cli#install)
* [Local Temporal server running](https://docs.temporal.io/cli/server#start-dev)
* [Rust toolchain](https://rustup.rs/) (for building the Rust bridge)

The SDK requires Python >= 3.10.

## Usage

This project depends on the experimental [python-trio-sdk](https://github.com/mfateev/python-trio-sdk) which includes a Rust bridge that must be built locally.

### Setup

1. Clone this repository alongside python-trio-sdk:
```bash
git clone https://github.com/mfateev/samples-python-trio
git clone https://github.com/mfateev/python-trio-sdk
```

2. Build the Rust bridge:
```bash
cd python-trio-sdk/temporalio_trio_bridge
# Requires maturin: pip install maturin
maturin build --release -o /tmp/wheels
cd ../..
```

3. Install samples dependencies:
```bash
cd samples-python-trio
uv sync
uv pip install /tmp/wheels/*.whl  # Install the built bridge
```

Then start the Temporal server:

```bash
temporal server start-dev
```

And run a sample:

```bash
uv run hello/hello_activity.py
```

## Key Differences from asyncio Samples

1. **Import from `temporalio_trio`** instead of `temporalio` for workflow/worker:
   ```python
   from temporalio_trio import workflow
   from temporalio_trio.worker import Worker
   ```

2. **Use `trio.run()`** instead of `asyncio.run()`:
   ```python
   if __name__ == "__main__":
       trio.run(main)
   ```

3. **Use `trio.sleep()`** in the main function instead of `asyncio.sleep()`:
   ```python
   await trio.sleep(1)  # Outside workflow
   ```

4. **Use `workflow.sleep()`** inside workflows (same as asyncio SDK):
   ```python
   await workflow.sleep(1)  # Inside workflow
   ```

## Samples

* [hello](hello) - Basic workflow and activity examples
  * [hello_activity](hello/hello_activity.py) - Execute an activity from a workflow
  * [hello_activity_async](hello/hello_activity_async.py) - Execute an async activity
  * [hello_activity_choice](hello/hello_activity_choice.py) - Execute activities based on input
  * [hello_activity_heartbeat](hello/hello_activity_heartbeat.py) - Activity with heartbeat
  * [hello_activity_retry](hello/hello_activity_retry.py) - Activity with retry policy
  * [hello_parallel_activity](hello/hello_parallel_activity.py) - Execute multiple activities (Trio nursery)
  * [hello_query](hello/hello_query.py) - Query a workflow

## Not Yet Implemented

The following samples from samples-python are not yet implemented due to missing features in the Trio SDK:

* `hello_activity_method` - Requires `execute_activity_method`
* `hello_signal` - Requires `workflow.wait_condition`
* `hello_child_workflow` - Requires `execute_child_workflow`
* `hello_continue_as_new` - Requires `continue_as_new`
* `hello_update` - Requires `@workflow.update`
* `hello_patch` - Requires `workflow.patched`
* `hello_local_activity` - Requires local activity support
* `hello_search_attributes` - Requires search attribute support

## Related Projects

* [python-trio-sdk](https://github.com/mfateev/python-trio-sdk) - The experimental Trio-based Temporal SDK
* [samples-python](https://github.com/temporalio/samples-python) - Official asyncio samples
