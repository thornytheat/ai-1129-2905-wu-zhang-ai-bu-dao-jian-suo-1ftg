from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class RouteCard:
    identifier: str
    name: str
    meters: int
    peak: float
    effort: float
    grade: float
    place: int
    min_width: int

    def display(self):
        return f'最窄 {self.min_width} 厘米 · 最大纵坡 {self.peak:g}% · 体力分 {self.effort:g}'

def valid_labels(raw):
    if not isinstance(raw, dict):
        raise ValueError('人工相关性应为映射')
    labels = {}
    for uid, grade in raw.items():
        if not isinstance(uid,str) or type(grade) not in (int,float) or not isfinite(grade) or not 0 <= grade <= 3:
            raise ValueError('人工相关性超出 0–3')
        labels[uid] = grade
    return labels
