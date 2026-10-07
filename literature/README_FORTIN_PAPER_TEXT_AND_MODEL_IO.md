# Fortin paper text and the professor's model input/output request

This file is for reading and discussing the research without repeatedly parsing a PDF. It covers **Fortin et al., “UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation”** (arXiv:2409.18253v2, seven pages), stored locally as [`UAV-assited-paper.pdf`](UAV-assited-paper.pdf). The final section contains all machine-extractable text from that local PDF, in page order. The PDF remains authoritative for figures, equations, typography, and two-column reading order.

**Source distinction:** The professor's original message is not present in this repository. The closest recorded statement is [decision D-016](../docs/status/DECISIONS.md) and the [trajectory-outcome plan](../docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md). I describe that recorded request below. The explanation of *why the professor asked for it* is my inference from the request, the paper, and the project's research goal; it is not a quotation from him.

## 1. What the paper itself asks a model to learn

The paper's central question is whether a **drone view of terrain ahead** lets a ground robot predict physical driving cost more accurately than its ground-level view. A ground camera can lose sight of a ditch behind vegetation and represents faraway ground with very few pixels. A top-down view gives a more consistent view of the ground before the robot reaches it. The paper reports an improvement of 21.37% across its dataset and 37.35% in high vegetation; these are **the authors' results**, not results from this project.

The paper collects approximately 2.8 km of real off-road driving, with 13,484 ground images and 12,935 aerial images. It aligns each aerial image patch with a patch of ground the robot later crossed. The **image patch is the model input**. Measurements from that crossing become self-supervised training labels:

| Paper label | What it means | How the paper obtains it |
|---|---|---|
| `Mz` | Vertical vibration associated with driving over the patch. | IMU vertical acceleration → Welch power spectrum → integrated 1–30 Hz bandpower → `ln(1 + bandpower)`. |
| `Mω` | Bumpiness expressed by roll and pitch angular motion. | IMU roll/pitch angular rates. |
| `Mp` | Electrical energy spent crossing a robot-length patch. | Battery current × voltage integrated over the traversal window. |

The authors extract roughly **1.5 m × 1.5 m** ground patches every **0.3 m** along the traveled path. RTK positioning, camera geometry, and an ArUco marker on the robot tie an image patch to the correct place and time. Those registration measurements are essential for constructing a valid training pair, even though RTK and the marker are not terrain appearance features supplied to the learned image regressor. The paper trains a **ResNet18 plus a three-layer head**, one scalar prediction per target, and applies it across aerial images to make terrain-cost maps. The paper does **not** directly train the full trajectory-outcome model described next.

## 2. What the professor's recorded request adds

The [recorded project decision](../docs/status/DECISIONS.md) asks for a model that, **before driving**, takes a UAV view and a candidate reference trajectory for a *fixed robot and fixed sensor set*, then predicts what will happen if that robot follows the trajectory. In compact form:

```text
Known before driving:
  UAV RGB view (+ depth/height map when available)
  + candidate path: position, heading/curvature, planned speed along the path
  + robot and sensor configuration (fixed for this model)
                       ↓
  Predicted time, energy, newly discovered area, vibration/bumpiness,
  speed loss, obstacle clearance, and tip-over/noncompletion risk
                       ↓
  Compare candidate routes before sending the robot along one.
```

**Why ask for these outputs?** The likely research reason is that a terrain-cost map alone does not tell a planner which complete route is useful. Two routes may cross the same rock at different speeds; a shorter route may be slower, more energy-intensive, or more likely to stall. A longer route may see more new ground. Prediction must therefore be **conditional on the planned route and speed**, and it must use the particular robot and sensors whose outcomes will be measured. These predictions could support route choice; they do not make the planner or autonomous field deployment validated by themselves.

The paper supplies the idea of learning physical terrain cost from aerial imagery and robot experience. The professor's requested extension turns that local terrain estimate into **route-level consequences**: how many seconds or joules, how much area becomes observable, and which safety margins are tight. This is an inference from the recorded model request, not a claim to know the professor's private reasoning.

## 3. Inputs that matter most, and how each changes the model

| Input | Role in the model | What goes wrong if it is missing or wrong |
|---|---|---|
| **Aerial RGB patch at the right ground location** | Main learned terrain-appearance input for ResNet18 or DINO. It may distinguish visible vegetation, gravel, rock, texture, and obstacles ahead. | A visually good but misregistered patch gets the wrong IMU label. The network learns camera or location shortcuts instead of a terrain-to-outcome relation. RGB alone cannot reveal every hidden soil property. |
| **Reference path, including length, location, and curvature** | Identifies exactly which terrain the robot would cross, how far it travels, and where it turns or approaches obstacles. | An image-wide “roughness score” cannot predict route time or minimum clearance without knowing the route. Curves and straight paths can have different outcomes on the same terrain. |
| **Planned speed along the path** | Time depends directly on speed; vibration, energy, slip, and stall probability can also change with speed. | A model may mistake “slow command” for “rough ground” or predict the same time for 0.5 and 0.9 m/s. Speed must be an explicit feature or controlled experimentally. |
| **Depth/height and obstacle geometry** | Supports slope, clearance, and LiDAR-visibility calculations. In this project it powers geometric area and `d_min` predictions. | DINO RGB features do not by themselves define metric height, metres of clearance, or exactly what the LiDAR can see. Poor height or camera calibration biases geometry. |
| **Robot mechanics and sensor configuration** | Mass, dimensions, locomotion, suspension, LiDAR range/FOV, and camera placement determine what the same route costs and sees. The present model treats these as **fixed**, not learned variable inputs. | Mixing simulated Husky and real Jackal labels without accounting for different platforms invalidates the mapping. A new robot needs adaptation or separate validation. |
| **Clock, pose, and camera-to-ground registration** | Joins the aerial patch to the later IMU/LiDAR/battery label for training and evaluation. | Even a good backbone cannot learn from a patch paired with another place or time. These are training-data alignment inputs; measured future poses must not leak into a pre-drive prediction. |
| **Battery voltage and current** | Required to create a measured energy label in joules. Remaining battery charge can later constrain route choice. | Throttle, wheel RPM, or vibration is not measured electrical energy. This project does not yet have a validated simulated `Mp` or a field-calibrated route-energy model. |
| **Site, run, surface, and weather/condition metadata** | Used to design honest train/validation/test splits and examine generalization. | Random nearby patches from the same drive can enter both training and testing and make error appear artificially low. Different sites or wet/dry conditions may shift the image-to-cost relation. |

