from dataclasses import asdict
from .interpret import interpret, search_window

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
    return {
        'summary': f'{ACCESS_LABELS[request.device]}，{request.origin} 至 {request.goal}',
        'metrics': {'净宽下限': request.min_width, '纵坡上限': request.max_grade, '里程上限': request.budget},
        'rows': rows,
        'request': asdict(request),
        "search_window": search_window(request),
    }
