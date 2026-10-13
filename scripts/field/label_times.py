"""Distinguish a patch's spatial centre time from its sensor interval midpoint."""
import math


def image_center_time(row):
    """Use distance-midpoint time when recorded; preserve legacy semantics otherwise."""
    raw = row.get('spatial_center_t')
    value = float(raw) if raw not in (None, '') else (float(row['t_start']) + float(row['t_end'])) / 2
    if not math.isfinite(value) or not float(row['t_start']) <= value <= float(row['t_end']):
        raise ValueError('image centre must lie within measured traversal interval')
    return value