**For this project's current DINOv2 trajectory test, the actual learned-head features are narrower than the full vision above:** each 2.5 m planned segment uses the DINOv2 cost-map **mean and maximum** in a 1 m corridor, planned speed capped at the simulator governor (`min(v_ref, 0.85 m/s)`), reference curvature, fixed-throttle flag, and first/last-segment flags. The *image-free* baseline gets the same route/control features without the two cost-map features. A frozen DINOv2 map and these features feed ridge heads for `Mz`, `Mω`, speed ratio, and tilt. The risk model is a separate rough × slow table. Area and clearance use depth-based ray casting. These are implementation choices for the **simulated Husky**, not the exact paper architecture or a real Jackal model. Sources: [`scripts/trajectory_test.py`](../scripts/trajectory_test.py), [`scripts/trajectory_stall_test.py`](../scripts/trajectory_stall_test.py), and [`scripts/geometric_predictors.py`](../scripts/geometric_predictors.py).

## 4. Outputs: prediction, measured target, and present status

| Requested output | Unit / meaning | Measured training or test target | Present status |
|---|---|---|---|
| `T`, travel time | Seconds for the **whole planned route**. | Timestamp difference from motion start to route completion; a stalled drive has time-to-stall, not completed-route time. | Tested on 28 completed seed-4 simulation drives. Image model MAE 3.109 s; image-free speed model 2.450 s. The image model **failed** its baseline gate. |
| `E`, electrical energy | Joules, ideally `∫ battery_voltage × battery_current dt`; include idle consumption during longer routes. | Validated battery V/I with clock alignment and sensor calibration. | **Unavailable as a validated model output** here. Simulated wheel-energy signals failed physical checks. Real Jackal energy still needs calibration and a controlled data set. |
| `A`, discovered area | Unique observable ground area in m², given a path and fixed LiDAR; cells seen twice count once. | New LiDAR return cells, with a fixed range and survey-region definition. | Seed-4 predictions were within ±10% numerically on 10/10 named routes, but the strict gate **failed** because three captures failed quality checks. |
| `Mz`, vibration | Transformed vertical IMU bandpower, not raw acceleration. | IMU acceleration over a position-aligned driving window. | Simulated labels exist. The paper uses 1–30 Hz; the latest simulation labels use **1–15 Hz**. A 50 Hz real IMU cannot reproduce a 1–30 Hz band unchanged. |
| `Mω`, bumpiness | Angular-rate magnitude, typically rad/s. | IMU roll and pitch angular rates. | Simulated labels and predictions exist; platform and capture quality still matter. |
| `ΔV`, speed loss | m/s difference between reachable planned and actual ground speed. | Reference speed and measured ground speed over each segment. | Available in simulation; the speed controller and rough terrain can obscure or change this relationship. |
| `d_min`, obstacle margin | Metres from route/robot to the nearest relevant obstacle. | Ground-filtered LiDAR returns. | Latest geometric prediction met ±0.75 m on **5/10** routes; repeated ≈1.02 m offset on one edge lane remains open. |
| Tilt/tip-over and noncompletion | Maximum roll/pitch in degrees, and/or probability of not finishing the route. | Orientation/gyro and explicit stall/termination records. | Tilt predictions are exploratory; true tip-over safety margin also needs robot geometry. Seed-4 noncompletion-risk Brier was **0.321**, worse than a constant baseline **0.066**. |

These outputs have different mathematical forms. Segment **time and energy add** along a route; area is a **union** of visible cells; minimum clearance is a **minimum**; maximum tilt is a **maximum**; noncompletion risk combines segment survival probabilities. Treating them all as one averaged “terrain score” loses the decision the professor is asking the model to support.

## 5. What matters for *your* next model experiment

1. **Freeze the prediction inputs before driving.** Use only the aerial survey, candidate path, command speed, fixed robot/sensor configuration, and already-trained weights. Actual test-drive IMU, LiDAR, pose, completion and battery data are labels, never pre-drive features. [`FREEZE.json`](../results/20261007_time_area_gate/FREEZE.json) shows this practice for seed 4.
2. **Vary path and speed on several independent sites.** This separates visual terrain effects from route length, controller behavior and site memorization. Split test data by drive and, for the stronger question, by site. Every view of one patch must stay in one split.
3. **Verify alignment before comparing architectures.** Check image timestamp and pose, camera geometry, actual robot footprint, and label variance. ResNet18, DINOv2, DINOv3 and the constant baseline must see the *same* patches, labels and test split.
4. **Evaluate each output against a simple baseline.** Nominal length/speed and image-free speed are necessary for time; a constant drive failure rate for risk; geometric visibility for area; constant-label baselines for vibration. An image model adds value only if it beats the appropriate baseline on genuinely held-out data.
5. **Report blocked outputs honestly.** The seed-4 test had 30 simulated captures, two stalls and eight capture-gate failures; its frozen time and stall models failed. Area was close but did not pass strictly. This is evidence about the current model, not a reason to relabel data or lower a threshold after seeing the results. Full evidence: [`RESULTS.md`](../results/20261007_time_area_gate/RESULTS.md).

## 6. Full machine-extracted text of the local paper

