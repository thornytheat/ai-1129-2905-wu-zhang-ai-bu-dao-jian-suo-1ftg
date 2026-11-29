from dataclasses import asdict
from .asof import snapshot, gate_map

def run(case, previous):
    stamp = previous['access_profile']['request']['when']
    selected, decisions = snapshot(case['surveys'], stamp)
    rows = [
        {'id': item.uid, 'title': f'{item.start} → {item.end}',
         'detail': f'{item.surface} · 第 {item.edition} 版', 'value': item.width}
        for item in selected
    ]
    rows.extend({'id': label,'title': label,'detail': '时间线异常','value': count}
                for label, count in sorted(decisions.items()) if count)
    return {
        'summary': f'可用 {len(selected)} 段测绘，净宽以厘米计',
        'metrics': {'可见路段': len(selected), '未来版本': decisions['未来版本'], '同版冲突': decisions['同版冲突'], '异常测绘': decisions['无效测绘']},
        'rows': rows,
        'surveys': [asdict(item) for item in selected],
        "inventory": gate_map(selected),
    }
