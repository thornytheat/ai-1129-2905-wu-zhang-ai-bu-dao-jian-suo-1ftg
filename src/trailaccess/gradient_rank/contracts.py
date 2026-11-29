from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class TravelCost:
    route: str
    distance: int
    effort: float
    pinch: float
    peak: float

    def __post_init__(self):
        dimensions = (self.distance, self.effort, self.pinch, self.peak)
        if any(not isfinite(x) or x < 0 for x in dimensions):
            raise ValueError('排行特征含非法值')

@dataclass(frozen=True)
class RankedPath:
    cost: TravelCost
    score: float
    distances: tuple[int, int, int]

    def evidence(self):
        return {'id':self.cost.route,'effort':self.cost.effort, 'pinch':self.cost.pinch,
                'peak':self.cost.peak,'meters':self.cost.distance,
                'score':self.score,'rank_channels':list(self.distances)}
