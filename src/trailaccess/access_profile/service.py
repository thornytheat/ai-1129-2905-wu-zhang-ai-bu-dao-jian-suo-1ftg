from dataclasses import asdict
from .interpret import interpret, search_window
from ..itinerary.contracts import local_time

ACCESS_LABELS = {'manual': '手动轮椅', 'power': '电动轮椅', 'stroller': '婴儿车'}

def run(case, previous):
    request = interpret(case['query'])
    fields = (
        ('width', '可通行净宽', '厘米', request.min_width),
        ('grade', '最大纵坡', '%', request.max_grade),
        ('budget', '可接受距离', '米', request.budget),
        ('surface', '接受的路面', '分类型', '、'.join(request.surface)),
        ('shelter', '沿途至少一处遮蔽段', '硬约束', '需要' if request.must_have_shelter else '不限'),
    )
    rows = [{'id': key, 'title': title, 'detail': unit, 'value': value}
            for key, title, unit, value in fields]
    rows.append({'id': 'depart', 'title': '约定出发时刻', 'detail': '本地时刻',
                 'value': local_time(request.depart, request.offset_minutes)})
    if request.latest_arrival is not None:
        rows.append({'id': 'latest_arrival', 'title': '最晚到达时刻', 'detail': '本地时刻',
                     'value': local_time(request.latest_arrival, request.offset_minutes)})
    rows.append({'id': 'max_wait', 'title': '全程等候上限', 'detail': '秒',
                 'value': request.max_wait_seconds})
    rows.append({'id': 'pace', 'title': '默认步速', 'detail': '米/分钟',
                 'value': request.pace_m_per_min})
    metrics = {'净宽下限': request.min_width, '纵坡上限': request.max_grade,
               '里程上限': request.budget, '等候上限秒': request.max_wait_seconds}
    return {
        'summary': f'{ACCESS_LABELS[request.device]}，{request.origin} 至 {request.goal}',
        'metrics': metrics,
        'rows': rows,
        'request': asdict(request),
        "search_window": search_window(request),
    }
