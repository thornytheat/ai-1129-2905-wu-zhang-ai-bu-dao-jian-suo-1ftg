from collections import defaultdict
from heapq import heappush, heappop
from .contracts import directed, Walk

def shortest_remaining(graph, goal):
    inverse = defaultdict(list)
    for outgoing in graph.values():
        for edge in outgoing:
            inverse[edge.stop].append(edge)
    bounds = {goal: 0}
    queue = [(0, goal)]
    while queue:
        distance, node = heappop(queue)
        if distance != bounds[node]:
            continue
        for inbound in inverse[node]:
            proposal = distance + inbound.meters
            if proposal < bounds.get(inbound.start, float('inf')):
                bounds[inbound.start] = proposal
                heappush(queue, (proposal, inbound.start))
    return bounds

def search(surveys, start, goal, budget, max_hops=9):
    graph = defaultdict(list)
    for survey in surveys:
        for link in directed(survey):
            graph[link.start].append(link)
    bounds = shortest_remaining(graph, goal)
    pending = [Walk((), (start,), 0)]
    routes = []
    while pending:
        walk = pending.pop()
        here = walk.nodes[-1]
        if here == goal:
            routes.append(walk)
            continue
        if len(walk.links) >= max_hops:
            continue
        for link in graph[here]:
            proposed = walk.distance + link.meters
            if link.stop in walk.nodes or proposed + bounds.get(link.stop, float('inf')) > budget:
                continue
            pending.append(Walk(walk.links + (link,), walk.nodes + (link.stop,), proposed))
    return sorted(routes, key=lambda route: (route.distance, route.identifier))

def distance_headroom(routes, budget):
    if not routes:
        return None
    shortest = routes[0].distance
    return budget - shortest
