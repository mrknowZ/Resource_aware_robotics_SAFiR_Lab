#!/usr/bin/env python3
"""spawn_guard.py -- make underground spawn impossible on /Game/CityMap.

Run this immediately after pressing Play, BEFORE any capture / teleop / ROS
bridge.  It measures where the ground actually is, puts each vehicle on it,
proves the contact is real, and only then exits 0.

    python3 scripts/spawn_guard.py                 # guard Husky1 + Drone1
    python3 scripts/spawn_guard.py --dry-run       # print the plan, connect to nothing
    python3 scripts/spawn_guard.py --self-test     # offline check of the decision logic
    python3 scripts/spawn_guard.py --no-takeoff    # leave Drone1 resting on the ground


================================================================================
WHY THE OBVIOUS FIXES DO NOT WORK
================================================================================

*Hardcoding the ground height.*  On CityMap the CesiumGeoreference height is an
uncalibrated default, so the ground sits ~193 m below the AirSim datum.  That
number is a property of one georeference on one map on one day.  It is also
NOT the same number for every vehicle -- see FRAMES below.  Nothing here
hardcodes it; it is measured every run.

*scripts/hercules_preflight_clear_spawn.py.*  It only nudges while
`simGetCollisionInfo().has_collided` is True.  The actual failure mode is the
opposite: the vehicle falls through un-streamed Cesium tile collision into
empty space, where nothing is collided and the script is a no-op.

*scripts/capture_recorder.py.*  Its rescue teleports to z=-2.0 and its takeoff
does `moveToZAsync(-10.0)` / waits for `z < -8.0`.  Both assume ground z == 0.
On CityMap that commands the drone ~200 m into the sky.

*simTestLineOfSightBetweenPoints as a ground probe.*  Rejected, with reasons:
it converts its GeoPoint arguments through `settings.origin_geopoint`
(Unreal/Plugins/AirSim/Source/WorldSimApi.cpp:843-852) -- i.e. through exactly
the georeference we cannot trust -- and traces on `ECC_Visibility`
(WorldSimApi.cpp:860), which is not the channel the vehicle bodies collide on.
A "ground height" from it would be an answer in an untrustworthy frame,
measured against possibly-different geometry.


================================================================================
HOW THE GROUND IS MEASURED (and why that is trustworthy)
================================================================================

PRIMARY: gravity settle probe, confirmed by a nudge-and-return test.

  1. Put the vehicle at a release altitude that is verified clear air (the
     vehicle's own NED origin, z = 0, is its spawn point; if it turns out not
     to be clear the release altitude is raised geometrically until a real
     free-fall is observed).
  2. Make the vehicle passive (multirotor disarmed, car braked + handbrake) so
     no controller is fighting gravity, and zero its velocity.
  3. Let physics run in metered windows.  Each window is classified from
     measured sim time, measured z and the sim's own reported gravity
     (`simGetGroundTruthEnvironment().gravity`, so 9.81 is not hardcoded
     either):
         FREE_FALL -- z advanced by ~= v*dt + 0.5*g*dt^2   (empty space)
         SUPPORTED -- z advanced by much less than that     (something holds it)
         LATCHED   -- velocity is *exactly* 0.0, no fresh contact, but sim time
                      is advancing (the FastPhysicsEngine ground-lock bug)
         STALLED   -- sim time is not advancing at all (someone else paused it)
  4. Descent speed is clamped (`--max-fall-speed`) by rewriting the velocity
     every window.  This is what stops the vehicle building up ~60 m/s and
     tunnelling straight through a thin Cesium tile surface -- which is the
     mechanism that puts it underground in the first place.
  5. SETTLED is declared only when speed and dz stay inside tolerance for
     `--settle-window` seconds of SIM time (not wall time).
  6. CONFIRMATION: the vehicle is then lifted `--nudge` metres and dropped
     again.  If it comes back to the same z within `--nudge-tol`, that z is
     the ground.

  Why this is trustworthy: it measures the one quantity that actually matters
  -- the altitude at which *this* engine, using *this* vehicle's collision
  shape, against *whatever tile geometry has actually streamed*, stops the
  vehicle.  It needs no georeference, no geodetic conversion, no unit
  assumption, no sensor configuration and no knowledge of the map.  And the
  nudge test falsifies the one thing a single settle cannot distinguish: a
  ground-lock latch, which does not reproduce when you drop onto it twice.

CROSS-CHECK (never gating): LiDAR.  Both vehicles carry a 16-channel LiDAR.
Read carefully, the points come back in the SENSOR BODY frame
(Unreal/Plugins/AirSim/Source/UnrealSensors/UnrealLidarSensor.cpp:361,
`transformToBodyFrame(...)`) and `LidarData.pose` is the sensor's pose
RELATIVE TO THE VEHICLE, not a world pose, because these sensors are not
`external` (AirLib/include/sensors/lidar/LidarSimple.hpp:105-111).  So the
world-NED height of a return is
      vehicle_pos + R(vehicle_q) * (lidar_pos + R(lidar_q) * point)
which this script computes.  It is only a cross-check because (a) for SimMode
"Hero" the vertical FOV defaults to +10/-10 degrees, not downward-looking
(AirLib/include/sensors/lidar/LidarSimpleParams.hpp:80-95), so ground returns
are grazing, and (b) Husky1's LiDAR is documented to hit its own body at
0.425 m.  Disagreement is printed, never acted on.


================================================================================
simPause: CAN IT FREEZE PHYSICS WHILE TILES STREAM?  (short answer: no)
================================================================================

The API exists in this build:
  PythonClient/hercules_cosysairsim/client.py:112  simPause(is_paused)
  PythonClient/hercules_cosysairsim/client.py:121  simIsPause()
  PythonClient/hercules_cosysairsim/client.py:130  simContinueForTime(seconds)
  PythonClient/hercules_cosysairsim/client.py:139  simContinueForFrames(frames)
bound server-side on the SHARED base server, so either RPC port drives it:
  AirLib/src/api/RpcLibServerBase.cpp:103,107,111,115  ->  getWorldSimApi()->...
and `ASimModeWorldHero` (Unreal/.../Vehicles/Multirotor/SimModeWorldHero.h:14)
inherits `ASimModeWorldBase` without overriding pause, so one call freezes the
one shared physics world that both Husky1 and Drone1 live in.

BUT `ASimModeWorldBase::pause` does two things
(Unreal/Plugins/AirSim/Source/SimMode/SimModeWorldBase.cpp:95-99):
    physics_world_->pause(is_paused);
    ASimModeBase::pause(is_paused);   // -> UGameplayStatics::SetGamePaused()
and `SetGamePaused` stops actor ticking.  `ACesium3DTileset` sets
`bCanEverTick = true` but never `bTickEvenWhenPaused`
(Plugins/CesiumForUnreal/.../Private/Cesium3DTileset.cpp:97-98); the only
thing in the whole Cesium runtime that opts into ticking while paused is the
`AmortizedDestructor` (CesiumLifetime.cpp:68).  The tileset's `Tick` is what
drives tile selection and load completion.

    => simPause(True) freezes the falling vehicle AND freezes tile streaming.
       "Pause, wait for tiles, unpause" would wait forever.

What DOES work is stepping.  `simContinueForTime(dt)` un-pauses, advances dt,
guarantees at least one rendered frame, and re-pauses
(SimModeWorldBase.cpp:101-118), so Cesium ticks and streams inside each step
while the vehicle can only move for dt.  This script therefore uses stepping,
not holding, and it uses it for a second reason: a known dt makes the
free-fall predicate exact.  `ClockType` is already "SteppableClock" in
settings.json, which is what makes this safe; `--stepping` is `auto` and falls
back to wall-clock sleeps if the live settings say otherwise.  Since a step
leaves the sim paused, every exit path (including SIGINT/SIGTERM) calls
simPause(False).

Use `--stepping off` if the synced ROS node (ros2/.../airsim_node_hercules_synced.cpp,
which drives simPause/simContinueForTime itself) is already running -- two
steppers must not fight.

`--stepping off` is also the escape hatch if anything misbehaves while stepping:
it never pauses the sim at all, using wall-clock windows and measuring the sim
dt that actually elapsed.  The one behaviour to watch on the first live run is
that simSetVehiclePose / simSetKinematics are issued between steps, i.e. while
the sim is paused; they go through UAirBlueprintLib::RunCommandOnGameThread
(PawnSimApi.cpp:483), and the game thread keeps servicing task-graph work while
paused, so they should complete -- but if a write ever appears to hang, run
with `--stepping off` and everything else behaves identically.

While waiting for tiles between attempts the vehicle is held by RE-TELEPORTING
it to the release altitude at `--hold-hz`, not by pausing, precisely because
pausing would stop the tiles from arriving.


================================================================================
FRAMES -- READ THIS BEFORE REUSING A GROUND HEIGHT
================================================================================

`simGetVehiclePose` returns NED relative to THAT VEHICLE'S OWN spawn point:
`NedTransform::local_ned_offset_ = pivot->GetActorLocation()`
(Unreal/Plugins/AirSim/Source/NedTransform.cpp:15-19), and PawnSimApi builds
one NedTransform per pawn (PawnSimApi.cpp:22).  Husky1 spawns at Z=0 and
Drone1 at Z=-1.0 in settings.json, so the SAME physical ground reads ~1 m
different to the two vehicles.

Consequence: scripts/autonomous_avoid_capture.py:67-69 takes Husky1's z as
"ground" and commands Drone1 to `ground - hover_agl` -- that carries a ~1 m
bias.  This script measures the ground SEPARATELY for each vehicle and never
shares the number; it only reports the difference as a diagnostic.


================================================================================
EXIT CODES
================================================================================
  0  PASS    every requested vehicle is on confirmed ground (and, unless
             --no-takeoff, Drone1 is hovering at --hover-agl above it)
  1  FAIL    ground never found: the vehicle kept falling past --fall-budget on
             every attempt.  Tiles are not streaming.  Wait longer / raise
             --timeout / check the Cesium token.
  2  FAIL    ground was found but a vehicle would not settle on it (embedded,
             bouncing, or ends up on its roof beyond --max-tilt)
  3  FAIL    multirotor ground-lock could not be escaped within --escape-tries
  4  FAIL    environment/API problem (cannot connect, vehicle missing, sim
             clock not advancing, wrong SimMode)
  5  ABORT   interrupted (SIGINT/SIGTERM); the sim is un-paused on the way out

Idempotent: re-running when everything is already correct re-measures, finds
the vehicles already settled, and exits 0 having changed (almost) nothing.  It
never calls reset(), never touches vehicles it was not asked about, and always
leaves the sim un-paused.
"""

