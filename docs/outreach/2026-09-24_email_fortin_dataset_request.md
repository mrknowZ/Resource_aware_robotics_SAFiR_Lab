# Email draft — dataset request to the authors of Fortin et al. (ICRA 2025)

**Status:** draft, not sent. Fill in the [bracketed] fields before sending.
**To:** jean-michel.fortin@norlab.ulaval.ca
**Cc:** philippe.giguere@ift.ulaval.ca
(Both addresses come from arXiv:2409.18253v2, page 1.)

---

**Subject:** Request for access to the UAV-assisted terrain-awareness dataset (arXiv:2409.18253) for a DINOv2/DINOv3 comparison

Dear Jean-Michel Fortin and Professor Giguère,

My name is [Your name]. I am a [MSc/PhD student / research assistant] at [University, lab], working under [Supervisor's name]. I am writing about your paper *"UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation"* (ICRA 2025, arXiv:2409.18253). I would like to ask whether your dataset could be shared for research use.

**What I am working on.** I am reproducing your method and extending it with a comparison of feature backbones. I evaluate your ResNet18 predictor alongside frozen DINOv2 and DINOv3 features with a regression head. The drone photographs the ground ahead of the robot, and the IMU-derived vibration cost (Mz) serves as the label. Because I do not yet have suitable real paired data, I built the full pipeline in simulation: Unreal Engine with Cosys-AirSim (HERCULES), using a simulated Husky and a nadir-camera drone. The pipeline covers aerial capture, alignment of the image patches to the robot's path, IMU-derived labels, and training and evaluation of the three backbones.

**The problem I have run into.** The pipeline works end to end. However, the simulated terrain does not provide a meaningful learning signal:

- On photogrammetry terrain (Cesium 3D Tiles), the vibration comes from irregularities in the collision mesh that are not visible in the aerial image. Across two test rounds (up to 120 labelled samples, five surface types), no model beat a constant-mean predictor. A predictor given the true surface type also failed to beat it. About 85% of the label variance lies within single runs rather than between surfaces.
- On authored environments (Unreal landscapes), surface appearance is mostly texture. The robot experiences nearly identical vibration on visibly different ground.
- The simulated IMU updates only 40–75 times per second, so I had to use a 1–15 Hz band instead of your 1–30 Hz.

For these reasons I cannot yet say anything meaningful about how DINOv2 and DINOv3 compare with ResNet18 on this task. Real aligned aerial and proprioceptive data such as yours would make that comparison possible.

**My request.** Would you be willing to share your dataset, or the part of it you are able to release, for non-commercial research use? The most useful parts would be:

1. the aligned aerial (and, if possible, ground) terrain patches;
2. the corresponding labels (Mz, Mω, and Mp if available), or the raw IMU and localisation streams with timestamps so that I can recompute them;
3. the train/validation split or fold assignment you used, so that my results are directly comparable to yours.

I would of course follow any conditions you set: licence terms, a data-use agreement, no redistribution, and proper citation of your paper and dataset. I would be glad to share my results and code with you, including the DINOv2/DINOv3 comparison on your data.

If sharing the data is not possible, I would still be grateful for a few details that would help my reproduction:

- the IMU sampling rate you used;
- the length of the label integration window;
- how the labels were normalised across the dataset.

Thank you very much for your time and for your work on this topic.

Kind regards,
[Your full name]
[Position, Lab]
[University]
[Email] · [Phone, optional]
[Supervisor: Name, email — optional]
