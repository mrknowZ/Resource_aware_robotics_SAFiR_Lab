# 20261011_repeatability

**What:** why two passes over the same spot give different vibration readings (driving vs direction vs position
drift).

**Made by:** `scripts/field/repeatability_drivers.py`.

**Open first:** `RESULTS.md`

**Conclusion:**
- asphalt: driving changes matter;
- grass slope: up- vs downhill direction matters;
- mixed ground (s3): passes within 2 min agree well (r 0.89), so position drift causes the rest.

Corrects the earlier "labels barely repeat".
