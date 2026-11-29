# 无障碍步道检索

给景区无障碍热线坐席复核坡度、障碍版本和可达路径检索。随包数据为模拟业务记录，可用不同场景对照候选与规则判定。

带时刻的行程会按约定出发时刻逐段排出进入、离开时刻：早到岔口若遇封闭，只在有遮蔽的节点等候，全程等候不超过约定上限；超过最晚到达的行程不推荐。公告只在发布后影响回放，改到更晚的出发时刻会按新时点重算可走路线。坐席可据此在到达余量与可再等时长之间取舍，走不通时直接看到卡在哪一段、哪个岔口。

## 启动与复核

```sh
docker compose up -d --build --wait
```

打开 <http://localhost:18204>，选择业务场景并执行。可按左侧模块还原候选，点击条目查看判定依据，或下载 CSV。数据字段与算法见 [规格](docs/SPEC.md)，测试覆盖见 [边界登记](docs/DEPTH.md)。

带时刻的场景：`timed_wait`（遮蔽等候）、`timed_uncovered`（无遮蔽岔口不能候着等开放）、`timed_late_arrival`（到达余量取舍）、`timed_announcement`（公告更新后重算）与 `timed_before_notice`（公告发布前回放）。

```sh
docker compose exec -T app python -m trailaccess.cli scenarios
docker compose exec -T app python -m trailaccess.cli replay baseline
docker compose exec -T app python -m trailaccess.cli replay exception --format csv
docker compose exec -T app python -m pytest -q
docker compose down --remove-orphans
```

`GET /api/scenarios` 列出场景，`GET /api/replay/{id}` 返回各阶段结果与摘要校验值，`GET /api/evidence/{id}` 导出证据，`/docs` 提供接口说明。工作台只读取本地业务数据，回放不改写源记录。