from __future__ import annotations

import argparse
import json
import math
import signal
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

AIRSIM_PYTHON_CLIENT = "/home/holetown/hercules_ws/HERCULES/PythonClient"

EXIT_OK = 0
EXIT_NO_GROUND = 1
EXIT_NO_SETTLE = 2
EXIT_GROUND_LOCK = 3
EXIT_ENV = 4
EXIT_ABORT = 5

EXIT_MEANING = {
    EXIT_OK: "PASS",
    EXIT_NO_GROUND: "FAIL: ground never found (tiles not streaming)",
    EXIT_NO_SETTLE: "FAIL: ground found but vehicle would not settle",
    EXIT_GROUND_LOCK: "FAIL: multirotor ground-lock not escaped",
    EXIT_ENV: "FAIL: environment/API problem",
    EXIT_ABORT: "ABORT: interrupted",
}

# Step classifications.
FREE_FALL = "FREE_FALL"
SUPPORTED = "SUPPORTED"
LATCHED = "LATCHED"
STALLED = "STALLED_CLOCK"

# Drop-probe outcomes.
SETTLED = "SETTLED"
FELL_THROUGH = "FELL_THROUGH"
NO_SETTLE = "NO_SETTLE"
GROUND_LOCK = "GROUND_LOCK"
CLOCK_STALL = "CLOCK_STALL"
TIMEOUT = "TIMEOUT"


# --------------------------------------------------------------------------- #
# Pure helpers -- no AirSim import, exercised by --self-test
# --------------------------------------------------------------------------- #


@dataclass
class Sample:
    """One observation of a vehicle.  All times in seconds of SIM time."""

    sim_t: float
    x: float
    y: float
    z: float  # NED: +z is DOWN
    vz: float
    speed: float
    roll: float
    pitch: float
    collided: bool
    collision_t: float
    collision_obj: str
    penetration: float

    def contact_age(self) -> float:
        if not self.collided or self.collision_t <= 0.0:
            return float("inf")
        return self.sim_t - self.collision_t


@dataclass
class Tolerances:
    """Everything the classifier needs, kept separate so --self-test can drive it."""

    min_sim_dt: float = 1e-4
    latch_eps: float = 1e-9
    contact_fresh_s: float = 1.0
    free_fall_frac: float = 0.45
    free_fall_min_drop: float = 0.01
    settle_dz: float = 0.05
    settle_speed: float = 0.30
    settle_window: float = 1.5


def classify_step(prev: Sample, cur: Sample, gravity: float,
                  tol: Tolerances) -> Tuple[str, float, float, float]:
    """Classify one physics window.

    Returns (class, dt, dz, predicted_free_fall_drop).

    dz > 0 means the vehicle moved DOWN (NED).  `gravity` is the magnitude of
    the sim's own reported downward gravity, so nothing here assumes 9.81.
    """
    dt = cur.sim_t - prev.sim_t
    if dt <= tol.min_sim_dt:
        return STALLED, dt, 0.0, 0.0

    dz = cur.z - prev.z
    predicted = prev.vz * dt + 0.5 * gravity * dt * dt

    # Ground-lock: the FastPhysicsEngine latches a body so that velocity is
    # reported as *exactly* zero and nothing moves, while sim time keeps
    # advancing and no contact is being reported.  A genuinely resting vehicle
    # jitters and/or has a recent collision record, so the conjunction of
    # "bit-exact zero", "did not move at all" and "no fresh contact" is a
    # signature the healthy case does not produce.
    if (cur.vz == 0.0 and cur.speed == 0.0 and abs(dz) <= tol.latch_eps
            and cur.contact_age() > tol.contact_fresh_s):
        return LATCHED, dt, dz, predicted

    if predicted > tol.free_fall_min_drop and dz >= tol.free_fall_frac * predicted:
        return FREE_FALL, dt, dz, predicted

    return SUPPORTED, dt, dz, predicted


class SettleTracker:
    """Accumulates consecutive quiet SIM time; resets on any disturbance."""

    def __init__(self, tol: Tolerances):
        self.tol = tol
        self.reset()

    def reset(self) -> None:
        self.quiet_sim_s = 0.0
        self.z_samples: List[float] = []

    def update(self, prev: Sample, cur: Sample, klass: str, dt: float) -> bool:
        quiet = (abs(cur.z - prev.z) <= self.tol.settle_dz
                 and cur.speed <= self.tol.settle_speed
                 and klass == SUPPORTED)
        if not quiet:
            self.reset()
            return False
        self.quiet_sim_s += dt
        self.z_samples.append(cur.z)
        return self.quiet_sim_s >= self.tol.settle_window

    @property
    def z(self) -> float:
        if not self.z_samples:
            return float("nan")
        s = sorted(self.z_samples)
        return s[len(s) // 2]


def quat_to_rpy(qw: float, qx: float, qy: float, qz: float) -> Tuple[float, float, float]:
    """Quaternion -> (roll, pitch, yaw) in degrees."""
    sinr_cosp = 2.0 * (qw * qx + qy * qz)
    cosr_cosp = 1.0 - 2.0 * (qx * qx + qy * qy)
    roll = math.degrees(math.atan2(sinr_cosp, cosr_cosp))
    sinp = max(-1.0, min(1.0, 2.0 * (qw * qy - qz * qx)))
    pitch = math.degrees(math.asin(sinp))
    siny_cosp = 2.0 * (qw * qz + qx * qy)
    cosy_cosp = 1.0 - 2.0 * (qy * qy + qz * qz)
    yaw = math.degrees(math.atan2(siny_cosp, cosy_cosp))
    return roll, pitch, yaw


def rotate_by_quat(v: Tuple[float, float, float],
                   q: Tuple[float, float, float, float]) -> Tuple[float, float, float]:
    """Rotate vector v by quaternion q=(w,x,y,z).  v' = q * v * q^-1."""
    w, x, y, z = q
    vx, vy, vz = v
    # t = 2 * (q_vec x v)
    tx = 2.0 * (y * vz - z * vy)
    ty = 2.0 * (z * vx - x * vz)
    tz = 2.0 * (x * vy - y * vx)
    return (vx + w * tx + (y * tz - z * ty),
            vy + w * ty + (z * tx - x * tz),
            vz + w * tz + (x * ty - y * tx))


def geometric_steps(first: float, factor: float, cap: float, n: int) -> List[float]:
    """first, first*factor, ... clipped to cap.  Used for the ascent search."""
    out, s = [], first
    for _ in range(n):
        out.append(s)
        s = min(s * factor, cap)
    return out


# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #


@dataclass
class Config:
    vehicles: List[str] = field(default_factory=lambda: ["Husky1", "Drone1"])
    drone_name: str = "Drone1"
    car_name: str = "Husky1"
    host: str = "127.0.0.1"
    drone_port: int = 41451
    car_port: int = 41452
    rpc_timeout: float = 120.0

    stepping: str = "auto"          # auto | on | off
    probe_dt: float = 0.20          # sim seconds per physics window

    timeout: float = 240.0          # wall-clock budget for the whole run
    max_attempts: int = 10
    tile_wait: float = 4.0          # wall seconds of held waiting between attempts
    hold_hz: float = 10.0           # re-teleport rate while holding

    max_fall_speed: float = 8.0     # clamp on descent speed (anti-tunnelling)
    fall_budget: float = 400.0      # give up a drop after this many metres
    ascend_first: float = 2.0       # release-altitude search, first step (m)
    ascend_factor: float = 2.0
    ascend_cap: float = 64.0
    ascend_tries: int = 8

    nudge: float = 0.75             # confirmation lift (m)
    nudge_tol: float = 0.35         # confirmation agreement (m)

    settle_dz: float = 0.05
    settle_speed: float = 0.30
    settle_window: float = 1.5      # SIM seconds of quiet required

    max_tilt: float = 30.0          # degrees; beyond this the vehicle is levelled
    clearance: float = 1.0          # release height above measured ground (m)

    hover_agl: float = 10.0
    no_takeoff: bool = False
    escape_tries: int = 4
    escape_agl: float = 6.0         # how far above ground to teleport for the escape
    escape_lateral: float = 3.0     # lateral offset per escape try (m)
    hover_tol: float = 2.0          # |z - target| accepted as "hovering"
    hover_confirm: float = 2.0      # sim seconds of stable hover required

    lidar_name: str = "lidar"
    lidar_min_range: float = 0.6    # Husky1's LiDAR hits its own body at 0.425 m
    lidar_radius: float = 12.0      # horizontal radius for the ground cross-check

    json_out: Optional[str] = None
    verbose: bool = False

    def tolerances(self) -> Tolerances:
        return Tolerances(settle_dz=self.settle_dz, settle_speed=self.settle_speed,
                          settle_window=self.settle_window)


# --------------------------------------------------------------------------- #
# Live-sim side.  Nothing above this line imports or touches AirSim.
# --------------------------------------------------------------------------- #


class Aborted(Exception):
    pass


class EnvError(Exception):
    pass


_ABORT = {"flag": False}


def _install_signal_handlers() -> None:
    def handler(signum, _frame):
        _ABORT["flag"] = True
        print(f"\n[spawn_guard] signal {signum} -- finishing current step and unpausing...",
              file=sys.stderr)

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, handler)
        except (ValueError, OSError):
            pass


