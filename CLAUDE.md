# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project goal

`aikf-mcp` will be an MCP server that makes the Augmented Information Kalman Filter (AI-KF)
technique easy to apply to any dynamical system: a user supplies a dynamics function `f` and
measurement function `h` (plus optional system/sensor descriptions), and the server produces a
fully trained AI-KF, an example trajectory + observability analysis, a comparison against
EKF/UKF/vanilla KF, and code for real-time use. See [plan.md](plan.md) for the full goal/output
list (kept intentionally short — treat it as the source of truth for scope, don't duplicate it
here).

The AI-KF itself comes from Cellini et al. 2025 ("Discovering and exploiting active sensing
motifs"): it fuses a neural-network state estimator into a Kalman filter using time-varying noise
covariances derived from BOUNDS, an empirical Fisher-information/Cramér-Rao-bound observability
method. `build_resources/bens_epid_paper_summary.md` and `build_resources/Bens_epic_paper.pdf` are
the primary reference for this method.

## Current state of the repository (read before assuming anything works)

This project is at a very early, pre-package stage — most of what's on disk is scaffolding or
reference material, not a working pipeline yet:

- **`main.py`** is an unimplemented stub ("Hello from aikf-mcp!"). No MCP server exists yet
  despite the project name/description.
- **`build_resources/`** holds reference implementations from a *related prior project*
  (Ben Cellini's planar-drone AI-KF work): `extended_kalman_filter.py` (EKF),
  `unscented_kalman_filter.py` (UKF), `planar_drone.py` (example nonlinear drone dynamics),
  `keras_ann_utility.py` / `generate_training_data_utility.py` / `plot_utility.py`, and two marimo
  notebooks (`A_planar_drone_AI_UKF.ipynb`, `B_empirical_nonlinear_observability_pybounds.ipynb`).
  Treat these as read-only material to study and adapt from, not as part of this project's
  package/import path.
- **`utils/`** is where this project's own code is being built. Some modules here already
  reference infrastructure that does not exist yet in this repo — `utils/trajectory_generator.py`
  and `utils/real_data_conversion.py` import `model.drone_simulator.DroneSimulator` and talk about
  `train.py` / `references/summaries/*.md`, none of which have been created yet. Don't assume a
  module mentioned in a docstring exists; check first.
- **Dependencies are incomplete.** `pyproject.toml` only declares `marimo` and `pybounds`, and
  `.venv` only has those installed (plus their transitive deps) — `numpy`, `pandas`, `scipy`,
  `matplotlib`, `tensorflow`/`keras`, `do-mpc`, and `casadi` are all imported somewhere under
  `utils/` or `build_resources/` but are **not installed**. Anything importing those will
  currently fail with `ModuleNotFoundError` until they're added via `uv add <package>`.
- **`testing/`** is not a pytest suite — `testing/test1.py` is a scratch marimo notebook (with a
  companion `testing/__marimo__/session/` autosave and `testing/layouts/test1.slides.json` slide
  layout), currently just rendering `plan.md`'s content in a cell. There is no automated test
  runner configured in this repo yet.

When picking up a task here, check whether the module/dependency you need actually exists before
building on top of it — a lot of what's referenced in docstrings is aspirational/planned rather
than present.

## Environment and commands

- Package/env management is via **uv** (Python >= 3.13, pinned via `.python-version`; lockfile is
  `uv.lock`).
- Install/sync the environment: `uv sync`
- Add a new dependency: `uv add <package>`
- Run the main entry point: `uv run main.py`
- Run any script inside the venv (so `import numpy` etc. resolve once installed):
  `uv run python <path/to/script.py>`
- Launch a marimo notebook (edit mode): `uv run marimo edit build_resources/A_planar_drone_AI_UKF.ipynb`
  or `uv run marimo edit testing/test1.py`
- `utils/trajectory_generator.py` and `utils/real_data_conversion.py` are written as standalone
  scripts with their own `argparse` CLIs (`python3 utils/trajectory_generator.py --help`,
  `python3 utils/real_data_conversion.py --help`) — but note the missing-dependency/missing-module
  caveats above before expecting them to run.

## Architecture notes

- **`utils/pybounds_compat.py`** patches `pybounds.Simulator` at runtime to tolerate numpy
  versions that no longer allow implicit size-1-array-to-scalar conversion. Call
  `patch_pybounds_simulator_time_conversion()` before constructing *any* `pybounds.Simulator` (or
  subclass, e.g. a future `DroneSimulator`) — the patch only affects methods captured as callbacks
  at `__init__` time, so patching after construction is a no-op.
- **Trajectory data convention**: both `utils/trajectory_generator.py` (simulated data) and
  `utils/real_data_conversion.py` (real flight-log data) converge on the same on-disk format so
  downstream training code can treat real and simulated trajectories interchangeably:
  - one gzip-compressed CSV per trajectory, columns prefixed `state_*` / `input_*` / `meas_*`
    (plus a bare `time` column),
  - a sibling `manifest.csv` in the same directory with columns `filename, index, seed,
    params_json` — `params_json` is a JSON blob of per-trajectory metadata (motif name,
    randomized motif parameters, source, dt, length, etc.), appended to incrementally as each
    trajectory finishes.
  - Both writers save atomically (write to `<name>.tmp`, then `Path.replace`) and validate
    "already done" by re-reading the existing file rather than trusting its mere presence — this
    guards against a previous run being killed mid-write and leaving a truncated file that would
    otherwise be silently treated as finished forever. Preserve this pattern in any new
    data-generation/conversion script.
- **`utils/ann_utility.py`** builds the small feed-forward MLP (3x64 ReLU + linear output, per the
  reference paper's altitude-estimator architecture) that acts as the AI-KF's data-driven state
  estimator, plus a `build_windowed_dataset()` helper that turns one trajectory dataframe into
  windowed `(X, y)` training arrays, and `save_model_complete()`/`load_model_complete()` for a
  weights+JSON-config round trip. Model weights must be saved with a filename literally ending in
  `.weights.h5` (Keras 3 requirement) — the reference `keras_ann_utility.py` in `build_resources/`
  used the older `_weights.h5` convention and is not directly compatible.
- **`utils/figure_functions.py`** and **`utils/fly_plot_lib.py`** are plotting helpers carried over
  from the Cellini-lab code style (colorline trajectory plots, π-formatted axes, LaTeX symbol
  lookup via `LatexStates`, log-scale heatmaps of estimator error covariance). `util.py` has small
  shared numeric helpers (angle wrapping/unwrapping, range-of-values).
- **`utils/trajectory_visualizer.py`** is a generic viewer for any trajectory file following the
  `state_`/`input_`/`meas_` column convention above — it discovers column groups by prefix rather
  than hardcoding variable names, so it works for any system's trajectories, not just the
  Crazyflie/drone example.
