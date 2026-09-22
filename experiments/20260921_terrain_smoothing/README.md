# RViz surface smoothing — 2026-09-21

Display-only change: adjacent observed cells share averaged corner heights and
vertex colours when within the existing step threshold and same hazard class.
Unknown areas remain holes; discontinuities and red hazards are preserved.
The estimation core, numeric surface fields, costmap and hazard thresholds are
unchanged. Raw cloud/slope displays are optional to remove rainbow overlap.

13 tests passed (colcon test_result.txt); package rebuilt successfully. New
analytic fixture tests verify shared corners, input immutability, unknown holes
and hazard/height edges. Live synthetic-domain simulator mesh sample recorded
1,652 triangles / 4,956 vertices, with a matching colour count. RViz was reloaded
with the new mesh configuration. No robot or simulator motion commands sent.

Desktop screenshot attempts captured the foreground simulator rather than RViz,
so no new screenshot is claimed as visual verification. Their files remain in
/tmp/terrain_geometry_live/. Live message and subscriber checks establish that
the mesh reaches RViz, not calibrated detection accuracy.

Dependencies: visualization_msgs added to package.xml; no installation needed.
Build/test commands remain in the terrain geometry guide. No training, mission
or resource performance experiment; energy/CPU/GPU/RAM/temperature/coverage and
path length not collected. See live_mesh.json for actual observed output.
