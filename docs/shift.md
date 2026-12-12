# 漂识 · 海岸漂流调查标签编号查寻值班交接

上游提供海岸垃圾漂移调查标签、坐标观测和勘正链，下游采用携带区域水位、勘正版与签发依据的查寻凭证。

序列缺口或坐标更正时主动停发确认，废弃标签不会继续作为在线可追踪结果。在线计算依据为同前缀召回、区域连续序列检查、时效与坐标距离排序。

## 模块和业务规则

- 海岸扇区版本。区域使用局部栅格坐标与有效测绘版。观察点必须落在本区域范围，停查之后不可再补观察。
- 漂流标物签和材质。调研标物因磨损可暂停；同海岸标物配批号、标记手法和材质。
- 区域观察与水位。按区域序列号接收调查记录，区域水位只由连续序号推进；各标签记录最接近可信位置。
- 观察位置更正链。更正保留原始坐标及读入队列，与当前原始观测版做 CAS；回退同步生成下一版。
- 带区域缺口的编号查询。近似编号召回后依位置和时效排序；水位连续前展示降级而无权出具确认书。定位票跟踪更正链和区域版。

## 使用演示记录走完整班次

1. `locate-drift-tag`（viewer）提交 `{"lookup": "lookup-9", "coast": "west-reef", "prefix": "drip6", "near_x": 2, "near_y": 3, "day": 4, "radius": 5}`。响应状态 200，核对 `{"reason": "located", "through": 1}`。
2. `certify-lookup`（admin）提交 `{"lookup": "lookup-9", "coast": "west-reef", "prefix": "drip6", "near_x": 2, "near_y": 3, "day": 4, "radius": 5}`。响应状态 200，核对 `{"lookup": "lookup-9"}`。
3. `adjust-sighting`（admin）提交 `{"correction": "am-corr", "sighting": "note1", "old_revision": 1, "x": 5, "y": 3, "reason": "wind pushed buoy along raster"}`。响应状态 200，核对 `{"old_revision": 1}`。
4. `file-sighting`（operator）提交 `{"sighting": "ahead", "tag": "drip69", "coast": "west-reef", "sequence": 3, "day": 4, "x": 1, "y": 3, "certainty": 75, "surveyor": "Isla"}`。响应状态 200，核对 `{"sequence": 3}`。
5. `locate-drift-tag`（viewer）提交 `{"lookup": "lookup-9", "coast": "west-reef", "prefix": "drip6", "near_x": 2, "near_y": 3, "day": 4, "radius": 5}`。响应状态 200，核对 `{"reason": "sequence_gap"}`。
6. `certify-lookup`（admin）提交 `{"lookup": "repeat", "coast": "west-reef", "prefix": "drip6", "near_x": 2, "near_y": 3, "day": 4, "radius": 5}`。响应状态 409，核对 `{"error": "uncertain_drift"}`。