**Extraction provenance:** `pdftotext -raw -enc UTF-8 literature/UAV-assited-paper.pdf` using Poppler 22.02.0; source SHA-256 `1f38ef58ae32b4d565c77adac2c79307c48a9fec0941d31b2dd7ddfbd6ea08e2`. The source has seven pages. Page breaks below are marked `--- Page N ---`. No paper section, caption, table, reference, or extractable word was intentionally omitted. Two nonprinting PDF bracket glyphs in Equation (3) were changed to printable `[` and `]`. Extraction cannot guarantee perfect figure labels, mathematical layout, hyphenation, or reading order; consult the original PDF when exact typography or equations matter. The following is the paper's extracted text, **not** this project's own findings or instructions.

### Page 1

```text
UAV-Assisted Self-Supervised Terrain Awareness
for Off-Road Navigation
Jean-Michel Fortin1, Olivier Gamache1, William Fecteau1, Effie Daum1, William Larrivée-Hardy1,
François Pomerleau1, Philippe Giguère1
Abstract— Terrain awareness is an essential milestone to
enable truly autonomous off-road navigation. Accurately pre-
dicting terrain characteristics allows optimizing a vehicle’s path
against potential hazards. Recent methods use deep neural
networks to predict traversability-related terrain properties
in a self-supervised manner, relying on proprioception as
a training signal. However, onboard cameras are inherently
limited by their point-of-view relative to the ground, suffering
from occlusions and vanishing pixel density with distance. This
paper introduces a novel approach for self-supervised terrain
characterization using an aerial perspective from a hovering
drone. We capture terrain-aligned images while sampling the
environment with a ground vehicle, effectively training a simple
predictor for vibrations, bumpiness, and energy consumption.
Our dataset includes 2.8 km of off-road data collected in
forest environment, comprising 13 484 ground-based images and
12 935 aerial images. Our findings show that drone imagery
improves terrain property prediction by 21.37 % on the whole
dataset and 37.35 % in high vegetation, compared to ground
robot images. We conduct ablation studies to identify the
main causes of these performance improvements. We also
demonstrate the real-world applicability of our approach by
scouting an unseen area with a drone, planning and executing
an optimized path on the ground.
I. INTRODUCTION
Uncrewed Ground Vehicles (UGV) operating off-road
should be capable of establishing a feasible path to their
objective, while limiting mechanical wear and power con-
sumption. This can only be accomplished through terrain
awareness, which is a critical yet unsolved aspect of field
robotics, especially in applications like forestry, search and
rescue and planetary exploration [1]. In contrast to urban
settings, off-road terrains are characterized by their het-
erogeneity and unpredictability. The complexity of vehicle-
terrain interactions arises from a multitude of factors. Soil
characteristics such as geometry, density, cohesion, shear
strength, and water content interact with vehicle proper-
ties including weight, locomotion method, geometry, and
speed [2]. This plethora of variables leads researchers to
seek simplified environment representations to estimate the
traversability of the terrain.
Early research on the topic focused primarily on geo-
metric approaches, i.e., leveraging range sensors to derive
quantitative metrics such as slope and surface roughness [3].
*This research was supported by Fonds de Recherche du Québec Nature
et technologies (FRQNT) Team grant 254912 and Natural Sciences and
Engineering Research Council of Canada (NSERC) DRC Grant through
the grant CRD 538321-18.
1Northern Robotics Laboratory, Université Laval, Québec City,
Québec, Canada jean-michel.fortin@norlab.ulaval.ca
and philippe.giguere@ift.ulaval.ca
UGV
UAV
First-Person View
Occluded
obstacle
Bird's-eye View
Fig. 1: Visual representation of our experimental setup. We pro-
pose a novel approach for self-supervised terrain awareness for
Uncrewed Ground Vehicles (UGV), leveraging an aerial viewpoint
from a hovering Uncrewed Aerial Vehicle (UAV). As illustrated,
the UAV offers a perspective that is better aligned with the terrain
and experiences fewer occlusions.
However, these methods exhibit limitations in environments
where geometry data alone is insufficient to determine
traversability, such as in the presence of mudholes, tall
vegetation, sand or ice patches [1]. Alternatively, appearance-
based methods employ deep neural networks for terrain
classification [4], but exhibit significant challenges in gen-
eralizing to unobserved classes or changes in environmental
conditions [5]. Furthermore, classification is constrained by
inherent variability, as a patch of dirt will fluctuate signifi-
cantly in terms of cohesion and shear resistance based on its
moisture content [2].
Self-supervised learning has recently gained traction as
a promising avenue to enhance the reliability of terrain
characterization [1], [5]. This approach enables robots to
learn from their own experience, effectively reducing the
need for manual labeling, accounting for vehicle capabilities,
and opening the possibility of lifelong learning. However, the
prediction of terrain properties from a distance is limited by
the selection of exteroceptive sensors, particularly in terms of
their Point-of-View (PoV) relative to the ground. In fact, a
camera or lidar placed on a mobile robot can easily miss
a ditch or be obstructed by tall grass, as highlighted in
Figure 1. Moreover, the pixel density on the ground decreases
quadratically with distance, leading to imprecise predictions
from afar.
arXiv:2409.18253v2
[cs.RO]
26
Mar
2025
```

### Page 2

