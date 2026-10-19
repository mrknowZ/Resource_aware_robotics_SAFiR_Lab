"""Display-only mesh over observed cells; does not modify costs or fill holes."""
import numpy as np


RAINBOW = np.array([[.10,.20,.90],[.05,.75,.95],[.15,.85,.25],[.98,.88,.10],[.95,.15,.05]])


def height_colour(h, lo, hi):
    """Blue (low) -> cyan -> green -> yellow -> red (high), like a height-coloured LiDAR cloud."""
    t = float(np.clip((h-lo)/max(hi-lo,1e-6),0,1))*(len(RAINBOW)-1)
    i = min(int(t),len(RAINBOW)-2); f = t-i
    return [*(RAINBOW[i]+f*(RAINBOW[i+1]-RAINBOW[i])),1.]


def surface_mesh(grid, slope_limit=20.0, edge_limit=.2, colour='slope', subdiv=1):
    """colour='slope': green -> amber by slope, hazard cells red. colour='height': rainbow by height over the
    2-98 % range of the observed cells (hazards then show only in the hazard layers).
    subdiv=k draws each measured cell as k x k quads blended bilinearly between its four corner heights and colours:
    display smoothing only, same cells, no holes filled, costs untouched."""
    z, cost = grid['elevation'], grid['cost']
    seen = z[(cost >= 0) & np.isfinite(z)]
    lo, hi = (np.percentile(seen,2), np.percentile(seen,98)) if seen.size else (0., 1.)
    vertices, colors = [], []
    # Each measured cell owns its footprint. Average shared corner heights only
    # among supported cells on the same side of hazard/height discontinuities.
    for y, x in zip(*np.where((cost >= 0) & np.isfinite(z))):
        corners = []
        for dy, dx in ((0,0),(0,1),(1,1),(1,0)):
            cy, cx = y+dy, x+dx
            neighbors = [(yy,xx) for yy in (cy-1,cy) for xx in (cx-1,cx)
                         if 0 <= yy < z.shape[0] and 0 <= xx < z.shape[1]
                         and cost[yy,xx] >= 0 and np.isfinite(z[yy,xx])
                         and (cost[yy,xx] == 100) == (cost[y,x] == 100)
                         and abs(z[yy,xx]-z[y,x]) <= edge_limit]
            height = float(np.mean([z[yy,xx] for yy,xx in neighbors]))
            slope = float(np.mean([grid['slope_deg'][yy,xx] for yy,xx in neighbors]))
            t = np.clip(slope/slope_limit,0,1)
            # Calm green -> amber; actual hazard classifications remain red.
            rgba = (height_colour(height,lo,hi) if colour == 'height' else
                    [.90,.12,.08,1.] if cost[y,x] == 100 else
                    [.15+.80*t,.65-.15*t,.48-.38*t,1.])
            corners.append(([grid['origin'][0]+cx*grid['resolution'],
                             grid['origin'][1]+cy*grid['resolution'],height],rgba))
        for i in range(4):
            vertices.append(corners[i][0]); colors.append(corners[i][1])
    P = np.asarray(vertices,float).reshape(-1,4,3); C = np.asarray(colors,float).reshape(-1,4,4)
    k = max(1,int(subdiv))
    t = np.linspace(0,1,k+1); u, v = np.meshgrid(t,t)                # u along x, v along y
    w = np.stack([(1-u)*(1-v), u*(1-v), u*v, (1-u)*v], -1)           # corner order (0,0),(0,1),(1,1),(1,0)
    gp = np.einsum('abq,nqd->nabd',w,P); gc = np.einsum('abq,nqd->nabd',w,C)
    a, b = np.meshgrid(np.arange(k),np.arange(k),indexing='ij')
    quad = [(a,b),(a,b+1),(a+1,b+1),(a+1,b)]
    tri = [quad[i] for i in (0,1,2,0,2,3)]                           # two triangles per quad
    ia = np.stack([q[0] for q in tri],-1); ib = np.stack([q[1] for q in tri],-1)
    return gp[:,ia,ib].reshape(-1,3), gc[:,ia,ib].reshape(-1,4)