def _check_abort() -> None:
    if _ABORT["flag"]:
        raise Aborted()


class Stepper:
    """Advances sim time.

    `simContinueForTime` un-pauses, advances exactly `dt`, guarantees a rendered
    frame and re-pauses (SimModeWorldBase.cpp:101-118).  Cesium ticks inside the
    step, so tiles keep streaming, and the known dt makes the free-fall
    predicate exact.  Bound to ONE client because both RPC servers drive the
    same shared SimMode -- two steppers would fight.
    """

    def __init__(self, client, mode: str, steppable_clock: bool, verbose: bool):
        self.client = client
        self.verbose = verbose
        if mode == "on":
            self.stepping = True
        elif mode == "off":
            self.stepping = False
        else:
            self.stepping = steppable_clock
        self.left_paused = False

    def advance(self, dt: float) -> None:
        _check_abort()
        if self.stepping:
            self.client.simContinueForTime(dt)
            self.left_paused = True
        else:
            time.sleep(dt)

    def release(self) -> None:
        """Always safe to call, including from a failure path."""
        try:
            self.client.simPause(False)
            self.left_paused = False
        except Exception as exc:  # pragma: no cover - best effort teardown
            print(f"[spawn_guard] WARNING could not un-pause: {exc}", file=sys.stderr)


class Vehicle:
    """One guarded vehicle.  `kind` is 'multirotor' or 'car'."""

    def __init__(self, name: str, kind: str, client, airsim, cfg: Config):
        self.name = name
        self.kind = kind
        self.c = client
        self.airsim = airsim
        self.cfg = cfg
        self.gravity = 9.80665  # replaced from the sim in prepare()
        self.log: List[str] = []

    # -- reads ------------------------------------------------------------- #

    def sim_time(self) -> float:
        if self.kind == "multirotor":
            return float(self.c.getMultirotorState(vehicle_name=self.name).timestamp) / 1e9
        return float(self.c.getCarState(vehicle_name=self.name).timestamp) / 1e9

    def sample(self) -> Sample:
        t = self.sim_time()
        k = self.c.simGetGroundTruthKinematics(vehicle_name=self.name)
        p = self.c.simGetVehiclePose(vehicle_name=self.name)
        col = self.c.simGetCollisionInfo(vehicle_name=self.name)
        lv = k.linear_velocity
        speed = math.sqrt(lv.x_val ** 2 + lv.y_val ** 2 + lv.z_val ** 2)
        q = p.orientation
        roll, pitch, _ = quat_to_rpy(q.w_val, q.x_val, q.y_val, q.z_val)
        return Sample(
            sim_t=t,
            x=p.position.x_val, y=p.position.y_val, z=p.position.z_val,
            vz=lv.z_val, speed=speed, roll=roll, pitch=pitch,
            collided=bool(col.has_collided),
            collision_t=float(col.time_stamp) / 1e9 if col.time_stamp else 0.0,
            collision_obj=str(col.object_name or ""),
            penetration=float(col.penetration_depth or 0.0),
        )

    # -- writes ------------------------------------------------------------ #

    def _quat_yaw_only(self, yaw_deg: float):
        h = math.radians(yaw_deg) * 0.5
        return self.airsim.Quaternionr(x_val=0.0, y_val=0.0,
                                       z_val=math.sin(h), w_val=math.cos(h))

    def place(self, x: float, y: float, z: float,
              level: Optional[bool] = None, zero_velocity: bool = True) -> None:
        """Teleport, optionally levelling, and zero the reported velocity.

        `ignore_collision=True` teleports with ETeleportType::TeleportPhysics
        (PawnSimApi.cpp:503), which moves the body without deriving a velocity
        from the jump -- but it does NOT clear an existing velocity, which is
        why simSetKinematics follows.  For the CPHusky (a Chaos wheeled pawn)
        simSetKinematics only rewrites AirSim's reported kinematics, not the
        Chaos body; the descent speed clamp is what really bounds the car, and
        the brake/handbrake set in make_passive() holds it once it lands.
        """
        p = self.c.simGetVehiclePose(vehicle_name=self.name)
        q = p.orientation
        roll, pitch, yaw = quat_to_rpy(q.w_val, q.x_val, q.y_val, q.z_val)
        if level is None:
            level = abs(roll) > self.cfg.max_tilt or abs(pitch) > self.cfg.max_tilt
        orient = self._quat_yaw_only(yaw) if level else q
        if level:
            self.log.append(f"levelled from roll={roll:.1f} pitch={pitch:.1f}")

        pose = self.airsim.Pose(self.airsim.Vector3r(x, y, z), orient)
        self.c.simSetVehiclePose(pose, True, vehicle_name=self.name)

        if zero_velocity:
            self.zero_velocity(pose)

    def zero_velocity(self, pose=None) -> None:
        """Rewrite the kinematics state with zero velocity/acceleration.

        The KinematicsState is fetched first, never constructed fresh:
        MsgpackMixin.to_msgpack returns self.__dict__ (types.py:10-11) and
        KinematicsState has no __init__, so a fresh one would serialise as {}.
        """
        try:
            k = self.c.simGetGroundTruthKinematics(vehicle_name=self.name)
        except Exception as exc:
            self.log.append(f"zero_velocity: kinematics read failed: {exc}")
            return
        if pose is not None:
            k.position = self.airsim.Vector3r(pose.position.x_val,
                                              pose.position.y_val,
                                              pose.position.z_val)
            k.orientation = pose.orientation
        zero = lambda: self.airsim.Vector3r(0.0, 0.0, 0.0)  # noqa: E731
        k.linear_velocity = zero()
        k.angular_velocity = zero()
        k.linear_acceleration = zero()
        k.angular_acceleration = zero()
        try:
            self.c.simSetKinematics(k, True, vehicle_name=self.name)
        except Exception as exc:
            self.log.append(f"zero_velocity: simSetKinematics failed: {exc}")

    def clamp_descent(self, s: Sample, max_speed: float) -> bool:
        """If falling faster than max_speed, rewrite the velocity down to it.

        This is the anti-tunnelling measure: at ~60 m/s a body crosses more than
        a tile triangle per physics substep and passes straight through the
        Cesium surface -- which is exactly how the vehicles ended up ~194 m
        down.  Clamped, the per-substep travel is small enough to register.
        """
        if s.vz <= max_speed:
            return False
        try:
            k = self.c.simGetGroundTruthKinematics(vehicle_name=self.name)
            k.linear_velocity = self.airsim.Vector3r(0.0, 0.0, max_speed)
            self.c.simSetKinematics(k, True, vehicle_name=self.name)
        except Exception as exc:
            self.log.append(f"clamp_descent failed: {exc}")
            return False
        return True

    def make_passive(self) -> None:
        """No controller may fight gravity while we are probing."""
        if self.kind == "multirotor":
            self.c.enableApiControl(True, self.name)
            self.c.armDisarm(False, self.name)
        else:
            self.c.enableApiControl(True, self.name)
            ctrl = self.airsim.CarControls()
            ctrl.throttle = 0.0
            ctrl.steering = 0.0
            ctrl.brake = 1.0
            ctrl.handbrake = True
            self.c.setCarControls(ctrl, vehicle_name=self.name)

    def release_controls(self) -> None:
        if self.kind == "car":
            try:
                ctrl = self.airsim.CarControls()
                ctrl.brake = 1.0
                ctrl.handbrake = True
                self.c.setCarControls(ctrl, vehicle_name=self.name)
            except Exception:
                pass

    # -- LiDAR cross-check -------------------------------------------------- #

    def lidar_ground_estimate(self) -> Optional[Dict[str, Any]]:
        """Informational only.  See the module docstring for the frame chain."""
        try:
            d = self.c.getLidarData(lidar_name=self.cfg.lidar_name,
                                    vehicle_name=self.name)
        except Exception as exc:
            return {"available": False, "reason": str(exc)}
        pc = list(d.point_cloud or [])
        if len(pc) < 3:
            return {"available": False, "reason": "no returns"}

        p = self.c.simGetVehiclePose(vehicle_name=self.name)
        vq = (p.orientation.w_val, p.orientation.x_val,
              p.orientation.y_val, p.orientation.z_val)
        # LidarData.pose is the sensor pose RELATIVE TO THE VEHICLE for a
        # non-external sensor (LidarSimple.hpp:105-111).
        sq = (d.pose.orientation.w_val, d.pose.orientation.x_val,
              d.pose.orientation.y_val, d.pose.orientation.z_val)
        so = (d.pose.position.x_val, d.pose.position.y_val, d.pose.position.z_val)

        zs: List[float] = []
        for i in range(0, len(pc) - 2, 3):
            px, py, pz = pc[i], pc[i + 1], pc[i + 2]
            if math.sqrt(px * px + py * py + pz * pz) < self.cfg.lidar_min_range:
                continue  # self-hit on the vehicle body
            bx, by, bz = rotate_by_quat((px, py, pz), sq)
            bx, by, bz = bx + so[0], by + so[1], bz + so[2]
            wx, wy, wz = rotate_by_quat((bx, by, bz), vq)
            wx, wy, wz = wx + p.position.x_val, wy + p.position.y_val, wz + p.position.z_val
            if math.hypot(wx - p.position.x_val, wy - p.position.y_val) > self.cfg.lidar_radius:
                continue
            zs.append(wz)
        if not zs:
            return {"available": False, "reason": "no returns in radius"}
        zs.sort()
        # Deepest decile: in NED the ground is the LARGEST z.
        lo = zs[int(0.90 * (len(zs) - 1))]
        return {"available": True, "n_points": len(zs), "ground_z_estimate": lo,
                "z_min": zs[0], "z_max": zs[-1]}