```text
Consequently, we propose a novel approach for self-
supervised terrain characterization that leverages an aerial
perspective. While UGVs can suffer momentary pitch and
roll motions, the outdoor world is a predominantly two-
dimensional environment. In this scenario, the addition of
a top-down perspective of the surroundings holds significant
potential. Figure 1 provides a visual representation of this
configuration, illustrating an UAV positioned above a UGV,
offering an elevated point that facilitates predictive analysis
of the terrain and potential obstacles along the vehicle path.
To the best of our knowledge, this is the first work on self-
supervised terrain characterization that compares the terrain
analysis capabilities of aerial against ground-based images.
In short, our contributions are the following:
1) A novel approach for self-supervised terrain prediction,
leveraging an aerial viewpoint;
2) An analysis of the improvements of using aerial im-
agery over ground-based cameras; and
3) A real-world demonstration of the potential of aerial
scouting to plan missions ahead for UGVs.
II. RELATED WORK
A. Estimating Terrain Properties In Situ
Terramechanics is the study of the interaction between a
vehicle and its underlying terrain [2]. Whereas studies of soil
properties usually require dedicated equipment, our objective
is to estimate terrain properties in situ – through direct
ground contact – using standard onboard robot sensors. Early
research in this field explored different sensor modalities
for terrain classification. Ojeda et al. [6] highlighted that
the roll and pitch velocities, the acceleration on the Z-axis,
along with power consumption, were particularly effective
in distinguishing between gravel, grass, sand, pavement and
dirt. Building on these conclusions, Reina et al. [7] developed
methods to predict specific terrain properties such as motion
resistance coefficients and slip track – the distance of the
instantaneous center of rotation along the Y-axis – for skid-
steering vehicles. Both approaches use data from an Inertial
Measurement Unit (IMU), wheel encoders, and motor current
sensors. More recently, deep neural networks have been
employed to analyze spectrograms of combined inertial and
motor data for terrain classification [8], [9].
These studies offer valuable insights into the use of
standard onboard sensors and robot-terrain interactions to es-
timate terrain properties. However, they are primarily limited
to in situ predictions, which is unsuitable for path planning
or predictive control. In the context of this research, we
are interested in leveraging proprioceptive sensing to predict
terrain properties from a distance.
B. Predicting Terrain From a Distance
Predicting terrain properties in advance requires the use
of exteroceptive sensors. High-dimensional or unstructured
data sources, such as point clouds or images, introduce
significant challenges, leading researchers to exploit the
strengths of deep neural networks. These networks excel at
learning features in high-dimensional spaces that correlate
with specific tasks. Over the last decade, various approaches
have been explored to predict traversability, which refers to
a ground vehicle’s ability to navigate a particular terrain.
Although geometry analysis [3] and terrain classification [4]
have shown promise in enhancing traversable path planning
for off-road conditions, they face limitations in their abil-
ity to identify non-geometric hazards and capture the full
spectrum of terrain properties. Consequently, our analysis
emphasizes on self-supervised terrain assessment methods,
which promise to be more scalable, platform-aware and
adaptive to new environments.
Determining the appropriate training signal and its acqui-
sition method is complex and largely depends on the robot’s
intended task. To maximize passenger comfort, Castro et al.
[10] devised vibration metrics that correlate with the Z-axis
acceleration of the vehicle, while Yao et al. [11] also included
roll and pitch velocities, all measured by an IMU. Some
researchers analyze the discrepancies between predicted and
actual motion to derive traversability scores [12] or to train a
terrain-aware motion models [13], [14]. In the case of legged
robots, force-torque sensors mounted on the robot’s feet can
extract ground reaction scores through wavelet analysis [15].
Karnan et al. [16] demonstrate a self-supervision method
to learn visual embeddings closely related to raw proprio-
ceptive measurements, without any manual data processing.
Lastly, carefully tuned traversability heuristics derived from
geometric analysis can serve as training signals [17], [18],
acknowledging that the quality of the predictor is upper
bounded by these heuristics. While all these approaches have
merit, our work aims to demonstrate that terrain properties
can be predicted more accurately from top-down images.
Therefore, we focus on predicting vibrations and power
consumption, as proxies that correlate more closely with
robot-terrain interactions.
The aforementioned works primarily use cameras, some-
times combined with depth sensors, as input sources. These
cameras are typically mounted on the UGV, offering a
limited perspective of the surrounding terrain. While many
researchers work directly with First-Person View (FPV) im-
ages, some have demonstrated the advantages of projecting
these images to a Bird’s-Eye View (BEV) for improved
coherence and easier sensor fusion [10], [11], [13], [16].
However, the BEV approach has its limitations. As the
distance from the camera increases, pixel density experiences
a quadratic decay, resulting in blurry images, especially when
projected over a depth map [10]. Moreover, FPV image
quality significantly deteriorates when the UGV experiences
high pitch and roll motions, frequent in off-road driving,
further complicating the projection process. To address these
challenges, we propose to leverage aerial imagery from a
hovering drone to predict terrain properties from a consistent,
high-quality overhead view of the terrain.
C. UGV-UAV Collaboration
With the growing popularity of multi-robot systems and
swarm robotics, there has been a push to explore how to
combine sensors positioned on different robots. For instance,
```

### Page 3

