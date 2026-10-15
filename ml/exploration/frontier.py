"""Frontiers: known traversable cells that touch unknown cells; clustered by 8-connectivity."""
import numpy as np
from scipy.ndimage import binary_dilation, label


def frontier_clusters(known, traversable, min_cells=8):
    """Return [{'cells': (k,2) array, 'size': k, 'goal': (i, j)}]; goal = the cluster cell nearest its centroid."""
    unknown = ~known
    edge = known & traversable & binary_dilation(unknown, structure=np.ones((3, 3), bool))
    lab, n = label(edge, structure=np.ones((3, 3), int))
    out = []
    for k in range(1, n + 1):
        cells = np.argwhere(lab == k)
        if len(cells) < min_cells:
            continue
        c = cells.mean(0)
        g = cells[np.argmin(((cells - c) ** 2).sum(1))]
        out.append({"cells": cells, "size": len(cells), "goal": (int(g[0]), int(g[1]))})
    return out
