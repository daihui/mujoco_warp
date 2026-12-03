# Iluvatar v4.1.0 migration candidate

This branch is based on the upstream v4.1.0 release. The default `iluvatar` branch remains the validated v3.11.0 baseline; this is not yet a performance-qualified replacement.

## Ported and checked

- CCD output descriptor packing, BI-aware launch sizing/bounds, mesh support seed and packed-triangle Cholesky.
- Upstream already restores original GJK margins/sizes; retain its updated collision, solver and constraint implementations rather than overwriting them with older kernels.
- Exact two-pass collision sensor reduction (uint32 distance, then uint32 contact index): direct and graph regression passed on both GPUs.
- Use existing blocked Newton Cholesky on BI where the new sparse-tile uint64 atomicOr cannot compile.
- Per-Data BI Euler scratch allocation and reuse: soft-body ordinary Graph and Ant/clutter128 single-step ordinary Graph passed.

## Benchmark status

Detailed benchmark performance measurements are not included in this public repository.

The CPU daily matrix passed 8/8. NVIDIA rigid and robot cases passed; both backends passed the current-version rope and soft-body stable-sort/trajectory checks. Flexible work changed across versions (64-bit keys and different candidates). The original cloth fixture hits the 20-iteration limit on both backends; an independent 40-iteration diagnostic passes both.

BI multi-step ordinary graph capture remains blocked by an asynchronous allocation stall. Single-step Graph with retained Euler workspace works for the tested cases, but several BI performance regressions remain, notably SO-101, reBot, rope and ordinary/direct modes. Do not infer that all benchmark rows are equal-workload cross-version comparisons.

See [issue #1](https://github.com/daihui/mujoco_warp/issues/1) for the remaining validation before changing the default branch. Use the frozen `iluvatar-v3.11.0` branch for previously established baselines. External benchmark data, SDK and drivers are not distributed in this fork.

## Iluvatar performance candidate (December 2026)

The collision, constraint and solver optimizations in this candidate retain generic fallbacks. In particular, aggregated candidate/contact writes are restricted to supported topologies, and deterministic contact paths retain their original ordering. The shortened flex sort is a conservative topology-derived capacity bound for the geom-flex pass only; unsupported topology and flex-flex contacts retain the full capacity. No device-to-host count readback is required.

The following opt-in settings were used in the 1024-world BI benchmark. They are tuning controls, not a requirement for general model execution. Leave them unset on other devices unless separately validated.

- SO-101: `MJW_CONVEX_RESERVE_MANIFOLD=1`.
- Ant and humanoid: `MJW_PRIMITIVE_TWO=tile`, `MJW_CLUTTER_PRIMITIVE_BLOCK=64`.
- Clutter: `MJW_TUNE_DIAGONAL_MV=1`, `MJW_TUNE_NXN_WIDTH=64`, `MJW_CLUTTER_JT16=1`, `MJW_CLUTTER_PRIMITIVE=tile`, `MJW_CLUTTER_PRIMITIVE_BLOCK=128`, `MJW_CLUTTER_BP=prebound`.
- Rope, cloth and soft body: `MJW_FLEX_SORT_CAPACITY=static`, `MJW_TUNE_FLEX_JAC=1`, `MJW_P0_SCATTER_LANES=2`, `MJW_P0_SCATTER_ROWS=64`.
- Soft body additionally: `MJW_TUNE_TETRA_APPEND=tile`, `MJW_TUNE_TETRA_WIDTH=64`, `MJW_TUNE_FPS_WIDTH=64`, `MJW_TUNE_DIAGONAL_MV=1`.
- Cloth additionally: `MJW_P0_LS_FUSE_EQ=1`, `MJW_P0_LS_SHORT_ROWS=1`.

The BI candidate and contact aggregation defaults use 64 threads (`MJW_FLEX_CANDIDATE_APPEND=tile`, `MJW_FLEX_CANDIDATE_BLOCK=64`, `MJW_FLEX_CONTACT_AGG=1`). The topology-specific flex narrowphase can be disabled with `MJW_FLEX_NARROW_STATIC=0`. The full sort remains available with `MJW_FLEX_SORT_CAPACITY=off`. Rejected dynamic-sort, scalar specialization, line-search caching, and CG caching experiments are not included.

Regression tests in `collision_driver_test.py`, `solver_test.py`, and `flex_test.py` compare aggregated primitive contacts (including explicit pairs, independently positioned worlds and all contact fields) against the original kernel, sparse Jacobian scatter against a NumPy reference, and conservative flex capacity bounds across supported and unsupported topologies. Run the new cases with `python -m pytest mujoco_warp/_src/collision_driver_test.py mujoco_warp/_src/solver_test.py mujoco_warp/_src/flex_test.py -k "primitive_two_contact_aggregation or sparse_jacobian_scatter or geom_candidate_sort_bound"` on a configured GPU environment.

The candidate was checked on an Iluvatar GPU with the Iluvatar Warp development build and on an NVIDIA GPU with Warp 1.17.0, both using MuJoCo and MuJoCo-Warp 4.1.0. All nine representative conditional-graph scenes passed the existing benchmark correctness gates on both GPUs, and all six new targeted test cases passed on each GPU. Flexible scenes use the existing short-run stable-sort and trajectory checks; this is not a claim of universal long-run equivalence. See the PR for validation status and known limitations. No internal SDK, driver, model assets or benchmark artifacts are distributed here.

A follow-up check identified a possible performance regression in a soft-body scene on the NVIDIA backend. The correctness checks passed, but further performance validation is required before merging.