```text
in search and rescue scenarios [19], [20], UAVs are used for
scouting or mapping the environment before deploying the
UGV. Early experiments by Stentz et al. [19] demonstrated
that including aerial information yields better global planning
and safer trajectories for the ground vehicle, especially in the
presence of negative obstacles, such as holes or ditches. More
recently, Delmerico et al. [20] implemented a similar system,
in which a drone equipped with a monocular camera creates
a grid of the environments with terrain classification and
elevation data for safe path planning on the ground. However,
experiments were limited to urban areas with distinct terrain
types. Recent work achieved effective collaboration by using
UAVs equipped with downward-facing lidars and UGVs to
generate large-scale cross-view risk maps [21]. Furthermore,
the authors exploit the semantic information as a predictor of
terrain traversability, enabling UGVs to assess unvisited areas
using aerial maps and expanding their operational awareness.
Finally, Manderson et al. [22] demonstrated the potential
of combining aerial and onboard camera images by training
an off-policy Reinforcement Learning (RL) agent to avoid
rough terrain. Sparse aerial images are fed as additional
observations to the agent, which resulted in a consistent
improvement in navigating over smooth terrain compared to
relying solely on a FPV. While these results are very en-
couraging, our study focuses on analyzing the limitations of
the onboard viewpoint and the advantages of the aerial one.
We combine the scalability of self-supervised learning with
the flexibility, increased Field-of-View (FoV) and uniform
spatial resolution of UAVs to predict terrain properties more
accurately and explore unknown areas beforehand.
III. METHODOLOGY
A. Data Collection
We used a half-ton Clearpath Warthog attached with an
Aruco marker on top to facilitate visual detection. Data
collection was performed at the Montmorency research for-
est, in areas where unobstructed aerial views were possible.
Selected terrains included a large quarry, forest trails, high
vegetation, rough gravel, and a mossy area. The assembled
dataset contains camera images from a ZED X stereo camera
(5 Hz), accelerometer and gyroscope measurements from an
Xsens Mti-30 IMU (100 Hz), power measurements from the
main battery (10 Hz) and Global Navigation Satellite System
(GNSS) measurements from an Emlid Reach M2 receiver
(5 Hz), with Real-Time Kinematic (RTK) corrections from a
base station. Simultaneously, a DJI Mavic 3E drone hovered
approximately 10 m above the robot, recording 4K videos
at 30 frames per second (fps). Time synchronization inside
the UGV is assured using the Precision Time Protocol
(PTP) over the Ethernet network, and drone images were
synchronized manually by finding the video frame where
the vehicle initiates movement.
The robot was set to drive forward at a constant velocity
of 1.5 m s−1
, which is a compromise between discerning
ground vibrations and limiting the vehicle’s natural oscil-
lations at high speed. A human supervisor was present to
alter the robot’s trajectory to prevent collisions or avoid
moving out of the drone’s sight. Overall, the collected dataset
accounts for 45 minutes of driving, for a total of 7536 unique
terrain patches over a distance of 2.8 km. The ground dataset
is composed of 13 484 images and the aerial dataset contains
12 935 images.
B. Patch Extraction
Our predictor is trained using terrain patches extracted
along the robot’s traveled path. This pipeline, displayed in the
left part of Figure 2, first requires projecting the UGV’s front
camera images to a BEV format. We make the hypothesis
that the ground is locally flat around the robot, and then find
the rigid transformation G
CT ∈ SE(3) between the ground
plane G and the camera frame C. However, as the robot
suffers from pitch and roll motion during data acquisition,
this transformation cannot be assumed to be fixed. Our
calibration procedure determines the extrinsic transformation
R
CT between the camera’s optical frame and the robot’s base
link R by placing a chessboard on a flat ground in front
of the robot. Then, we can estimate the transformation G
RT
between the robot frame and the ground plane during motion,
using the roll and pitch calculated by the IMU’s Madgwick
filter, resulting in C
GT = C
RT R
GT.
For aerial images, we maintain the locally flat ground
assumption, and consider that drone images are rectified
and normal to the ground plane, which is assured by the
UAV’s gimbal compensation. This yields a constant Ground
Sampling Distance (GSD) in the image, computed by di-
viding the perimeter of the marker (in pixels) by its known
perimeter (1.4 m). Similarly, the robot’s heading relative to
the image plane is aligned by taking the vector going through
the marker’s center.
Terrain patches are sampled at specific points of interest
along the traversed path, which are the same for both onboard
and aerial images. Wheel odometry measurements are used
to filter out timestamps where the robot was not going
straight, effectively removing manually driven segments.
Points of interest are taken from the RTK localization at fixed
distance intervals of 30 cm to distribute data evenly. The
extracted patches measure 1.5 m x 1.5 m, which is roughly
the robot’s footprint on the ground. The pose of the robot
for each image acquisition is interpolated linearly between
localization timestamps. As the same terrain patch is seen
more than once, the multiple views are accumulated in a
common folder and one patch is randomly sampled from
it during training, increasing viewpoint invariance implicitly
[16].
C. Label Generation
Self-supervised terrain prediction requires a training signal
that correlates with the robot’s interaction with the terrain. In
this work, we define three terrain-related metrics to evaluate
the capabilities of our trained models: a vibration metric Mz,
a bumpiness metric Mω, and a power consumption metric
Mp. We derive Mz by analyzing the frequency spectrum
of the IMU-measured Z-axis acceleration az, as in [10].
Specifically, we compute the power spectral density SW
az
over
```

### Page 4

