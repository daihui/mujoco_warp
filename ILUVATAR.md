# Iluvatar development branch

This fork preserves and develops MuJoCo-Warp optimizations for Iluvatar GPUs while keeping the upstream project intact.

## Branches

- `main`: upstream history at fork creation.
- `iluvatar-v3.11.0`: frozen, previously benchmarked source baseline based on upstream v3.11.0.
- `iluvatar`: active development branch, initially identical to the frozen baseline apart from this document.

The frozen source includes the tested CCD parameter packing and geometry restoration fixes, adaptive launch sizing and bounds, mesh support seeding, contact/constraint processing, solver launch specialization, packed-triangle Cholesky and zero-sized sensor handling. Packed Cholesky and mesh seeding were adapted from Peter9606's MuJoCo-Warp work.

The previous benchmark environment used MuJoCo 3.11.0 and a compatible Iluvatar Warp build; NVIDIA comparison used Warp 1.17.0. Install a compatible Warp build and the project dependencies before installing the fork (see upstream README). To avoid replacing your selected Warp backend, install the project with `pip install --no-deps -e .` after preparing its dependencies.

## Development

The current upstream stable release is v4.1.0. Porting is tracked in [#1](https://github.com/daihui/mujoco_warp/issues/1); do not treat an unvalidated rebase as a new baseline.

Priority work:

- [#2 Flexible collision detection and contact deduplication](https://github.com/daihui/mujoco_warp/issues/2)
- [#3 CG solver kernels](https://github.com/daihui/mujoco_warp/issues/3)
- [#4 Sparse Newton/Hessian bottleneck](https://github.com/daihui/mujoco_warp/issues/4)
- [#5 Flexible trajectory validation](https://github.com/daihui/mujoco_warp/issues/5)
- [#6 Rigid broadphase work distribution](https://github.com/daihui/mujoco_warp/issues/6)

Use fixed model inputs and the same physical workload for comparisons, preserve correctness checks and benchmark candidate versus baseline on the same device. Benchmark scripts and external driver/runtime artifacts are kept separate from this source fork.
