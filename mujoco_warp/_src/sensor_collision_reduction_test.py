# Copyright 2025 The Newton Developers
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ==============================================================================

"""Regression for exact collision sensor reduction without uint64 atomics."""

import numpy as np
import warp as wp
from absl.testing import absltest

from mujoco_warp._src.sensor import _sensor_collision
from mujoco_warp._src.sensor import _sensor_collision_pack
from mujoco_warp._src.types import ContactType


class CollisionSensorReductionTest(absltest.TestCase):

  def test_distance_and_index_tie_break(self):
    wp.init()
    n = 1024
    nworld = 4
    rng = np.random.default_rng(8)
    dist = rng.normal(size=n).astype(np.float32)
    world = np.arange(n, dtype=np.int32) % 3
    dist[0] = dist[3] = -1000.0
    dist[1] = dist[4] = -900.0
    flags = np.full(n, int(ContactType.SENSOR), dtype=np.int32)
    flags[0] = 0
    pair = wp.array(np.tile([0, 0], (4, 1)), dtype=wp.vec2i)
    a = wp.array(dist, dtype=wp.float32)
    geoms = wp.array(np.tile([0, 1], (n, 1)), dtype=wp.vec2i)
    w = wp.array(world, dtype=wp.int32)
    f = wp.array(flags, dtype=wp.int32)
    count = wp.array([n], dtype=wp.int32)
    key = wp.empty((nworld, 1), dtype=wp.uint32)
    index = wp.empty((nworld, 1), dtype=wp.uint32)
    packed = wp.empty((nworld, 1), dtype=wp.uint64)

    def advance():
      key.fill_(0xFFFFFFFF)
      index.fill_(0xFFFFFFFF)
      for select_index in (False, True):
        wp.launch(_sensor_collision, dim=n, inputs=[2, pair, a, geoms, w, f, count, select_index], outputs=[key, index])
      wp.launch(_sensor_collision_pack, dim=(nworld, 1), inputs=[key, index], outputs=[packed])

    expected = np.full(nworld, 0xFFFFFFFF, dtype=np.uint32)
    for i in range(3):
      valid = np.flatnonzero((world == i) & (flags != 0))
      expected[i] = valid[np.argmin(dist[valid])]
    advance()
    wp.synchronize()
    np.testing.assert_array_equal(index.numpy().ravel(), expected)
    self.assertEqual(packed.numpy()[3, 0], np.iinfo(np.uint64).max)
    if wp.get_device().is_cuda:
      with wp.ScopedCapture(force_module_load=False) as capture:
        advance()
      for _ in range(3):
        wp.capture_launch(capture.graph)
      wp.synchronize()
      np.testing.assert_array_equal(index.numpy().ravel(), expected)


if __name__ == "__main__":
  absltest.main()
