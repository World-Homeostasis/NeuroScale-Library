# 量表定义

[格式 1](../schemas/scale.json) 和 [格式 2](../schemas/scale-v2.json) 分别描述单份 UTF-8 JSON 对象。结构限制查对应 Schema，题号引用、区间、分支等关系在 [build.py](../scripts/build.py) 校验。未知字段或能力拒绝安装。不能写入脚本、外部资源或计算表达式。

## 两种格式的公共字段

以 [demo.json](../examples/demo.json) 为模板。schema_version 是协议号。scale_id 和正整数 version 定位不可变版本。metadata 提供名称、来源、方向，可加缩写、耗时和文字说明。填写语言、许可、作者、参考文献、分类和实际使用的维度。单表上限 512 KiB。items 为 1 至 256 题，每题 id 与 variable 各自唯一，required 必须为 true。

默认题型 single。单选与 multi 多选复用 response_options 或逐题 options。选项由 id、label 和整数 score 组成。when.id 必须指向前面的单选，when.in 是触发选项 ID 列表。side 选左或右，help 写文字提示。count 是从 0 到 maximum 的整数，最大 10000。number 与 timer 默认用 bands 数组计分，min 严格递增，score 为整数。测量题需要 unit，计时用秒。格式 1 的 number 上限从客户端 1.0.0 起严格检查，依赖此行为的定义应声明对应最低版本。

## 格式 2 的可选声明

最低客户端 1.0.0。完整样例见 [paper.json](../examples/paper.json)。下列数组最多 100 项，缺省不启用扩展。

| 位置 | 字段与行为 |
|---|---|
| 根 | aliases 为搜索词数组。constraints 为约束数组，每条 type 仅支持 sum_max，items 为至少两个不同测量题 ID，maximum 为合计上限，message 可选 |
| number、timer | minimum 默认首档下限，不能低于首档。maximum 缺省无上限。integer_only 默认为 false，为 true 时不能同时给 precision。precision 是 0 至 6 的整数，超精度拒绝，不截断 |
| number、timer | scored 默认 true。为 false 时必须给 minimum 并去掉 bands，保留测量值 |
| single | option_groups 至少两组，包含唯一 id、显示 label 及 options 选项 ID 数组。全部选项须恰好出现一次，同时声明 on_group_change 为 clear |
| 任意题 | allowed_omissions 仅用于 allow_incomplete，元素为唯一 reason、显示 label 与值为 missing 的 effect。缺省沿用客户端通用原因 |

本地导入还可使用 1 至 100 份定义组成的数组，整个文件至多 512 KiB，版本键不可重复。目录中每个 URL 始终指向单份定义。批量安装与评估组合互相独立。

## 独立评分表（格式 2，最低应用版本 1.0.2）

在单表顶层声明以下字段，可在导入、订阅和编辑时统一核对结构。每个分部作为单独文件发布。标识、标题和摘要不触发特殊逻辑。

    "rating_form": {"item_count": 3, "scores": [0, 1, 2]}

item_count 必填，等于题数（1 至 256）。仅允许独立单选、正向求和 sum 和完整作答 require_visible，不允许 when。每题选项文字去除首尾空格后须互异，含汉字或英文字母，不能只写数字加“分”。可选 scores 是 2 至 100 个互异整数，每题恰好各有一档，顺序不限。省略时不统一分档。该声明只校验文件内部一致性，不核实来源或专业内容。

分类、提示、检索、文献分别用 disease_category、metadata.warning 和题级 help、aliases、references。旧文件缺少的规则不会自动补全。请新增内容版本，并为新声明设置最低客户端。
