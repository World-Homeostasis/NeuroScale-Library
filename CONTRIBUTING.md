仅提交有明确分发授权的声明式量表。禁止患者资料、密钥、评估结果。参照 examples/demo.json，使用 Python 3 安装 jsonschema 后运行 python scripts/build.py 和 python scripts/test_build.py。

## 订阅协议

协议 v1。目录包含来源与所有版本，按 source_id、scale_id 和正整数 version 定位。改名沿用 ID。schemas/registry.json 的 required 列出必填项，其余可选。时间为 UTC ISO 8601，min_app 使用三段数字。客户端按原始 UTF-8 字节校验 SHA-256 和大小。仅接受 HTTPS，目录上限 4 MiB，单包 512 KiB。

复制建站时更换 registry.json 的永久来源 ID、名称、维护者及主页，重新生成同址二维码。scales/<id>/<版本>.json 不可变，registry.json 的 entries 用 id@版本补充元数据，withdrawn 为下架标记。格式 1 不支持外部资源或脚本。演示内容无临床用途。
