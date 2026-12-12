# 漂识 · 海岸漂流调查标签编号查寻

海岸垃圾漂移调查标签、坐标观测和勘正链经在线校验后生成携带区域水位、勘正版与签发依据的查寻凭证。主要处理序列缺口或坐标更正时主动停发确认，废弃标签不会继续作为在线可追踪结果。

## 启动和演示

```sh
python3 -m app demo
python3 -m app seed
python3 -m app commands --role operator
python3 -m app call locate-drift-tag --role viewer --body '{"lookup":"lookup-9","coast":"west-reef","prefix":"drip6","near_x":2,"near_y":3,"day":4,"radius":5}'
python3 -m unittest -q
```

Docker 启动使用 `docker compose up -d --build --wait`。Gateway 监听 `http://127.0.0.1:19829`，可用 `GET /health` 探测。`SERVICE_PORT` 可覆盖端口，`SERVICE_DATABASE` 可覆盖本地 SQLite 路径。`./data/service.sqlite3` 为默认本地文件。结束时运行 `docker compose down`；仅需清除本地状态时追加 `-v`。

HTTP 先 `POST /session` 取得短期令牌，然后将 JSON 发送给 `POST /commands/<命令>`。角色和本地演示口令对应 `admin/admin-demo`、`operator/operator-demo`、`viewer/viewer-demo`。详细 HTTP 协议见 [接口说明](docs/http.md)，通用配置见 [.env.example](.env.example)。

## 业务操作

- 三角色均可用 `coast-record`、`sector-grid`、`area-roster`、`regional-quota`、`containing-grids`、`tag-record`、`coast-inventory`、`batch-catalog`、`visible-physical-patterns`、`tag-materials`、`sighting-record`、`surveyor-log`、`coastal-sequence`、`survey-daily`、`marker-timeline`、`correction-record`、`correction-chain`、`lookup-record`、`lookup-log`、`reconfirmed-regions`、`locate-drift-tag`。
- 操作员和管理员可用 `survey-blocks`、`packwide-coast`、`issue-tag`、`scrapped-markers`、`register-by-material`、`file-sighting`、`weak-sightings`、`coastal-frontier`、`corrected-tags`、`current-corrections`、`reverted-coast-points`、`prefix-summaries`、`position-rechecks`。
- 管理员专用 `survey-coast`、`suspend-survey`、`scrap-tag`、`adjust-sighting`、`location-shifts`、`undo-adjustment`、`certify-lookup`、`observation-receipts`。

[值班交接](docs/shift.md)列出工作流、业务规则和故障分支。实例数据放在 `fixtures/day.json`，业务处理位于 `domain/`，`runtime/` 提供本地 HTTP、授权、审计与 SQLite WAL，`tests/` 包含回归测试。

## 运行环境

使用 Python 3.11.2 标准库及 SQLite WAL。Compose 启动 API、Gateway、Worker、存储健康检查和审计五个服务，共用名为 `state` 的持久化卷。自带 `unittest` 测试套件，也可用环境已有的 `pytest -q` 执行。许可见 [MIT LICENSE](LICENSE)。
