# Iluvatar v4.1.0

This branch is based on the upstream MuJoCo-Warp v4.1.0 release. Use the frozen `iluvatar-v3.11.0` branch when reproducing previously established v3.11.0 baselines.

## Runtime compatibility

Use the corresponding [Iluvatar Warp branch](https://github.com/daihui/warp/tree/iluvatar), including the deterministic-atomic and capture-scratch fixes in [Warp PR #11](https://github.com/daihui/warp/pull/11). Ordinary and conditional graph execution require a compatible runtime with correct asynchronous allocation lifetimes, graph dependency traversal, and memory reclamation. Conditional graph execution is optional: set `WARP_ILUVATAR_CONDITIONAL_GRAPH=1` only on a runtime that actually supports conditional nodes. The flag is not a substitute for runtime support.

## Ported optimizations and correctness

- CCD descriptor packing, backend-aware launch sizing/bounds, mesh support initialization, and packed-triangle Cholesky.
- Retain upstream GJK geometry restoration and the v4.1 collision, solver and constraint algorithms.
- Exact two-pass collision sensor reduction, blocked Newton Cholesky fallback, and per-Data Euler scratch reuse.
- For deterministic flexible-contact qualification, enable `DeterminismType.ALL` and use a converged solver budget. A non-deterministic long trajectory near a zero-margin contact boundary can differ between independent executions even with identical model settings. Do not silently relax the physical tolerance or treat solver iteration-limit flags as success.

See [issue #1](https://github.com/daihui/mujoco_warp/issues/1) and [issue #5](https://github.com/daihui/mujoco_warp/issues/5) for validation and compatibility history. This fork does not distribute the internal SDK, runtime patches, benchmark assets or measurement data.
## Optional performance tuning

The collision, constraint and solver optimizations in this branch retain generic fallbacks. In particular, aggregated candidate/contact writes are restricted to supported topologies, and deterministic contact paths retain their original ordering. The shortened flex sort is a conservative topology-derived capacity bound for the geom-flex pass only; unsupported topology and flex-flex contacts retain the full capacity. No device-to-host count readback is required.

The following opt-in settings were used for selected Iluvatar workloads. They are tuning controls, not a requirement for general model execution. Leave them unset on other devices unless separately validated.

- SO-101: `MJW_CONVEX_RESERVE_MANIFOLD=1`.
- Ant and humanoid: `MJW_PRIMITIVE_TWO=tile`, `MJW_CLUTTER_PRIMITIVE_BLOCK=64`.
- Clutter: `MJW_TUNE_DIAGONAL_MV=1`, `MJW_TUNE_NXN_WIDTH=64`, `MJW_CLUTTER_JT16=1`, `MJW_CLUTTER_PRIMITIVE=tile`, `MJW_CLUTTER_PRIMITIVE_BLOCK=128`, `MJW_CLUTTER_BP=prebound`.
- Rope, cloth and soft body: `MJW_FLEX_SORT_CAPACITY=static`, `MJW_TUNE_FLEX_JAC=1`, `MJW_P0_SCATTER_LANES=2`, `MJW_P0_SCATTER_ROWS=64`.
- Soft body additionally: `MJW_TUNE_TETRA_APPEND=tile`, `MJW_TUNE_TETRA_WIDTH=64`, `MJW_TUNE_FPS_WIDTH=64`, `MJW_TUNE_DIAGONAL_MV=1`.
- Cloth additionally: `MJW_P0_LS_FUSE_EQ=1`, `MJW_P0_LS_SHORT_ROWS=1`.

The Iluvatar candidate and contact aggregation defaults use 64 threads (`MJW_FLEX_CANDIDATE_APPEND=tile`, `MJW_FLEX_CANDIDATE_BLOCK=64`, `MJW_FLEX_CONTACT_AGG=1`). The topology-specific flex narrowphase can be disabled with `MJW_FLEX_NARROW_STATIC=0`. The full sort remains available with `MJW_FLEX_SORT_CAPACITY=off`. Rejected dynamic-sort, scalar specialization, line-search caching, and CG caching experiments are not included.

## Regression tests

The targeted collision, sparse Jacobian scatter, flex capacity, and fixed-input contact-boundary tests are in `collision_driver_test.py`, `solver_test.py`, and `flex_test.py`. Test both direct execution and graph replay when the runtime supports them. Keep performance measurement separate from trajectory correctness; detailed benchmark data remain outside this public repository.
