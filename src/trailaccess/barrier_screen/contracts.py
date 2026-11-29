from dataclasses import dataclass
from ..access_profile.contracts import instant

@dataclass(frozen=True)
class Closure:
    survey: str
    issued: str
    begins: str
    ends: str
    reason: str

    @classmethod
    def from_record(cls, row):
        begin = instant(row['from'])
        until = instant(row['until'])
        if until <= begin:
            raise ValueError('封闭区间必须为正')
        return cls(row['edge'], instant(row['issued']), begin, until, row['reason'])

    def applies(self, time):
        return self.issued <= time and self.begins <= time < self.ends

@dataclass(frozen=True)
class Barrier:
    code: str
    edge: str
    detail: str

    @property
    def display(self):
        return f'{self.edge} {self.detail}'