```text
ResNet18
UGV Training
backprop
Labels
UAV
IMU
Power
+
-
MLP
Fig. 2: Overview of our pipeline for data collection and terrain properties learning. (Top Left) Extraction of image patches along the
robot’s path from onboard UGV images involves projecting the image into a BEV and extracting patches at specified points of interest.
(Bottom Left) For aerial images, the same patches are extracted relative to the robot’s position, identified by an Aruco marker. (Middle)
Depiction of the terrain predictor, featuring a ResNet architecture coupled with a fully-connected network for the regression of a single
terrain-related metric. (Left) Application of proprioceptive measurements to generate labels that correlate with terrain characteristics.
a time window W using Welch’s method [23] and calculate
the bandpower B as
B(t) =
Z fmax
fmin
SW
az
(f) df, (1)
where fmin = 1 Hz and fmax = 30 Hz. The evaluation
window W represents the time required for the robot to
traverse a terrain patch equal to its own length. We refer
to this time as 2α, meaning that a window is given by
W = [t − α, t + α]. To mitigate the influence of extreme
peaks and achieve a more balanced distribution of labels
for training, we apply a logarithmic transformation to B.
Additionally, we shift the resulting distribution to ensure all
values remain positive. Using (1), the final vibration metric
is calculated using
Mz(t) = ln (1 + B(t)) . (2)
Inspired by the findings of Ojeda et al. [6], we use the roll
and pitch angular velocities (ωx, ωy) to devise a bumpiness
metric Mω as
Mω(t) =
[
ωx(t)
ωy(t)
]
. (3)
To predict power consumption, we introduce a metric Mp
that quantifies the electrical energy required for the vehicle
to traverse a terrain patch equal to its own length. This metric
is calculated using the following formula:
Mp(t) =
t+α
X
t−α
Ib(t)Vb(t)∆t, (4)
where Ib(t) and Vb(t) represent the measured current and
voltage of the main battery at time t, respectively, while α
is defined as previously mentioned. A discretized Gaussian
filter of parameters N(0, 0.52
) was applied on each of the
presented metrics, making the analyzed signals smoother. A
sample of the raw measurements and generated metrics is
presented on the right part of Figure 2.
D. Terrain Predictor
We train a deep neural network from the previously
described data to predict terrain properties from images
of terrain patches. Since Convolutional Neural Networks
(CNN) perform well on texture analysis, we selected a
ResNet18 backbone [24], followed by a three-layer fully-
connected network, to regress a single value. This network
is represented in the center of Figure 2.
During inference, we use a sliding window to extract a
grid of terrain patches from the BEV images. These patches
overlap on each other to smooth the resulting predictions and
mitigate the effect of false negatives. Local maps of predicted
properties are generated by passing this batch of patches
through the trained predictor, and reconstruct the final map
by averaging the predictions for each pixel.
IV. EXPERIMENTS AND RESULTS
We hereby present our experimental protocol and results,
focusing on the benefits of aerial perspective in terrain
analysis. We explore whether an aerial PoV enhances our
understanding of specific terrain properties and investigate
the factors that influence prediction accuracy. In addition,
we demonstrate the scalability of our approach for real-world
deployments.
A. Implementation Details
The predictor was trained on an Nvidia RTX-3090 GPU,
with a batch size of 256 and a learning rate of 5×10−5
. Input
patches resized to 256 x 256 pixels, and applied min-max
normalization. Each conducted experiment follows a 5-fold
cross-validation procedure to mitigate the effect of the small
dataset. The training set contains 90 % on the data samples,
whereas the validation set holds the remaining 10 %. Output
labels correspond to one of the previously defined terrain-
related metrics, with min-max applied normalization over
the whole training set. Consequently, the predictor’s output
is passed through a sigmoid activation function to predict
normalized values in [0, 1]. For the real-world experiment,
this network was deployed on an Nvidia Jetson Orin AGX
embedded computer.
B. Aerial images for terrain prediction
Our initial hypothesis is that a top-down view of the
terrain provides better insight on its properties than an
onboard camera with an oblique viewpoint. To validate this
hypothesis, we perform some experiments on the assembled
```

### Page 5

```text
Terrain
Vibration (Mz) Angular vel. (Mω) Power (Mp)
UGV UAV UGV UAV UGV UAV
Quarry 0.0911 0.0671 0.0693 0.0600 0.0510 0.0374
Trails 0.0819 0.0755 0.0742 0.0600 0.0346 0.0283
Mossy 0.0825 0.0447 0.0490 0.0436 0.0361 0.0245
Gravel 0.0906 0.0686 0.0616 0.0539 0.0361 0.0316
Vegetation 0.1389 0.0806 0.1217 0.0794 0.1285 0.0831
Whole 0.0728 0.0539 0.0592 0.0458 0.0374 0.0316
TABLE I: Prediction RMSE on the assembled aerial (UAV) and
ground (UGV) datasets, for the three metrics. Shown results are
averaged using a 5-fold cross-validation procedure.
patch dataset. Table I shows the average Root Mean Squared
Error (RMSE) of the prediction on a subset of data, using
5-fold cross-validation. Note that for UGV patch extraction,
we kept only patches that were 5 m or closer to the camera,
to reduce the impact of projection blur and provide a fair
comparison. The results highlight that the predictor relying
on aerial patches performs on average 21.37 % better on all
metrics and subsets of data than the one relying on ground-
based ones. Interestingly, we notice that the discrepancy
is much higher on the high vegetation dataset, with an
improvement margin of 37.35 %. This can be explained by
the obstructed PoV of the UGV, which cannot distinguish
what is behind the grass, as illustrated in Figure 1.
Another factor of high influence on the performance of
the predictor on ground-based images is the reduction of
the pixel density with distance. Indeed, as shown in the top
part of Figure 3, the quality of extracted terrain patches
decreases drastically with their distance from the camera.
Without loss of generality, for a camera with its optical axis
parallel to the ground, the footprint of a pixel projected on
the ground, and seen from BEV, grows to the square of
the distance. Specifically, the height of one pixel on the
ground is equal to 2.34 mm for a patch located at 1 m from
the robot, compared 14.38 cm at 10 m. In comparison, the
drone images provide an evenly distributed GSD of 3.66 mm
when capturing images at 10 m of altitude. The bottom graph
in Figure 3 shows the results of an experiment where the
predictor was trained with all the extracted terrain patches
up to a distance of 10 m from the robot. The trained model
was evaluated on terrain patches located further and further
away from the robot, in intervals of 1 m. The results validate
that performances decrease monotonically with the distance
from the camera, which correlates with the decrease in spatial
resolution. The first step is an outlier and stems from the fact
that the dataset contains fewer patches located between 1 and
2 meters, considering the camera angle and the patch width.
Notice how the mean prediction error for the aerial dataset is
still below the lowest value of the ground dataset, confirming
that others factors, such as occlusions and viewing angle, also
affect the predictions. To further prove this trend, we conduct
a second test, where we artificially blurred the aerial patches
with a dominantly vertical Gaussian kernel. We adjusted the
kernel’s vertical standard deviation to the equivalent pixel
size for ground patches, which grows to the square of the
UAV UGV
Mean
UAV
Fig. 3: Ablation study showing the impact of patches’ distance to
the UGV’s camera on RMSE of prediction of Mz. The quantitative
results are complemented with typical ground images at different
distances, where each row is for a different terrain patch seen
from below by the vehicle. The same patch acquired from the
UAV is shown on the left, highlighting the absence of deformation
compared to ground images.
1 2 3 4 5 6 7 8 9 10
Simulated Distance Blur (m)
0
.
0
5
5
0
.
0
6
0
0
.
0
6
5
0
.
0
7
0
0
.
0
7
5
M
z
RMSE
Fig. 4: Impact of blurring aerial patches on RMSE of prediction
of Mz. The X-axis is a simulated distance based on the GSD
increasing quadratically with the distance. To simulate the observed
effects on ground images, we increased the blurring kernel’s stan-
dard deviation in the Y-axis.
horizontal distance between the camera and the patch. The
network was trained multiple times with increasing blur
distributions and evaluated on images with the same blurring
function applied. The resulting RMSE curve is displayed in
Figure 4, and highlights a similar trend than the distance
experiment in Figure 3, confirming that projection blur is one
of the main causes limiting the UGV’s prediction accuracy.
The previous experiments lead us to conclude that the
prediction range of the UGV is constrained to a maximum
```

