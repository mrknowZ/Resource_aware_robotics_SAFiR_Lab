# Resource-Aware Off-Road Exploration Project Plan

## Main Objective

Develop an autonomous UGV exploration system that uses aerial information and onboard resource state to maximize exploration efficiency.

Primary platforms:

- Clearpath Jackal
- Clearpath Husky

## Overall Architecture

Aerial / Satellite Image
        |
        v
DINOv2 Visual Features
        |
        v
JAFAR Feature Upsampling
        |
        v
Global Traversability Prediction
        |
        +------------------+
        |                  |
        v                  v
Traversability Cost    Energy Cost
        |                  |
        +---------+--------+
                  |
                  v
        Resource-Aware Planner
                  ^
        +---------+----------+
        |         |          |
        v         v          v
Local LiDAR   Battery     CPU/GPU
Camera        Power       Temperature
        |         |          |
        +---------+----------+
                  |
                  v
                 Nav2
                  |
                  v
          Jackal / Husky

## Planner Objective

For each candidate exploration frontier f:

U(f) =
wI * InformationGain(f)
- wD * Distance(f)
- wT * TraversabilityCost(f)
- wE * EnergyCost(f)
- wC * ComputeCost(f)

Choose:

f* = argmax U(f)

## Global vs Local Navigation

Global information:

- satellite images
- UAV imagery
- terrain priors
- DEM/slope
- predicted traversability
- predicted energy

Local information:

- 3D LiDAR
- camera
- odometry
- IMU
- local obstacles

Global maps guide long-range decisions.

Local perception always has priority for immediate safety and obstacle avoidance.

## Traversability Pipeline

Satellite RGB
    |
    v
DINOv2
    |
    v
JAFAR
    |
    v
Dense visual features

Robot measurements:
GPS + terrain observations + local traversability
    |
    v
Training samples
    |
    v
Regression / Gaussian Process
    |
    v
Global traversability map

## Energy Pipeline

Record:

- position
- terrain
- speed
- slope
- turning
- voltage
- current
- power
- energy

Learn:

Energy per meter =
f(terrain, slope, speed, turning)

Use predicted energy along planned paths.

## Compute-Aware Pipeline

Monitor:

- CPU
- GPU
- RAM
- temperature
- inference latency
- computer power
- battery

Reduce computational load when resources become constrained.

## Degraded Mode

Normal mode:

- full perception
- frequent planning
- full model inference

Moderate-resource mode:

- reduced inference frequency
- reduced planning frequency
- fewer frontier candidates

Low-resource mode:

- minimum required perception
- return-home priority
- preserve battery reserve

Return-home constraint:

Remaining Energy >
Estimated Return Energy + Safety Reserve

If false:

stop exploration and return home.

## Evaluation

Compare:

B0 - Standard Nav2
B1 - Frontier exploration
B2 - Local traversability-aware exploration
B3 - Aerial-prior exploration
B4 - Resource-aware exploration

Primary metrics:

- coverage %
- mission time
- path length
- total energy
- area / Joule
- CPU usage
- GPU usage
- area / CPU-second
- success rate
- interventions
- return-home success
