# TachyonPulse

TachyonPulse is an experimental Python profiling project. Its current core offers:

- In-process stack snapshots of Python threads with `sys._current_frames()`.
- Process and OS-thread metadata collection through `psutil`.
- External process sampling through the separate `py-spy` command-line tool.
- Versioned JSON export for in-process stack samples.

The project does not claim zero profiling overhead. The sampling implementation
has not been benchmarked for production use.

## Requirements and installation (Windows)

The currently tested interpreter is Python 3.11.9. Python 3.10 or newer is
required by the current type syntax. `sys._current_frames()` is a CPython
implementation detail, so in-process stack capture is intended for CPython.

Create and activate a virtual environment, then install dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

`psutil` provides cross-platform process and thread inspection. `py-spy` is a
separate sampling profiler used only for external process attachment; its
Windows attach operation may require an elevated terminal or suitable process
permissions.

## Run a target workload

Start the sample CPU workload in one PowerShell terminal:

```powershell
python workload\cpu_workload.py --duration 60
```

The workload prints its process ID. While it is running, attach from another
terminal:

```powershell
python -c "from profiler.engine.process_attacher import attach_to_process; print(attach_to_process(12345, duration=10, output='profiles/target.svg'))"
```

Replace `12345` with the printed process ID. The result identifies the `py-spy`
backend and the generated SVG path. Open `profiles\target.svg` in a browser to
view the flame graph. The attach operation validates the target, command exit
status, and generated output; access-denied and timeout failures are surfaced.

The equivalent CLI command uses documented py-spy arguments:

```powershell
py-spy record --pid 12345 --duration 10 --output profiles\target.svg
```

## In-process sampling and JSON export

The `Sampler` captures stacks belonging to its own Python process and returns
timestamped samples. It does not attach to another process:

```powershell
python -c "from profiler.engine.sampler import Sampler; from profiler.exporters.json_exporter import export_profile; samples = Sampler(interval_ms=100, max_samples=1000).start(duration_seconds=5); print(export_profile(samples, 'profiles/session.json'))"
```

JSON output uses schema version `1.0`, with session timestamps, current-process
metadata, sampling totals, and each sample's per-thread stack. `thread_id` and
`python_thread_id` in stack samples are Python thread identifiers;
`native_thread_id` is the operating-system thread ID. OS thread CPU times are
available from `get_process_threads()` where `psutil` supports them.

To inspect this process from Python:

```powershell
python -c "import os; from profiler.collectors.process_inspector import get_process_info; print(get_process_info(os.getpid()))"
```

## Module responsibilities

- `profiler\collectors\process_inspector.py`: portable process metadata and
  normalized process lookup/access errors.
- `profiler\collectors\thread_collector.py`: OS thread IDs/CPU times and
  matching Python thread identifiers for the current process.
- `profiler\collectors\frame_collector.py` and `stack_collector.py`: Python
  frame formatting and in-process thread stack capture.
- `profiler\engine\sampler.py`: bounded, interval-based current-process
  sampling with safe stop signaling.
- `profiler\engine\process_attacher.py`: the isolated external py-spy backend.
- `profiler\exporters\json_exporter.py`: versioned JSON export for in-process
  samples. py-spy's SVG output remains in py-spy's own format.

## Platform and backend limitations

- The development and validation target is Windows. `psutil` is cross-platform
  and py-spy upstream lists Windows and Linux support, but attachment depends
  on OS permissions, Python implementation/version support, and a working
  py-spy installation.
- In the checked Windows environment (64-bit CPython 3.11.9 and py-spy 0.4.4),
  both attaching to a running workload and asking py-spy to launch it failed
  with `Failed to find python version from target process`. The CLI options
  were verified, but successful external profiling was not. Confirm
  compatibility with the target Python distribution before relying on a
  profile; py-spy documents that Python symbol/PDB availability can affect
  interpreter discovery ([py-spy FAQ](https://github.com/benfred/py-spy#how-does-py-spy-work)).
- In-process snapshots are for the current process only; they cannot inspect
  Python frames in another process.
- External py-spy output is a py-spy flame graph, not the TachyonPulse JSON
  schema. No conversion or shared API is implied.
- Tachyon integration is pending. This project was inspected under Python
  3.11.9, where `profiling.sampling` is not installed. Do not rely on the
  previous prototype's unverified `python -m profiling.sampling attach`
  command, options, or claimed Python 3.15 requirement until an official API
  and supported runtime are verified.
- Linux is not claimed as a tested deployment target. Keep future backend
  implementations separate from the shared process/thread metadata contract.
