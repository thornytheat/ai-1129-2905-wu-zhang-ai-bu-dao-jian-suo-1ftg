from math import fsum
from .contracts import TravelCost, RankedPath

def cost(path, surveys, request):
    demand = request['min_width']
    effort_parts = []
    tighter_parts = []
    angles = []
    for link in path['links']:
        grade, meters = link['grade'], link['meters']
        multiplier = 1.4 if grade > 0 else 0.85
        effort_parts.append(meters * abs(grade) ** 2 * multiplier / 100)
        margin = max(0, surveys[link['id']]['width']-demand)
        tighter_parts.append(meters / (10 + margin))
        angles.append(abs(grade))
    return TravelCost(path['id'], path['meters'], fsum(effort_parts), fsum(tighter_parts), max(angles, default=0))

def competition(costs, measure):
    ranked = sorted(costs, key=lambda item: (measure(item), item.route))
    ranks = {}
    previous = None
    position = 0
    for index, entry in enumerate(ranked, 1):
        value = measure(entry)
        if value != previous:
            position = index
        ranks[entry.route] = position
        previous = value
    return ranks

def rank(costs):
    if len({item.route for item in costs}) != len(costs):
        raise ValueError('候选路径标识重复')
    channels = [competition(costs, fun) for fun in (lambda x:x.distance,lambda x:x.effort,lambda x:x.pinch)]
    result = []
    for item in costs:
        places = tuple(channel[item.route] for channel in channels)
        combined = fsum(weight / (8 + place) for weight, place in zip((0.34,0.48,0.18),places))
        result.append(RankedPath(item,combined,places))
    return sorted(result, key=lambda row:(-row.score,row.cost.peak,row.cost.route))

def baseline_gap(costs, ranked):
    if not costs or not ranked:
        return None
    baseline = min(costs, key=lambda row: (row.distance, row.route))
    winner = ranked[0].cost
    return {
        'shortest': baseline.route,
        'recommended': winner.route,
        'distance_delta': winner.distance - baseline.distance,
        'effort_delta': winner.effort - baseline.effort,
        'width_burden_delta': winner.pinch - baseline.pinch,
    }
