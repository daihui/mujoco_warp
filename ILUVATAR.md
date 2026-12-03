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
