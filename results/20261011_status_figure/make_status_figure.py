"""One-page project status figure in plain words (numbers from results/20261011_prior_map_cross_day/RESULTS.md,
ROUTE_LEVEL_resnet18.md and results/20261011_planner_cross_day/RESULTS.md)."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# error as % of "just guess the average" (lower = better); from RESULTS.md RMSE values
data = {'Vibration\n(up-down shaking)': [100, 73, 91, 87, 89], 'Rocking\n(side/front tilting)': [100, 43, 49, 51, 49], 'Battery use\n(energy)': [100, 83, 93, 97, 98]}
names = ['Just guess the average', 'Only know the ground type', 'ResNet18 (paper model)', 'DINOv2', 'DINOv3']
cols = ['#bdbdbd', '#4a4a4a', '#1f77b4', '#2ca02c', '#9467bd']

fig = plt.figure(figsize=(16, 10.5), facecolor='white')
fig.suptitle('Drone terrain project — where we are (11 Oct 2026, deadline 23 Oct)', fontsize=20, weight='bold', y=0.985)

ax = fig.add_axes([0.07, 0.6, 0.41, 0.31])
x = range(len(data)); w = 0.16
for i, (n, c) in enumerate(zip(names, cols)):
    vals = [v[i] for v in data.values()]
    b = ax.bar([k + (i - 2) * w for k in x], vals, w, color=c, label=n)
    for r, v in zip(b, vals):
        ax.text(r.get_x() + r.get_width() / 2, v + 1.5, f'{v}', ha='center', fontsize=8)
ax.set_xticks(list(x)); ax.set_xticklabels(list(data), fontsize=11)
ax.set_ylabel('Mistakes (% of just guessing)\nLOWER IS BETTER', fontsize=11); ax.set_ylim(0, 112)
ax.set_title('1. Does the model work?  Drone photo → how the robot will feel the ground\n(map from 7 Oct, tested on drives of 26 Sep and 4 Oct)', fontsize=12, loc='left')
ax.legend(fontsize=9.5, loc='upper center', bbox_to_anchor=(0.5, -0.13), ncol=3, frameon=False); ax.spines[['top', 'right']].set_visible(False)

def box(x, y, w, h, title, lines, color):
    a = fig.add_axes([x, y, w, h]); a.axis('off')
    a.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle='round,pad=0.01,rounding_size=0.03', fc=color, ec='#555', lw=1, transform=a.transAxes))
    a.text(0.03, 0.93, title, fontsize=13, weight='bold', va='top', transform=a.transAxes)
    a.text(0.03, 0.78, '\n'.join(lines), fontsize=11, va='top', transform=a.transAxes, linespacing=1.55)

box(0.52, 0.53, 0.45, 0.38, '2. Answer: YES, partly', [
    '✔ The model WORKS: it is clearly better than guessing.',
    '✔ It knows the TYPE of ground: road vs grass vs gravel.',
    '✘ It does NOT see small differences on the SAME ground',
    '   (one piece of road vs another piece of road).',
    '   Simply knowing the ground type is still as good or better.',
    '',
    'Best model: no clear winner — all three are close.',
    '   DINOv2 is slightly best for vibration, ResNet18 for battery.',
    '   Recommendation: report DINOv2 + ResNet18 side by side.'], '#eef6ee')

# route predictions traffic lights
a = fig.add_axes([0.05, 0.06, 0.43, 0.40]); a.axis('off'); a.set_xlim(0, 1); a.set_ylim(0, 1)
a.set_autoscale_on(False); a.text(0, 1.0, '3. Planning a route BEFORE driving it', fontsize=13, weight='bold', va='top')
rows = [('#2ca02c', 'Travel time', '1 % error — works very well'),
        ('#ffbf00', 'Vibration along the route', 'better than guessing, not better than ground type'),
        ('#ffbf00', 'Battery use', '30 % error (17 % if we calibrate on the first 20 m of each day)'),
        ('#d62728', 'Smarter route = less vibration?', 'not shown yet: no route had a real choice of ground'),
        ('#2ca02c', 'Data quality checks', 'camera height found (45 cm), clocks OK, LiDAR fixed')]
for k, (c, t, d) in enumerate(rows):
    y = 0.84 - k * 0.17
    a.scatter([0.03], [y], s=500, color=c, clip_on=False)
    a.text(0.09, y + 0.03, t, fontsize=12, weight='bold', va='center'); a.text(0.09, y - 0.045, d, fontsize=10.5, va='center', color='#333')

box(0.52, 0.06, 0.45, 0.40, '4. Problems → how we fix them', [
    '1  All 3 sessions were on the SAME campus area',
    '     → cannot prove it works at NEW places',
    '     → FIX: 1 field day at a new place (≥ 200 m away)',
    '2  Same spot gives different vibration each time',
    '     → small details are not learnable → report as a finding',
    '3  Battery use changes from day to day',
    '     → calibrate each day + battery % check in the field',
    '4  Planner never had to choose road vs grass',
    '     → FIX: in the field day, drive a route with that choice',
    '',
    'DECIDE BY 15 OCT: field day yes/no.  Tue 13: present.  23 Oct: finish.'], '#fff4e6')
fig.savefig('results/20261011_status_figure/STATUS.png', dpi=120)
