from .enumerate_paths import search, distance_headroom

def run(case, previous):
    request = previous['access_profile']['request']
    surveys = previous['trail_versions']['surveys']
    routes = search(surveys, request['origin'], request['goal'], request['budget'])
    payload = [route.record() for route in routes]
    rows = []
    for route in payload:
        rows.append({'id':route['id'], 'title':' → '.join(route['nodes']),
                     'detail':f"{len(route['links'])} 段连续路段", 'value':route['meters']})
    return {
        'summary': '按方向与距离搜索候选，尚未检查现场障碍',
        'metrics': {'候选路径':len(payload),'最短候选':payload[0]['meters'] if payload else '无'},
        'rows': rows,
        'paths': payload,
        "remaining_budget": distance_headroom(routes, request["budget"]),
    }
