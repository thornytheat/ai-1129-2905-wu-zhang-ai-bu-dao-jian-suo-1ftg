"""按业务依赖顺序执行本工程各子包。"""
from .presentation import display_stage, seal
from .scenarios import select
from .access_profile.service import run as access_profile
from .trail_versions.service import run as trail_versions
from .path_connectivity.service import run as path_connectivity
from .barrier_screen.service import run as barrier_screen
from .gradient_rank.service import run as gradient_rank
from .route_explanations.service import run as route_explanations

NAME = '无障碍步道检索'
STAGES = (
    ('access_profile', '通行需求', access_profile),
    ('trail_versions', '路况版本', trail_versions),
    ('path_connectivity', '步道连通', path_connectivity),
    ('barrier_screen', '障碍筛查', barrier_screen),
    ('gradient_rank', '路线排序', gradient_rank),
    ('route_explanations', '通行说明', route_explanations),
)


def replay(identifier: str) -> dict:
    case = select(identifier)
    outputs = {}
    public = []
    for key, label, operate in STAGES:
        calculated = operate(case, outputs)
        public.append(display_stage(key, label, calculated))
        outputs[key] = calculated
    query = case['query']
    result = {'project': NAME, 'scenario': {'id': identifier, 'label': query['label']},
              'stages': public}
    result['digest'] = seal(result)
    return result
