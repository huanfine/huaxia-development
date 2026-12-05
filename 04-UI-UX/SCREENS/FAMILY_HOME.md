# FAMILY_HOME · 宗族首页

**数据域：** CANONICAL_FAMILY  
**进入条件：** BRANCHES, CHRONICLE, FAMILY_NAMING, GENEALOGY, RESIDENCES, RUN_END  
**设计状态：** CURRENT_SPEC；**美术审批：** NOT_VERIFIED

## 页面职责与绑定
展示真实宗族身份、可信 WorldTime、宗族近事和共享聚落投影。数据来自 FamilyState 及合法世界时间源，使用 familyId 与 familyDisplayName；不得以固定示例填充。

## 画面与交互（必需）
- 紧凑顶栏及身份区：宗族名称、世界时间、适用公共品牌元素；避让真实设备安全区。UI_FAMILY_SUMMARY 为成员、资源、名望分别保留清晰的动态概况位置；未批准或未知值不得填零或虚构数值。具体排布仍待母版审查。
- 主画面：共享乡里生活空间，含真实绑定的本族成员及其他居民；地面与屋顶主导的高机位方向、空间装配按 SCENE_ASSEMBLY_CONTRACT.md。不画独占宗祠、姓氏横匾、固定合影或经营面板。
- 近事：真实世界演化及已确认结算事实。无近事展示简短空态；待结算不显示到账。
- 四项只读导航：族谱、支系、居地、纪事；居地提供现行合法地图访问路径，入口含义须可辨识。首页新增直达地图的快捷路由仍待 D-ENTRY-01，不由美术稿自行增设。
- 独立入局主操作 ENTER_LIFE -> RUN_ENTRY_CHOICE；不绕过随机名单或指定权益。

## 异常及未就绪状态
世界时间不可用显示“同步中”；依赖可信时间的操作阻断。通用 loading/success/empty/invalid/failure 及恢复行为见 ROUTE_AND_STATE_CONTRACT.md。未知值不显示为零，不虚构居民、任务、年份、资源或收益。

## 已定展示方向与待定数据规则
家族成员、资源与名望的概况展示属于既定产品方向；布局候选按身份区分别保留相应动态信息位置，不编造正式统计字段、数值或默认值。具体统计口径、资源类别、名望计算、公共排行/赛季入口、家族支持及额外恢复快捷入口按 D-FAMILY-01、D-SEASON-01、D-ENTRY-01 与现有待决登记；未经批准不得新增经营控件、快捷路由或奖励。回归信息与浏览游标仅隔离测试，不将模拟未来写入真实近事。

## 美术与验收
使用 VISUAL_SYSTEM.md 及 UI_COMPONENT_CONTRACT.json 的共享组件与 FAMILY_HOME 布局候选。当前为首张代表页；已选视觉方向恢复、参考源和批准范围依 productionControls 检查。候选不等于母版批准。核对合法数据与导航、真实时间同步、近事空态、跨页组件和共享场景；不得把参考中的示例数据或旧功能写入正式玩法。
