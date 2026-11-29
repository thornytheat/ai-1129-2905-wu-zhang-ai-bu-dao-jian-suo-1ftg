from dataclasses import dataclass

@dataclass(frozen=True)
class Link:
    start: str
    stop: str
    survey_id: str
    meters: int
    ascending: float

@dataclass(frozen=True)
class Walk:
    links: tuple[Link, ...]
    nodes: tuple[str, ...]
    distance: int

    @property
    def identifier(self):
        return '/'.join(link.survey_id for link in self.links)

    def record(self):
        return {'id':self.identifier, 'nodes':list(self.nodes), 'meters':self.distance,
                'links':[{'id':link.survey_id,'grade':link.ascending,'meters':link.meters} for link in self.links]}

def directed(survey):
    forward = Link(survey['start'], survey['end'], survey['uid'], survey['meters'], survey['grade'])
    if survey['bidirectional']:
        backward = Link(forward.stop, forward.start, forward.survey_id, forward.meters, -forward.ascending)
        return forward, backward
    return (forward,)
