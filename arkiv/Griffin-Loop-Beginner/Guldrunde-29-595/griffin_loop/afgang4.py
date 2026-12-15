"""Fixed movement alternatives from 04. Select only on a stable on-screen pair."""
from math import dist

# Compass-up positions observed after a completed 04. Distances are in map
# pixels, never extrapolate from a marker pinned to the edge of the map.
def variant(a,b):
    if not a or not b or a["edge"] or b["edge"]:
        return None
    if dist(a["p"],b["p"])>4 or abs(a["h"]-b["h"])>2.9:
        return None
    x,y = b["p"]
    if not (64<=x<=115 and -23<=y<=15 and -2.55<=b["h"]<=8.44):
        return None
    if x<90:
        return "kort-bue" if y < -7 else "kort"
    if y < -10:
        return "midt-bue"
    return "lang" if x>=104 else "midt"
