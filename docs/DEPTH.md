# 无障碍步道检索

- 领域：AI/ML - 搜索与推荐
- 规模：小型
- 使用者与场景：公园出入口值班员按轮椅、婴儿车和步行辅助器的通行上限核对施工和实时封闭，比较可绕行的路线。

## 功能模块

| 模块 | 使用者动作 | 入口 | 核心文件 | 测试 |
|---|---|---|---|---|
| M1 出行条件 | 校验辅助器具的通行条件与查路时点 | `trailaccess.access_profile.run` | `src/trailaccess/access_profile/service.py` `src/trailaccess/access_profile/contracts.py` `src/trailaccess/access_profile/interpret.py` | `tests/test_access_profile.py` |
| M2 路段测绘快照 | 恢复值班时点可见的最近测绘记录 | `trailaccess.trail_versions.run` | `src/trailaccess/trail_versions/service.py` `src/trailaccess/trail_versions/contracts.py` `src/trailaccess/trail_versions/asof.py` | `tests/test_trail_versions.py` |
| M3 定向路网召回 | 检查方向后检索距离上限内的无环路径 | `trailaccess.path_connectivity.run` | `src/trailaccess/path_connectivity/service.py` `src/trailaccess/path_connectivity/contracts.py` `src/trailaccess/path_connectivity/enumerate_paths.py` | `tests/test_path_connectivity.py` |
| M4 障碍与封闭筛选 | 识别公告、积水、连续坡度和路面引起的拒绝 | `trailaccess.barrier_screen.run` | `src/trailaccess/barrier_screen/service.py` `src/trailaccess/barrier_screen/contracts.py` `src/trailaccess/barrier_screen/inspect.py` | `tests/test_barrier_screen.py` |
| M5 体力与绕行排行 | 按坡段负担和宽度余量融合名次 | `trailaccess.gradient_rank.run` | `src/trailaccess/gradient_rank/service.py` `src/trailaccess/gradient_rank/contracts.py` `src/trailaccess/gradient_rank/fusion.py` | `tests/test_gradient_rank.py` |
| M6 路线建议与评分评审 | 复核推荐证据、零结果和人工标注 | `trailaccess.route_explanations.run` | `src/trailaccess/route_explanations/service.py` `src/trailaccess/route_explanations/contracts.py` `src/trailaccess/route_explanations/assess.py` | `tests/test_route_explanations.py` |

## 陷阱登记

| TRAP | 现象 | 简化实现的错误 | 处理方式 | 处理位置 | 测试 |
|---|---|---|---|---|---|
| TRAP-42 | 高风险测绘晚于查路时间发布 | 历史复盘使用新净宽 | 分别切有效时点和发布时点 | `src/trailaccess/trail_versions/asof.py` | `tests/test_trail_versions.py::test_future_survey_does_not_change_rank_snapshot` |
| TRAP-23 | 围挡公告终点精确到秒 | 施工期结束后仍拒绝 | 按半开区间处理 | `src/trailaccess/barrier_screen/inspect.py` | `tests/test_barrier_screen.py::test_notice_at_exact_end` |
| TRAP-43 | 人工标注无正例 | NDCG 分母为零 | 返回未定义状态与原因 | `src/trailaccess/route_explanations/assess.py` | `tests/test_route_explanations.py::test_no_positive_is_undefined` |
| TRAP-50 | 体力与距离量纲不同 | 大数量级淹没其他信号 | 平局同名次并独立融合 | `src/trailaccess/gradient_rank/fusion.py` | `tests/test_gradient_rank.py::test_scale_invariant_blend` |
| TRAP-53 | 查路时批量导入异地测绘 | 无关联通分区改变当前路线 | 每单独立裁剪和排序 | `src/trailaccess/path_connectivity/enumerate_paths.py` | `tests/test_path_connectivity.py::test_input_sequence_invariant` |

## 对账与不变量

每个场景按同一顺序执行模块。涉及时点或授权的限制优先执行。测试逐项核对返回证据、拒绝原因、稳定排序和平局。
