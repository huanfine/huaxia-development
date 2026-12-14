# 开发包完整性验收
根 `MANIFEST.json` 对除自身与 Git 元数据外的全部物理文件登记SHA256和字节长度；README与START是入口，正式任务唯一来源TASK_QUEUE。保留真实路径的视觉参考、现行契约、历史资料及必要校验；不包含被退回的审阅稿、历史版本副本或候选运行包。

1. 校验全部清单文件的长度及SHA256，检查Markdown本地链接、页面注册表/路由、资产与资源索引、任务引用及依赖DAG。
2. 核对参考文件、必要历史地理参考和正式白名单；所有未审批内容不得进入运行资源。公共组件语义映射和安全区与资产状态分别验证。
3. 执行现存历史地理、社会约束、入局与合成生命周期验证脚本。静态/合成PASS只证明对应文件或测试不变量，不证明正式历史审查、游戏源代码、真机、美术许可或任务签收。

## 只读检查清单（从已核验的 Git 检出目录或解包根目录执行）
以下为当前全部24项无外部执行证据输入的静态/合成检查。记录实际设计提交或适用归档哈希、执行环境、每项退出码及输出；只执行子集不得称全包 PASS。Python 3 环境须具备 Pillow、Shapely、pyproj（现代地理研究检查需要）；依赖缺失记为未执行，不降级为通过。逐条记录退出码和输出。VALIDATE_VERTICAL_SLICE 与 VALIDATE_HISTORICAL_BINDINGS 的候选用例覆盖检查不执行对应行为场景，不能计为运行联测通过。

```sh
python3 -B 08-QA/VALIDATE_ASSET_INDEXES.py
python3 -B 08-QA/VALIDATE_CURRENT_MAP_ASSETS.py
python3 -B 08-QA/VALIDATE_LIFETIME_FAMILY_FIXTURE.py
python3 -B 08-QA/VALIDATE_MINIMAL_LIFE_FIXTURE.py
python3 -B 08-QA/VALIDATE_PACKAGE.py
python3 -B 08-QA/VALIDATE_UI_COMPONENTS.py
python3 -B 08-QA/VALIDATE_VERTICAL_SLICE.py
python3 -B 08-QA/VERIFY_RESOURCE_SYNC.py
python3 -B 10-AGENT-OPERATIONS/VALIDATE_COMMAND.py
python3 -B 10-AGENT-OPERATIONS/VALIDATE_DISPATCH_INTEGRATION.py
python3 -B 10-AGENT-OPERATIONS/VALIDATE_OPS_PREFLIGHT.py
python3 -B 10-AGENT-OPERATIONS/VALIDATE_PROPOSALS.py
python3 -B 09-REFERENCES/SIMULATION_KNOWLEDGE_CONSTRAINTS/VALIDATE_HISTORICAL_BINDINGS.py
python3 -B 09-REFERENCES/SIMULATION_KNOWLEDGE_CONSTRAINTS/VALIDATE_SOCIAL_CONSTRAINTS.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_FIVE_CITY_CONNECTIVITY.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_FOUR_REGIONS_INDEX.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_GEO_FOUNDATION.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_HISTORICAL_SAMPLE.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_KEY_FIVE_CITIES.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_LAST_FOUR_REGIONS_INDEX.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_QING_JING_YANG_YI_INDEX.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_SEATS_AND_CHRONOLOGY.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/VALIDATE_TOP_LEVEL_INDEX.py
python3 -B 09-REFERENCES/HISTORICAL_MAP/GEO_PROTOTYPE_ROUND10/validate_map_prototype.py
```

`VERIFY_EXTERNAL_TASK_EVENTS.py` 的正式事件核验需实际外部事件及制品证据，不能用空记录模拟签收。现有 `VALIDATE_DISPATCH_INTEGRATION.py` 内含该验证器的 `--self-test` 合成回归（临时文件及虚构哈希，仅验证门禁逻辑，非真实任务事件、签收或运行验收），仍为原24项中的一项。`REBUILD_MANIFEST.py` 及地图构建工具会写文件，不属于只读验收；接包先核验实际 Git 提交或适用发布归档哈希及原清单；受控修改后按 README 的 `--allow-change` 逐一声明实际变更路径。重建与只读校验采用同一文件范围；重建先执行既有资源同步校验，不自动刷新资源索引哈希，全部检查成功后原子替换清单。未声明变更或资源校验失败时停止并保留原清单；路径声明不代表审批，不得用重建掩盖输入损坏或未授权资产。历史研究校验不代替史实及许可审查；静态/合成校验不代替业务、真机和真人测试。