# --------------------------------------------------------------------------- #
# The guard itself
# --------------------------------------------------------------------------- #


class SpawnGuard:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.tol = cfg.tolerances()
        self.deadline = time.time() + cfg.timeout
        self.airsim = None
        self.drone_client = None
        self.car_client = None
        self.stepper: Optional[Stepper] = None
        self.vehicles: Dict[str, "Vehicle"] = {}
        self.report: Dict[str, Any] = {"vehicles": {}, "notes": []}

    # -- plumbing ----------------------------------------------------------- #

    def note(self, msg: str) -> None:
        self.report["notes"].append(msg)
        print(f"[spawn_guard] {msg}")

    def vnote(self, msg: str) -> None:
        if self.cfg.verbose:
            print(f"[spawn_guard]   {msg}")

    def budget_left(self) -> float:
        return self.deadline - time.time()

    def check_budget(self) -> None:
        _check_abort()
        if self.budget_left() <= 0:
            raise TimeoutError("wall-clock budget exhausted")

    def connect(self) -> None:
        if AIRSIM_PYTHON_CLIENT not in sys.path:
            sys.path.append(AIRSIM_PYTHON_CLIENT)
        try:
            import hercules_cosysairsim as airsim  # noqa: WPS433 (lazy on purpose)
        except Exception as exc:
            raise EnvError(f"cannot import hercules_cosysairsim from "
                           f"{AIRSIM_PYTHON_CLIENT}: {exc}")
        self.airsim = airsim

        cfg = self.cfg
        try:
            self.drone_client = airsim.MultirotorClient(
                ip=cfg.host, port=cfg.drone_port, timeout_value=cfg.rpc_timeout)
            self.drone_client.confirmConnection()
        except Exception as exc:
            raise EnvError(f"cannot reach MultirotorRpcLibServer on "
                           f"{cfg.host}:{cfg.drone_port}: {exc}")
        try:
            self.car_client = airsim.CarClient(
                ip=cfg.host, port=cfg.car_port, timeout_value=cfg.rpc_timeout)
            self.car_client.confirmConnection()
        except Exception as exc:
            raise EnvError(f"cannot reach CarRpcLibServer on "
                           f"{cfg.host}:{cfg.car_port}: {exc}")

        steppable = True
        settings_text = ""
        try:
            settings_text = self.drone_client.getSettingsString()
            live = json.loads(settings_text)
            clock = str(live.get("ClockType", ""))
            simmode = str(live.get("SimMode", ""))
            steppable = clock == "SteppableClock"
            self.report["clock_type"] = clock
            self.report["sim_mode"] = simmode
            self.report["settings_spawn_z"] = {
                name: v.get("Z", 0.0)
                for name, v in (live.get("Vehicles") or {}).items()
            }
            if simmode and simmode != "Hero":
                self.note(f"WARNING live SimMode is {simmode!r}, expected 'Hero'")
            if not steppable:
                self.note(f"ClockType is {clock!r}, not 'SteppableClock' -- "
                          f"falling back to wall-clock windows")
        except Exception as exc:
            self.note(f"could not read live settings ({exc}); assuming "
                      f"SteppableClock={steppable}")

        self.stepper = Stepper(self.drone_client, self.cfg.stepping, steppable,
                               self.cfg.verbose)
        self.report["stepping"] = self.stepper.stepping
        self.note(f"connected; stepping={'simContinueForTime' if self.stepper.stepping else 'wall-clock'}")

    def make_vehicle(self, name: str) -> Vehicle:
        if name in self.vehicles:
            return self.vehicles[name]
        if name == self.cfg.drone_name:
            v = Vehicle(name, "multirotor", self.drone_client, self.airsim, self.cfg)
        elif name == self.cfg.car_name:
            v = Vehicle(name, "car", self.car_client, self.airsim, self.cfg)
        else:
            raise EnvError(f"unknown vehicle {name!r}; expected one of "
                           f"{self.cfg.drone_name!r} (multirotor) / "
                           f"{self.cfg.car_name!r} (car)")
        self.vehicles[name] = v
        return v

    def arrest_all(self) -> None:
        """First thing after connecting: stop every requested vehicle falling.

        Guarding vehicle B takes time, during which vehicle A is unattended --
        and if the tiles are not there yet, A just keeps accelerating downward.
        So every vehicle is made passive and pinned before any measurement
        starts.

        A vehicle that is FALLING or LATCHED goes back to its own NED origin
        (its spawn point, which is known clear air).  One that is already at
        rest is pinned WHERE IT IS: hoisting a correctly-placed vehicle ~193 m
        into the air just to drop it again would be slow and pointless, and
        re-running this tool on an already-good sim should be cheap.
        """
        for name in self.cfg.vehicles:
            v = self.make_vehicle(name)
            self.prepare(v)
            before = v.sample()
            self.stepper.advance(self.cfg.probe_dt)
            after = v.sample()
            klass, _, _, _ = classify_step(before, after, v.gravity, self.tol)
            if klass in (FREE_FALL, LATCHED):
                v.place(after.x, after.y, 0.0)
                self.note(f"{name}: {klass} at start (z={after.z:.3f}) -- "
                          f"arrested at its spawn datum")
            else:
                v.place(after.x, after.y, after.z)
                self.vnote(f"{name}: already at rest (z={after.z:.3f}, {klass}) "
                           f"-- pinned in place")

    def prepare(self, v: Vehicle) -> None:
        try:
            env = v.c.simGetGroundTruthEnvironment(vehicle_name=v.name)
            g = abs(env.gravity.z_val)
            if g > 0.1:
                v.gravity = g
        except Exception as exc:
            self.note(f"{v.name}: could not read sim gravity ({exc}); using "
                      f"{v.gravity:.4f} m/s^2")
        v.make_passive()

    # -- the drop probe ----------------------------------------------------- #

    def drop_probe(self, v: Vehicle, release_z: float) -> Dict[str, Any]:
        """Release at `release_z` and watch until it settles, falls through,
        latches, or we run out of budget."""
        cfg = self.cfg
        start = v.sample()
        v.place(start.x, start.y, release_z)
        prev = v.sample()
        tracker = SettleTracker(self.tol)
        saw_free_fall = False
        clamps = 0
        windows = 0
        sim_elapsed = 0.0

        while True:
            self.check_budget()
            self.stepper.advance(cfg.probe_dt)
            cur = v.sample()
            klass, dt, dz, predicted = classify_step(prev, cur, v.gravity, self.tol)
            windows += 1
            sim_elapsed += max(dt, 0.0)
            self.vnote(f"{v.name} {klass:9s} dt={dt:.3f} z={cur.z:9.3f} "
                       f"dz={dz:+.4f} pred={predicted:+.4f} v={cur.speed:6.2f} "
                       f"col={cur.collided}/{cur.collision_obj}")

            if klass == STALLED:
                # Sim clock is not advancing.  Most likely someone else has the
                # sim paused (the synced ROS node?), or a step call silently
                # failed.  Try once to release it, then give up loudly -- this
                # is an environment problem, not a tile problem.
                self.note(f"{v.name}: sim clock is not advancing; attempting "
                          f"simPause(False) once")
                try:
                    v.c.simPause(False)
                except Exception:
                    pass
                cur2 = v.sample()
                if cur2.sim_t - prev.sim_t <= self.tol.min_sim_dt:
                    return {"status": CLOCK_STALL, "z": cur.z, "windows": windows}
                prev = cur2
                continue

            if klass == LATCHED:
                return {"status": GROUND_LOCK, "z": cur.z, "windows": windows,
                        "sim_elapsed": sim_elapsed}

            if klass == FREE_FALL:
                saw_free_fall = True
                tracker.reset()
                if v.clamp_descent(cur, cfg.max_fall_speed):
                    clamps += 1
                # Position governor.  simSetKinematics genuinely bounds a
                # FastPhysicsEngine body (Drone1), but for the CPHusky it only
                # rewrites AirSim's reported kinematics and does not command the
                # Chaos body -- so the measured travel is clamped directly by
                # teleporting the vehicle back to where it should have reached.
                # This is what bounds per-window descent for Husky1 and gives
                # its suspension traces a chance to find the surface.
                max_dz = cfg.max_fall_speed * max(dt, 1e-3)
                if dz > max_dz * 1.5:
                    v.place(cur.x, cur.y, prev.z + max_dz)
                    cur = v.sample()
                    clamps += 1
                if (cur.z - release_z) > cfg.fall_budget:
                    return {"status": FELL_THROUGH, "z": cur.z, "windows": windows,
                            "fell": cur.z - release_z, "clamps": clamps,
                            "sim_elapsed": sim_elapsed}
                prev = cur
                continue

            # SUPPORTED
            if tracker.update(prev, cur, klass, dt):
                return {"status": SETTLED, "z": tracker.z, "windows": windows,
                        "saw_free_fall": saw_free_fall, "clamps": clamps,
                        "roll": cur.roll, "pitch": cur.pitch,
                        "collision_obj": cur.collision_obj,
                        "penetration": cur.penetration,
                        "sim_elapsed": sim_elapsed}
            prev = cur

            # Supported but never quiet: embedded, bouncing or being ejected.
            if sim_elapsed > (cfg.fall_budget / max(cfg.max_fall_speed, 0.1)
                              + 4.0 * self.tol.settle_window):
                return {"status": NO_SETTLE, "z": cur.z, "windows": windows,
                        "roll": cur.roll, "pitch": cur.pitch,
                        "penetration": cur.penetration,
                        "sim_elapsed": sim_elapsed}

    def hold(self, v: Vehicle, x: float, y: float, z: float, seconds: float) -> None:
        """Keep a vehicle pinned at (x,y,z) in WALL time while tiles stream.

        Deliberately NOT simPause: pausing stops ACesium3DTileset ticking
        (Cesium3DTileset.cpp:97-98 -- no bTickEvenWhenPaused), so the tiles we
        are waiting for would never arrive.  Here the sim runs normally and the
        vehicle is simply re-asserted faster than it can fall.
        """
        if self.stepper.stepping:
            self.stepper.release()  # let the world run freely while we wait
        end = time.time() + seconds
        period = 1.0 / max(self.cfg.hold_hz, 1.0)
        while time.time() < end:
            self.check_budget()
            v.place(x, y, z)
            time.sleep(period)

    # -- ground measurement ------------------------------------------------- #

    def measure_ground(self, v: Vehicle) -> Dict[str, Any]:
        """Find and CONFIRM the ground height in this vehicle's own NED frame."""
        cfg = self.cfg
        anchor = 0.0  # the vehicle's own NED origin == its spawn point
        ascent = geometric_steps(cfg.ascend_first, cfg.ascend_factor,
                                 cfg.ascend_cap, cfg.ascend_tries)
        ascent_i = 0
        attempts: List[Dict[str, Any]] = []

        # Where to release from.  If the vehicle is already sitting on
        # something, start just above that -- a full descent from the spawn
        # datum is ~193 m of clamped falling and there is no reason to pay for
        # it when the answer is probably right here.  Otherwise use the datum,
        # which is known clear air because the vehicle fell out of it.
        first = v.sample()
        self.stepper.advance(cfg.probe_dt)
        second = v.sample()
        klass0, _, _, _ = classify_step(first, second, v.gravity, self.tol)
        if klass0 == SUPPORTED and second.speed <= self.tol.settle_speed:
            release_z = second.z - cfg.clearance
            self.vnote(f"{v.name}: already supported at z={second.z:.3f}; "
                       f"releasing from {release_z:.3f} instead of the datum")
        else:
            release_z = anchor

        for attempt in range(1, cfg.max_attempts + 1):
            self.check_budget()
            self.note(f"{v.name}: drop probe {attempt}/{cfg.max_attempts} "
                      f"from z={release_z:.3f}")
            res = self.drop_probe(v, release_z)
            res["attempt"] = attempt
            res["release_z"] = release_z
            attempts.append(res)
            status = res["status"]

            if status == SETTLED:
                z0 = res["z"]
                self.note(f"{v.name}: settled at z={z0:.3f} "
                          f"(contact={res.get('collision_obj') or 'n/a'}) -- confirming")
                conf = self.confirm(v, z0)
                res["confirm"] = conf
                if conf["ok"]:
                    return {"ok": True, "ground_z": conf["ground_z"],
                            "attempts": attempts,
                            "roll": res.get("roll"), "pitch": res.get("pitch")}
                self.note(f"{v.name}: confirmation FAILED ({conf['reason']}) -- retrying")
                release_z = min(release_z, z0 - cfg.clearance) - cfg.ascend_first
                continue

            if status == FELL_THROUGH:
                # It was not resting on anything after all, so go back to the
                # datum -- holding low would just be holding inside the void.
                release_z = anchor
                self.note(f"{v.name}: fell {res['fell']:.1f} m with no contact -- "
                          f"tiles not streamed; holding at the spawn datum for "
                          f"{cfg.tile_wait:.1f}s")
                s = v.sample()
                self.hold(v, s.x, s.y, release_z, cfg.tile_wait)
                continue

            if status == GROUND_LOCK:
                self.note(f"{v.name}: physics latched (ground-lock) at z={res['z']:.3f} "
                          f"-- escaping")
                if not self.escape_latch(v, res["z"]):
                    return {"ok": False, "reason": GROUND_LOCK, "attempts": attempts}
                continue

            if status == NO_SETTLE:
                if ascent_i < len(ascent):
                    step = ascent[ascent_i]
                    ascent_i += 1
                    release_z -= step  # NED: subtracting z goes UP
                    self.note(f"{v.name}: never settled (embedded/bouncing, "
                              f"pen={res.get('penetration', 0.0):.3f}) -- raising "
                              f"release by {step:.1f} m to z={release_z:.3f}")
                    continue
                return {"ok": False, "reason": NO_SETTLE, "attempts": attempts}

            if status == CLOCK_STALL:
                return {"ok": False, "reason": CLOCK_STALL, "attempts": attempts}

        # Attempts exhausted.  Attribute the failure to whatever kept happening
        # so the exit code tells the operator what to actually fix.
        seen = [a["status"] for a in attempts]
        if seen.count(GROUND_LOCK) >= max(2, len(seen) // 2):
            reason = GROUND_LOCK
        elif FELL_THROUGH in seen:
            reason = FELL_THROUGH
        else:
            reason = TIMEOUT
        return {"ok": False, "reason": reason, "attempts": attempts,
                "statuses": seen}

    def confirm(self, v: Vehicle, z0: float) -> Dict[str, Any]:
        """Nudge-and-return: lift `--nudge` and drop again.

        A real supporting surface reproduces the same resting altitude.  A
        ground-lock latch does not -- which is the one thing a single settle
        cannot rule out.
        """
        cfg = self.cfg
        res = self.drop_probe(v, z0 - cfg.nudge)
        if res["status"] != SETTLED:
            return {"ok": False, "reason": f"re-drop returned {res['status']}",
                    "second": res}
        z1 = res["z"]
        delta = abs(z1 - z0)
        if delta > cfg.nudge_tol:
            return {"ok": False, "reason": f"re-drop disagreed by {delta:.3f} m",
                    "z_first": z0, "z_second": z1, "second": res}
        roll, pitch = res.get("roll", 0.0), res.get("pitch", 0.0)
        if abs(roll) > cfg.max_tilt or abs(pitch) > cfg.max_tilt:
            return {"ok": False,
                    "reason": f"settled tilted roll={roll:.1f} pitch={pitch:.1f}",
                    "second": res}
        return {"ok": True, "ground_z": 0.5 * (z0 + z1), "z_first": z0,
                "z_second": z1, "delta": delta, "second": res}

    # -- ground-lock escape -------------------------------------------------- #

    def escape_latch(self, v: Vehicle, latched_z: float,
                     ground_z: Optional[float] = None) -> bool:
        """Break AirSim's FastPhysicsEngine ground-lock.

        Symptom (measured live): landed_state == Flying, has_collided == False,
        velocity exactly 0.0, sim time advancing normally, never recovers.

        Escape, as verified by hand: simSetVehiclePose the vehicle clear of the
        latched contact with ignore_collision=True -- moving it LATERALLY as
        well as up, because the latch is tied to the contact it is stuck on --
        then zero the kinematics.  Each retry moves further.

        Release is PROVEN, not assumed: the vehicle is disarmed first so that
        gravity is the only thing acting on it, and the escape counts as
        successful only if the next metered window shows a real free fall (or a
        genuine fresh contact, i.e. it landed on something on the way).  An
        armed multirotor holding a hover would also report near-zero velocity,
        so arming before the check would make the test meaningless.
        """
        cfg = self.cfg
        base = ground_z if ground_z is not None else latched_z
        for attempt in range(1, cfg.escape_tries + 1):
            self.check_budget()
            s = v.sample()
            lateral = cfg.escape_lateral * attempt
            tz = base - (cfg.escape_agl * attempt)
            self.vnote(f"{v.name}: escape try {attempt} -> "
                       f"({s.x + lateral:.2f}, {s.y:.2f}, {tz:.2f})")
            if v.kind == "multirotor":
                try:
                    v.c.armDisarm(False, v.name)
                except Exception as exc:
                    self.vnote(f"{v.name}: disarm failed: {exc}")
            v.place(s.x + lateral, s.y, tz, level=True)

            before = v.sample()
            self.stepper.advance(cfg.probe_dt)
            after = v.sample()
            klass, _, _, _ = classify_step(before, after, v.gravity, self.tol)
            freed = (klass == FREE_FALL
                     or (klass == SUPPORTED
                         and after.contact_age() <= self.tol.contact_fresh_s))
            if freed:
                self.note(f"{v.name}: ground-lock released on try {attempt} "
                          f"(now {klass})")
                return True
            self.vnote(f"{v.name}: escape try {attempt} did not free it ({klass})")
        return False

    # -- final placement ----------------------------------------------------- #

    def park_car(self, v: Vehicle, ground_z: float) -> Dict[str, Any]:
        """Release just above the measured ground and confirm it rests there."""
        res = self.drop_probe(v, ground_z - self.cfg.clearance)
        ok = (res["status"] == SETTLED
              and abs(res["z"] - ground_z) <= max(self.cfg.nudge_tol, self.cfg.clearance)
              and abs(res.get("roll", 0.0)) <= self.cfg.max_tilt
              and abs(res.get("pitch", 0.0)) <= self.cfg.max_tilt)
        v.release_controls()
        return {"ok": ok, "final_z": res.get("z"), "status": res["status"],
                "roll": res.get("roll"), "pitch": res.get("pitch")}

    def takeoff_drone(self, v: Vehicle, ground_z: float) -> Dict[str, Any]:
        """Ground-lock-safe takeoff to `--hover-agl` ABOVE THE MEASURED GROUND.

        Target is ground_z - hover_agl in this drone's own NED frame.  Never
        -10.0, and never derived from another vehicle's z (different origins:
        NedTransform.cpp:15-19).
        """
        cfg = self.cfg
        target = ground_z - cfg.hover_agl
        self.note(f"{v.name}: taking off to z={target:.3f} "
                  f"({cfg.hover_agl:.1f} m above measured ground {ground_z:.3f})")

        # Pre-emptively break any latch by teleporting clear before arming --
        # this is the technique that was verified to work by hand.
        s = v.sample()
        v.place(s.x, s.y, ground_z - min(cfg.escape_agl, cfg.hover_agl), level=True)
        try:
            v.c.enableApiControl(True, v.name)
            v.c.armDisarm(True, v.name)
        except Exception as exc:
            return {"ok": False, "reason": f"arm failed: {exc}"}

        if self.stepper.stepping:
            # takeoffAsync/moveToZAsync need the world running to make progress.
            self.stepper.release()

        try:
            v.c.takeoffAsync(timeout_sec=20, vehicle_name=v.name).join()
        except Exception as exc:
            self.vnote(f"{v.name}: takeoffAsync: {exc}")
        try:
            v.c.moveToZAsync(target, 3.0, vehicle_name=v.name).join()
        except Exception as exc:
            self.vnote(f"{v.name}: moveToZAsync: {exc}")

        # Confirm a real hover, and re-escape if it latched on the way.
        for attempt in range(1, cfg.escape_tries + 1):
            self.check_budget()
            ok, info = self.confirm_hover(v, target)
            if ok:
                return {"ok": True, "target_z": target, **info}
            if info.get("latched"):
                self.note(f"{v.name}: latched during climb -- escaping "
                          f"({attempt}/{cfg.escape_tries})")
                if not self.escape_latch(v, info["z"], ground_z=ground_z):
                    return {"ok": False, "reason": GROUND_LOCK, **info}
                try:
                    v.c.armDisarm(True, v.name)
                    v.c.takeoffAsync(timeout_sec=20, vehicle_name=v.name).join()
                    v.c.moveToZAsync(target, 3.0, vehicle_name=v.name).join()
                except Exception as exc:
                    self.vnote(f"{v.name}: re-takeoff: {exc}")
                continue
            # Not latched, just not there yet -- push again.
            try:
                v.c.moveToZAsync(target, 3.0, vehicle_name=v.name).join()
            except Exception as exc:
                self.vnote(f"{v.name}: moveToZAsync retry: {exc}")
        ok, info = self.confirm_hover(v, target)
        return {"ok": ok, "target_z": target, "reason": None if ok else "hover not confirmed",
                **info}

    def confirm_hover(self, v: Vehicle, target: float) -> Tuple[bool, Dict[str, Any]]:
        """Is the drone actually holding `target`, or is it stuck?

        Order matters here.  A multirotor parked exactly on its commanded
        altitude legitimately reports (near-)zero velocity and no fresh
        contact, which is the same signature as a ground-lock latch -- so
        "am I at the target?" is asked FIRST, and a latch verdict is only
        allowed when the drone is more than `hover_tol` BELOW the target,
        which is the only place a ground contact could be holding it.
        """
        cfg = self.cfg
        prev = v.sample()
        quiet = 0.0
        latched_windows = 0
        deadline = time.time() + max(6.0, cfg.hover_confirm * 4.0)
        while time.time() < deadline:
            self.check_budget()
            self.stepper.advance(cfg.probe_dt)
            cur = v.sample()
            klass, dt, _, _ = classify_step(prev, cur, v.gravity, self.tol)

            if abs(cur.z - target) <= cfg.hover_tol and cur.speed <= 1.0:
                latched_windows = 0
                quiet += max(dt, 0.0)
                if quiet >= cfg.hover_confirm:
                    try:
                        st = v.c.getMultirotorState(vehicle_name=v.name)
                        landed = int(st.landed_state)
                    except Exception:
                        landed = -1
                    return True, {"latched": False, "z": cur.z,
                                  "err": cur.z - target, "landed_state": landed,
                                  "speed": cur.speed}
                prev = cur
                continue

            quiet = 0.0
            # NED: z greater than target means BELOW the commanded altitude.
            if klass == LATCHED and cur.z > target + cfg.hover_tol:
                latched_windows += 1
                if latched_windows >= 3:
                    return False, {"latched": True, "z": cur.z,
                                   "err": cur.z - target}
            else:
                latched_windows = 0
            prev = cur
        return False, {"latched": False, "z": prev.z, "err": prev.z - target}

    # -- orchestration -------------------------------------------------------- #

    def guard_vehicle(self, name: str) -> Dict[str, Any]:
        v = self.make_vehicle(name)
        entry: Dict[str, Any] = {"kind": v.kind}
        try:
            return self._guard_vehicle(v, entry)
        finally:
            entry["log"] = list(v.log)

    def _guard_vehicle(self, v: "Vehicle", entry: Dict[str, Any]) -> Dict[str, Any]:
        name = v.name
        self.prepare(v)
        entry["gravity"] = v.gravity

        before = v.sample()
        entry["initial"] = {"z": before.z, "speed": before.speed,
                            "collided": before.collided,
                            "collision_obj": before.collision_obj,
                            "roll": before.roll, "pitch": before.pitch}
        self.note(f"{name}: initial z={before.z:.3f} speed={before.speed:.3f} "
                  f"collided={before.collided} "
                  f"tilt=({before.roll:.1f},{before.pitch:.1f})")

        g = self.measure_ground(v)
        entry["ground"] = g
        if not g["ok"]:
            entry["ok"] = False
            entry["failure"] = g["reason"]
            # Do not abandon it at the bottom of a 400 m fall: put it back on
            # its spawn datum so the sim is left in a sane, re-runnable state.
            try:
                s = v.sample()
                v.place(s.x, s.y, 0.0)
                self.note(f"{name}: guard failed ({g['reason']}); returned to its "
                          f"spawn datum (z=0) rather than left underground")
            except Exception as exc:
                self.note(f"{name}: could not return to spawn datum: {exc}")
            return entry
        ground_z = g["ground_z"]
        entry["ground_z"] = ground_z
        self.note(f"{name}: GROUND CONFIRMED at NED z = {ground_z:.3f} "
                  f"(this vehicle's own frame)")

        entry["lidar_crosscheck"] = v.lidar_ground_estimate()
        lc = entry["lidar_crosscheck"]
        if lc and lc.get("available"):
            d = lc["ground_z_estimate"] - ground_z
            self.note(f"{name}: LiDAR cross-check ground_z ~= "
                      f"{lc['ground_z_estimate']:.3f} ({d:+.3f} m vs settle; "
                      f"informational only, {lc['n_points']} pts)")

        if v.kind == "car":
            fin = self.park_car(v, ground_z)
            entry["final"] = fin
            entry["ok"] = fin["ok"]
            if not fin["ok"]:
                entry["failure"] = NO_SETTLE
            else:
                self.note(f"{name}: parked on ground at z={fin['final_z']:.3f}")
            return entry

        if self.cfg.no_takeoff or self.cfg.hover_agl <= 0.0:
            fin = self.drop_probe(v, ground_z - self.cfg.clearance)
            entry["final"] = {"ok": fin["status"] == SETTLED, "final_z": fin.get("z"),
                              "status": fin["status"]}
            entry["ok"] = fin["status"] == SETTLED
            if not entry["ok"]:
                entry["failure"] = (GROUND_LOCK if fin["status"] == GROUND_LOCK
                                    else NO_SETTLE)
            else:
                self.note(f"{name}: left resting on ground at z={fin['z']:.3f} "
                          f"(takeoff suppressed)")
            return entry

        fin = self.takeoff_drone(v, ground_z)
        entry["final"] = fin
        entry["ok"] = fin["ok"]
        if not fin["ok"]:
            entry["failure"] = (GROUND_LOCK if fin.get("reason") == GROUND_LOCK
                                else NO_SETTLE)
        else:
            self.note(f"{name}: hovering at z={fin.get('z', float('nan')):.3f} "
                      f"(target {fin['target_z']:.3f}, err {fin.get('err', 0.0):+.3f} m)")
        return entry

    def final_verify(self) -> None:
        """Re-check every vehicle AFTER all of them have been guarded.

        Guarding the second vehicle takes time during which the first is on its
        own.  Without this, a PASS could be reported for a vehicle that has
        since fallen or re-latched.  Each vehicle must still be where we left
        it, and must not be showing the latch signature.
        """
        for name, entry in self.report["vehicles"].items():
            if not entry.get("ok"):
                continue
            v = self.vehicles.get(name)
            if v is None:
                continue
            fin = entry.get("final") or {}
            expected = fin.get("target_z", fin.get("final_z"))
            if expected is None:
                continue
            tol_m = (self.cfg.hover_tol if "target_z" in fin
                     else max(self.cfg.nudge_tol, self.cfg.clearance))
            before = v.sample()
            self.stepper.advance(self.cfg.probe_dt)
            after = v.sample()
            klass, _, _, _ = classify_step(before, after, v.gravity, self.tol)
            drift = after.z - expected
            latched = klass == LATCHED and "target_z" not in fin
            ok = abs(drift) <= tol_m and not latched
            entry["verify"] = {"ok": ok, "z": after.z, "expected": expected,
                               "drift": drift, "class": klass}
            if not ok:
                entry["ok"] = False
                entry["failure"] = GROUND_LOCK if latched else NO_SETTLE
                self.note(f"{name}: FINAL CHECK FAILED -- z={after.z:.3f} vs "
                          f"expected {expected:.3f} ({drift:+.3f} m, {klass})")
            else:
                self.vnote(f"{name}: final check ok (z={after.z:.3f}, "
                           f"drift {drift:+.3f} m)")

    def run(self) -> int:
        code = EXIT_OK
        try:
            self.connect()
            self.arrest_all()
            for name in self.cfg.vehicles:
                self.check_budget()
                entry = self.guard_vehicle(name)
                self.report["vehicles"][name] = entry
            self.final_verify()

            grounds = {n: e.get("ground_z") for n, e in self.report["vehicles"].items()
                       if e.get("ground_z") is not None}
            if len(grounds) == 2:
                (n1, z1), (n2, z2) = list(grounds.items())
                self.note(f"per-vehicle ground difference {n1}-{n2} = {z1 - z2:+.3f} m "
                          f"(expected: the difference of their settings.json Z "
                          f"offsets -- each vehicle's NED origin is its own spawn "
                          f"point, NedTransform.cpp:15-19)")
                self.report["ground_difference"] = z1 - z2

            failures = {n: e.get("failure") for n, e in self.report["vehicles"].items()
                        if not e.get("ok")}
            if failures:
                # A stalled sim clock is an environment problem (something else
                # is holding the sim paused), not a tile-streaming problem, so
                # it must not be reported as "tiles not streaming".
                for reason in failures.values():
                    if reason == CLOCK_STALL:
                        code = EXIT_ENV
                        break
                    if reason == GROUND_LOCK:
                        code = EXIT_GROUND_LOCK
                        break
                    if reason in (FELL_THROUGH, TIMEOUT):
                        code = EXIT_NO_GROUND
                        break
                else:
                    code = EXIT_NO_SETTLE
                if code == EXIT_OK:
                    code = EXIT_NO_SETTLE
        except Aborted:
            code = EXIT_ABORT
            self.report["aborted"] = True
        except TimeoutError as exc:
            self.note(f"TIMEOUT: {exc}")
            self.report["timeout"] = str(exc)
            code = EXIT_NO_GROUND
        except EnvError as exc:
            print(f"[spawn_guard] ENVIRONMENT ERROR: {exc}", file=sys.stderr)
            self.report["env_error"] = str(exc)
            code = EXIT_ENV
        except Exception as exc:  # unexpected -- still unpause below
            print(f"[spawn_guard] UNEXPECTED ERROR: {exc!r}", file=sys.stderr)
            self.report["error"] = repr(exc)
            code = EXIT_ENV
        finally:
            # Leave the sim in the least-bad state we can: any vehicle we could
            # not place goes back to its spawn datum rather than being abandoned
            # hundreds of metres underground.
            if code != EXIT_OK:
                for name, entry in self.report["vehicles"].items():
                    if entry.get("ok"):
                        continue
                    v = self.vehicles.get(name)
                    if v is None:
                        continue
                    try:
                        s = v.sample()
                        v.place(s.x, s.y, 0.0)
                    except Exception:
                        pass
            # Non-negotiable: never leave the sim paused.  A step leaves it
            # paused by design (SimModeWorldBase.cpp:117).
            if self.stepper is not None:
                self.stepper.release()

        self.report["exit_code"] = code
        self.report["result"] = EXIT_MEANING[code]
        if self.cfg.json_out:
            try:
                with open(self.cfg.json_out, "w") as fh:
                    json.dump(self.report, fh, indent=2, default=str)
                print(f"[spawn_guard] report -> {self.cfg.json_out}")
            except Exception as exc:
                print(f"[spawn_guard] could not write report: {exc}", file=sys.stderr)

        print(f"\n[spawn_guard] {EXIT_MEANING[code]} (exit {code})")
        return code


# --------------------------------------------------------------------------- #
# Offline modes
# --------------------------------------------------------------------------- #


def print_plan(cfg: Config) -> int:
    print("spawn_guard.py -- PLAN (dry run, nothing connected)\n")
    print(f"  vehicles          : {', '.join(cfg.vehicles)}")
    print(f"  drone RPC         : {cfg.host}:{cfg.drone_port}  (MultirotorRpcLibServer)")
    print(f"  car RPC           : {cfg.host}:{cfg.car_port}  (CarRpcLibServer)")
    print(f"  stepping          : {cfg.stepping}  "
          f"(auto -> simContinueForTime iff live ClockType == SteppableClock)")
    print(f"  physics window    : {cfg.probe_dt:.3f} s of SIM time")
    print(f"  descent clamp     : {cfg.max_fall_speed:.1f} m/s (anti-tunnelling)")
    print(f"  fall budget       : {cfg.fall_budget:.0f} m before declaring 'no tiles'")
    print(f"  settle criterion  : |dz| <= {cfg.settle_dz} m and speed <= "
          f"{cfg.settle_speed} m/s for {cfg.settle_window} s of SIM time")
    print(f"  confirmation      : lift {cfg.nudge} m, re-drop, require agreement "
          f"within {cfg.nudge_tol} m")
    print(f"  release clearance : {cfg.clearance} m above measured ground")
    print(f"  hover             : {'suppressed' if cfg.no_takeoff else f'{cfg.hover_agl} m AGL'}")
    print(f"  wall budget       : {cfg.timeout:.0f} s, up to {cfg.max_attempts} attempts, "
          f"{cfg.tile_wait:.1f} s held wait between them")
    print("\n  Sequence per vehicle:")
    print("    1  read sim gravity; make passive (drone disarmed / car braked)")
    print("    2  release at its own NED origin (z=0, i.e. its spawn point)")
    print("    3  metered physics windows -> FREE_FALL / SUPPORTED / LATCHED / STALLED")
    print("    4  FELL_THROUGH  -> hold by re-teleport (NOT simPause) and retry")
    print("       LATCHED       -> teleport clear laterally+up, re-arm, retry")
    print("       NO_SETTLE     -> raise release altitude geometrically, retry")
    print("    5  SETTLED       -> nudge-and-return confirmation")
    print("    6  car: park on ground.  drone: escape-safe takeoff to ground - AGL")
    print("\n  Exit codes:")
    for k in sorted(EXIT_MEANING):
        print(f"    {k}  {EXIT_MEANING[k]}")
    return EXIT_OK


def self_test() -> int:
    """Exercise the decision logic with fabricated samples.  No sim, no AirSim import."""
    tol = Tolerances()
    g = 9.80665
    fails: List[str] = []

    def mk(t, z, vz, speed=None, collided=False, col_t=0.0, pen=0.0):
        return Sample(sim_t=t, x=0.0, y=0.0, z=z, vz=vz,
                      speed=abs(vz) if speed is None else speed,
                      roll=0.0, pitch=0.0, collided=collided,
                      collision_t=col_t, collision_obj="Cesium3DTileset_0" if collided else "",
                      penetration=pen)

    def check(label, got, want):
        if got != want:
            fails.append(f"{label}: got {got}, want {want}")

    dt = 0.2
    # 1. free fall from rest
    a = mk(10.0, 100.0, 0.0)
    b = mk(10.0 + dt, 100.0 + 0.5 * g * dt * dt, g * dt)
    check("free fall from rest", classify_step(a, b, g, tol)[0], FREE_FALL)

    # 2. free fall with initial velocity
    a = mk(10.0, 100.0, 8.0)
    b = mk(10.0 + dt, 100.0 + 8.0 * dt + 0.5 * g * dt * dt, 8.0 + g * dt)
    check("free fall moving", classify_step(a, b, g, tol)[0], FREE_FALL)

    # 3. resting on ground: jitter, recent contact
    a = mk(10.0, 193.40, 0.001, speed=0.01, collided=True, col_t=9.8)
    b = mk(10.0 + dt, 193.401, 0.001, speed=0.01, collided=True, col_t=9.8)
    check("resting", classify_step(a, b, g, tol)[0], SUPPORTED)

    # 4. ground-lock: bit-exact zero, no contact, clock advancing
    a = mk(10.0, 194.0, 0.0, speed=0.0, collided=False)
    b = mk(10.0 + dt, 194.0, 0.0, speed=0.0, collided=False)
    check("ground lock", classify_step(a, b, g, tol)[0], LATCHED)

    # 4b. same numbers but WITH a fresh contact -> a genuine rest, not a latch
    a = mk(10.0, 193.4, 0.0, speed=0.0, collided=True, col_t=9.9)
    b = mk(10.0 + dt, 193.4, 0.0, speed=0.0, collided=True, col_t=9.9)
    check("zero-velocity but in contact", classify_step(a, b, g, tol)[0], SUPPORTED)

    # 4c. stale contact + bit-exact zero -> latch (the observed CityMap case)
    a = mk(10.0, 194.0, 0.0, speed=0.0, collided=True, col_t=1.0)
    b = mk(10.0 + dt, 194.0, 0.0, speed=0.0, collided=True, col_t=1.0)
    check("stale contact latch", classify_step(a, b, g, tol)[0], LATCHED)

    # 5. clock not advancing
    a = mk(10.0, 194.0, 3.0)
    b = mk(10.0, 194.0, 3.0)
    check("stalled clock", classify_step(a, b, g, tol)[0], STALLED)

    # 6. slow creep (embedded, being pushed out) -> SUPPORTED, not FREE_FALL
    a = mk(10.0, 193.9, 0.0)
    b = mk(10.0 + dt, 193.87, -0.15, speed=0.15)
    check("ejecting from mesh", classify_step(a, b, g, tol)[0], SUPPORTED)

    # 7. settle tracker: needs settle_window of quiet SIM time
    tr = SettleTracker(tol)
    t, z, done = 10.0, 193.40, False
    for _ in range(int(tol.settle_window / dt) + 2):
        p = mk(t, z, 0.002, speed=0.02, collided=True, col_t=t - 0.1)
        t += dt
        z += 0.001
        c = mk(t, z, 0.002, speed=0.02, collided=True, col_t=t - 0.3)
        done = tr.update(p, c, SUPPORTED, dt)
    if not done:
        fails.append("settle tracker never declared settled on a quiet series")
    if not (193.39 < tr.z < 193.42):
        fails.append(f"settle tracker median z off: {tr.z}")

    # 8. settle tracker resets on a disturbance
    tr2 = SettleTracker(tol)
    tr2.update(mk(10.0, 193.4, 0.0, speed=0.0, collided=True, col_t=9.9),
               mk(10.2, 193.4, 0.0, speed=0.0, collided=True, col_t=9.9),
               SUPPORTED, 0.2)
    before = tr2.quiet_sim_s
    tr2.update(mk(10.2, 193.4, 0.0), mk(10.4, 194.4, 5.0, speed=5.0), FREE_FALL, 0.2)
    if before <= 0 or tr2.quiet_sim_s != 0.0:
        fails.append("settle tracker failed to reset on disturbance")

    # 9. quaternion helpers
    r, p_, y = quat_to_rpy(1.0, 0.0, 0.0, 0.0)
    if max(abs(r), abs(p_), abs(y)) > 1e-9:
        fails.append(f"identity quaternion -> rpy {r},{p_},{y}")
    h = math.radians(90.0) / 2.0
    r, p_, y = quat_to_rpy(math.cos(h), 0.0, 0.0, math.sin(h))
    if abs(y - 90.0) > 1e-6:
        fails.append(f"90deg yaw quaternion -> yaw {y}")
    # rotating +x by 90deg yaw gives +y
    vx, vy, vz = rotate_by_quat((1.0, 0.0, 0.0), (math.cos(h), 0.0, 0.0, math.sin(h)))
    if abs(vx) > 1e-9 or abs(vy - 1.0) > 1e-9 or abs(vz) > 1e-9:
        fails.append(f"rotate_by_quat yaw90 on +x -> ({vx},{vy},{vz})")
    # rotation must preserve length
    v = rotate_by_quat((0.3, -1.2, 4.0), (0.5, 0.5, 0.5, 0.5))
    n0 = math.sqrt(0.3 ** 2 + 1.2 ** 2 + 4.0 ** 2)
    n1 = math.sqrt(sum(c * c for c in v))
    if abs(n0 - n1) > 1e-9:
        fails.append(f"rotate_by_quat changed length {n0} -> {n1}")

    # 10. geometric ascent is monotone and capped
    steps = geometric_steps(2.0, 2.0, 64.0, 8)
    if steps[:4] != [2.0, 4.0, 8.0, 16.0] or max(steps) > 64.0:
        fails.append(f"geometric_steps wrong: {steps}")

    # 11. Config tolerances round-trip
    cfg = Config(settle_window=3.0, settle_speed=0.1)
    if cfg.tolerances().settle_window != 3.0 or cfg.tolerances().settle_speed != 0.1:
        fails.append("Config.tolerances() did not carry CLI values")

    # 12. contact_age semantics
    if mk(10.0, 0.0, 0.0, collided=False).contact_age() != float("inf"):
        fails.append("contact_age should be inf when never collided")
    if abs(mk(10.0, 0.0, 0.0, collided=True, col_t=9.5).contact_age() - 0.5) > 1e-9:
        fails.append("contact_age arithmetic wrong")

    if fails:
        print("SELF-TEST FAILURES:")
        for f in fails:
            print(f"  - {f}")
        return 1
    print("self-test: 12 groups passed (classifier, settle tracker, quaternion "
          "helpers, ascent schedule, config plumbing).")
    print("NOTE: this validates the decision logic only.  Nothing here has "
          "touched the simulator.")
    return 0


# --------------------------------------------------------------------------- #


def build_config(args: argparse.Namespace) -> Config:
    vehicles = [v.strip() for v in args.vehicles.split(",") if v.strip()]
    return Config(
        vehicles=vehicles,
        drone_name=args.drone_name, car_name=args.car_name,
        host=args.host, drone_port=args.drone_port, car_port=args.car_port,
        rpc_timeout=args.rpc_timeout,
        stepping=args.stepping, probe_dt=args.probe_dt,
        timeout=args.timeout, max_attempts=args.max_attempts,
        tile_wait=args.tile_wait, hold_hz=args.hold_hz,
        max_fall_speed=args.max_fall_speed, fall_budget=args.fall_budget,
        nudge=args.nudge, nudge_tol=args.nudge_tol,
        max_tilt=args.max_tilt, clearance=args.clearance,
        hover_agl=args.hover_agl, no_takeoff=args.no_takeoff,
        escape_tries=args.escape_tries, escape_agl=args.escape_agl,
        escape_lateral=args.escape_lateral,
        settle_dz=args.settle_dz, settle_speed=args.settle_speed,
        settle_window=args.settle_window,
        lidar_name=args.lidar_name, lidar_min_range=args.lidar_min_range,
        json_out=args.json, verbose=args.verbose,
    )


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog="spawn_guard.py",
        description="Measure the ground empirically and guarantee no vehicle "
                    "starts underground on /Game/CityMap.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Exit codes: " + "; ".join(f"{k}={v}" for k, v in EXIT_MEANING.items()))
    ap.add_argument("--vehicles", default="Husky1,Drone1")
    ap.add_argument("--drone-name", default="Drone1")
    ap.add_argument("--car-name", default="Husky1")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--drone-port", type=int, default=41451)
    ap.add_argument("--car-port", type=int, default=41452)
    ap.add_argument("--rpc-timeout", type=float, default=120.0)

    ap.add_argument("--stepping", choices=("auto", "on", "off"), default="auto",
                    help="auto: use simContinueForTime iff the live ClockType is "
                         "SteppableClock. Use 'off' if the synced ROS node is "
                         "already stepping the sim.")
    ap.add_argument("--probe-dt", type=float, default=0.20,
                    help="sim seconds per physics window")

    ap.add_argument("--timeout", type=float, default=240.0,
                    help="total wall-clock budget")
    ap.add_argument("--max-attempts", type=int, default=10)
    ap.add_argument("--tile-wait", type=float, default=4.0,
                    help="wall seconds held at the release altitude between attempts")
    ap.add_argument("--hold-hz", type=float, default=10.0)

    ap.add_argument("--max-fall-speed", type=float, default=8.0,
                    help="descent speed clamp; prevents tunnelling through tiles")
    ap.add_argument("--fall-budget", type=float, default=400.0,
                    help="metres of contact-free fall before declaring 'no tiles'")

    ap.add_argument("--settle-dz", type=float, default=0.05)
    ap.add_argument("--settle-speed", type=float, default=0.30)
    ap.add_argument("--settle-window", type=float, default=1.5,
                    help="sim seconds of quiet required to call it settled")
    ap.add_argument("--nudge", type=float, default=0.75,
                    help="confirmation lift before the second drop")
    ap.add_argument("--nudge-tol", type=float, default=0.35,
                    help="how closely the two drops must agree")

    ap.add_argument("--clearance", type=float, default=1.0)
    ap.add_argument("--max-tilt", type=float, default=30.0)

    ap.add_argument("--hover-agl", type=float, default=10.0,
                    help="drone hover height ABOVE THE MEASURED GROUND")
    ap.add_argument("--no-takeoff", action="store_true",
                    help="leave the drone resting on the ground")
    ap.add_argument("--escape-tries", type=int, default=4)
    ap.add_argument("--escape-agl", type=float, default=6.0)
    ap.add_argument("--escape-lateral", type=float, default=3.0)

    ap.add_argument("--lidar-name", default="lidar")
    ap.add_argument("--lidar-min-range", type=float, default=0.6,
                    help="drop returns closer than this (Husky1 self-hits at 0.425 m)")

    ap.add_argument("--json", default=None, help="write a machine-readable report here")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the plan and exit; connects to nothing")
    ap.add_argument("--self-test", action="store_true",
                    help="run the offline logic checks and exit; connects to nothing")

    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    cfg = build_config(args)
    if args.dry_run:
        return print_plan(cfg)

    _install_signal_handlers()
    return SpawnGuard(cfg).run()


if __name__ == "__main__":
    sys.exit(main())