### Page 6

```text
6 m due to the quadratic growth of the blur with distance.
Elevating the camera position would not adequately address
this issue, as the ground area represented by each pixel only
expands linearly with camera height. This limitation raises
significant doubts about the effectiveness of any method
relying on onboard cameras for high-speed terrain assess-
ment, even before factoring in the additional complications
of motion blur.
C. Real-World Demonstration
The ability to deploy a UAV above an unknown terrain
allows for faster scouting and assessment of the ground
properties without risking UGV entrapment in unforeseen
terrain obstacles. Building on our previous experiments, we
demonstrate the real-world applicability of our system by
using UAV-captured images of an unexplored environment
to predict an optimized path for our UGV. As illustrated
in the upper portion of Figure 5, we deployed the UAV
on Université Laval’s campus, an area not included in our
training dataset, to survey a designated field. Using the
acquired images and RTK GNSS localization of the drone,
we construct a local traversability map based on each of
our three metrics. Figure 5 displays these predicted terrain
maps along with optimized paths, calculated using Dijkstra’s
shortest path algorithm.
By observing the resulting traversability maps, we note
several elements that confirm the network’s comprehension
of the terrain. Interestingly, all three metrics were able to
segment the road from the vegetation, and identified the road
as the preferred path for our UGV. This effect is particularly
pronounced for Mp, since driving on vegetation is more
power consuming than fine gravel roads. As highlighted by
the marker 1
⃝, each metric successfully identified the small
logpile and the puddle, and planned optimal trajectories that
navigate between them. Moreover, we notice that Mz and
Mω confidently detected a large ground depression, marked
by 2
⃝. Given that Mz is based on UGV vibrations, and Mω
on roll and pitch angular velocities, such obstacles impact
greatly the estimated traversability cost.
We executed two trajectories from Figure 5 with our UGV,
the baseline shown as a dashed black line and the Mz
optimized path in purple. The baseline consists of the shortest
traversable path from the start point to the end, and resulted
in the UGV struggling to achieve its goal due to highly
uneven terrain. On the contrary, the optimized path from Mz
showed the UGV effectively avoiding environment obstacles
which resulted in a smooth traversal of the unknown area.
V. CONCLUSION
In this paper, we proposed a novel method for self-
supervised terrain characterization leveraging an aerial per-
spective. Our results show a significant improvement in
terrain predictions, as the predictor trained on aerial images
consistently perform 21.37 % better compared to ground-
based images, as evaluated on three distinct terrain-related
metrics. The disparity is more significant in high vegetation,
exhibiting an improvement margin of 37.35 %, attributed
2
2
End
Start
1
2 Baseline
Fig. 5: Field demonstration highlighting our method capability to
efficiently estimate the ground properties from a drone survey.
A terrain map and an optimized trajectory is calculated for each
developed metric. The baseline is the shortest feasible path from
the start point to the end point. 1
⃝ Two obstacles were avoided by
all three metrics. 2
⃝ Detection of a large hole by Mz and Mω.
to important occlusion. We analyze the reasons for this
improvement through extensive ablation studies and qual-
itative analysis, focusing primarily on image deformation
and limited pixel density caused by the PoV of the UGV’s
camera. We show that the prediction range of our UGV
is limited to 6 m, raising serious questions about the value
of FPV images for off-road terrain assessment. Finally, we
integrated our system in a real-world scenario for aerial
scouting of unseen areas and optimized path planning for
a UGV, and successfully traveled a path calculated from the
drone images’ predictions.
Looking ahead, we see several promising directions for
further research. Our current approach, which relies on
top-down monocular images, lacks crucial geometric data.
To address this, we propose incorporating photogrammetry
techniques to generate depth information. This would allow
providing an additional elevation layer to the predictor, sig-
nificantly improving the detection of geometric obstacles and
uneven terrain. Additionally, we aim to tackle the challenge
of snow characterization, which is particularly difficult to
assess using visual data alone. Hence, we plan to integrate
new sensor modalities, such as thermal imaging, to provide
a more comprehensive understanding of the terrain.
REFERENCES
[1] P. V. Borges, T. Peynot, S. Liang, et al., “A Survey
on Terrain Traversability Analysis for Autonomous
Ground Vehicles: Methods, Sensors, and Challenges,”
Field Robotics, vol. 2, no. 1, pp. 1567–1627, 2022.
```

### Page 7

```text
[2] J. Y. Wong, Terramechanics and Off-Road Vehicle En-
gineering: Terrain Behaviour, Off-Road Vehicle Per-
formance and Design. Butterworth-Heinemann, 2009.
[3] P. Fankhauser, M. Bloesch, and M. Hutter, “Proba-
bilistic Terrain Mapping for Mobile Robots with Un-
certain Localization,” IEEE Robotics and Automation
Letters, vol. 3, no. 4, pp. 3019–3026, 2018.
[4] K. Viswanath, K. Singh, P. Jiang, P. Sujit, and S. Sari-
palli, “OFFSEG: A Semantic Segmentation Frame-
work For Off-Road Driving,” in 2021 IEEE 17th
international conference on automation science and
engineering (CASE), IEEE, 2021, pp. 354–359.
[5] D. C. Guastella and G. Muscato, “Learning-Based
Methods of Perception and Navigation for Ground
Vehicles in Unstructured Environments: A Review,”
Sensors, vol. 21, no. 1, p. 73, 2020.
[6] L. Ojeda, J. Borenstein, G. Witus, and R. Karlsen,
“Terrain Characterization and Classification with a
Mobile Robot,” Journal of field robotics, vol. 23, no. 2,
pp. 103–122, 2006.
[7] G. Reina and R. Galati, “Slip-based terrain estimation
with a skid-steer vehicle,” Vehicle System Dynamics,
vol. 54, no. 10, pp. 1384–1404, 2016.
[8] F. Vulpi, A. Milella, R. Marani, and G. Reina, “Re-
current and convolutional neural networks for deep
terrain classification by autonomous robots,” Journal
of Terramechanics, vol. 96, pp. 119–131, 2021.
[9] D. LaRocque, W. Guimont-Martin, D.-A. Duclos, P.
Giguère, and F. Pomerleau, “Proprioception Is All You
Need: Terrain Classification for Boreal Forests,” arXiv
preprint arXiv:2403.16877, 2024.
[10] M. G. Castro, S. Triest, W. Wang, et al., “How
Does It Feel? Self-Supervised Costmap Learning for
Off-Road Vehicle Traversability,” in 2023 IEEE In-
ternational Conference on Robotics and Automation
(ICRA), IEEE, 2023, pp. 931–938.
[11] X. Yao, J. Zhang, and J. Oh, “RCA: Ride Comfort-
Aware Visual Navigation via Self-Supervised Learn-
ing,” in 2022 IEEE/RSJ International Conference on
Intelligent Robots and Systems (IROS), IEEE, 2022,
pp. 7847–7852.
[12] J. Frey, M. Mattamala, N. Chebrolu, C. Cadena,
M. Fallon, and M. Hutter, “Fast Traversability Esti-
mation for Wild Visual Navigation,” arXiv preprint
arXiv:2305.08510, 2023.
[13] P. Maheshwari, W. Wang, S. Triest, et al., “PIAug–
Physics Informed Augmentation for Learning Vehicle
Dynamics for Off-Road Navigation,” arXiv preprint
arXiv:2311.00815, 2023.
[14] M. V. Gasparino, A. N. Sivakumar, Y. Liu, et al.,
“WayFAST: Navigation With Predictive Traversability
in the Field,” IEEE Robotics and Automation Letters,
vol. 7, no. 4, pp. 10 651–10 658, 2022.
[15] L. Wellhausen, A. Dosovitskiy, R. Ranftl, K. Walas,
C. Cadena, and M. Hutter, “Where Should I Walk?
Predicting Terrain Properties From Images Via Self-
Supervised Learning,” IEEE Robotics and Automation
Letters, vol. 4, no. 2, pp. 1509–1516, 2019.
[16] H. Karnan, E. Yang, D. Farkash, G. Warnell, J.
Biswas, and P. Stone, “STERLING: Self-Supervised
Terrain Representation Learning from Unconstrained
Robot Experience,” in 7th Annual Conference on
Robot Learning (CoRL), 2023.
[17] J. Frey, S. Khattak, M. Patel, et al., “RoadRunner -
Learning Traversability Estimation for Autonomous
Off-road Driving,” arXiv preprint arXiv:2402.19341,
2024.
[18] E. Chen, C. Ho, M. Maulimov, C. Wang, and
S. Scherer, “Learning-on-the-Drive: Self-supervised
Adaptation of Visual Offroad Traversability Models,”
arXiv preprint arXiv:2306.15226, 2023.
[19] A. Stentz, A. Kelly, P. Rander, et al., “Real-Time,
Multi-Perspective Perception for Unmanned Ground
Vehicles,” 2003.
[20] J. Delmerico, E. Mueggler, J. Nitsch, and D. Scara-
muzza, “Active Autonomous Aerial Exploration for
Ground Robot Path Planning,” IEEE Robotics and
Automation Letters, vol. 2, no. 2, pp. 664–671, 2017.
[21] R. Wang, M. Fu, J. Yu, Y. Yang, and W. Song, “Risk-
Inspired Aerial Active Exploration for Enhancing Au-
tonomous Driving of UGV in Unknown Off-Road
Environments,” in 2024 IEEE International Confer-
ence on Robotics and Automation (ICRA), IEEE, 2024,
pp. 14 390–14 396.
[22] T. Manderson, S. Wapnick, D. Meger, and G. Dudek,
“Learning to Drive Off Road on Smooth Terrain
in Unstructured Environments Using an On-Board
Camera and Sparse Aerial Images,” in 2020 IEEE
International Conference on Robotics and Automation
(ICRA), IEEE, 2020, pp. 1263–1269.
[23] P. Welch, “The Use of Fast Fourier Transform for
the Estimation of Power Spectra: A Method Based on
Time Averaging Over Short, Modified Periodograms,”
IEEE Transactions on Audio and Electroacoustics,
vol. 15, no. 2, pp. 70–73, 1967.
[24] K. He, X. Zhang, S. Ren, and J. Sun, “Deep Residual
Learning for Image Recognition,” in Proceedings of
the IEEE Conference on Computer Vision and Pattern
Recognition, 2016, pp. 770–778.
```
