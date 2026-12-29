# 从示例制作一份量表

1. 选择 [基础示例](../examples/demo.json) 或 [扩展示例](../examples/paper.json)，另存并修改标识、题目、选项、来源和许可。按 [格式说明](FORMAT_SPEC.md) 逐项核对，按 [计分规则](SCORING_RULES.md) 人工写出预期。未授权公开的文件保存在仓库外。
2. 在仓库根目录用 Python 3 安装 jsonschema。下面命令分别运行格式回归、验证单表、构建目录。第二条的路径可换为自己的绝对路径。

~~~sh
python scripts/test_build.py
python -c "from scripts.build import validate,load; validate(load('examples/paper.json'))"
python scripts/build.py
~~~

3. 在客户端从本地导入，核对题干、分支、上下限、结果及导出。也可在安装了 Flutter 且已执行 flutter pub get 的相邻 NeuroScale-Mobile 目录（GitHub 仓库 NeuroScale）中用下列命令批量跑人工样例。它直接调用 Dart 计分核心。

~~~sh
dart tools/check_vectors.dart ../NeuroScale-Library/examples/paper.json ../NeuroScale-Library/examples/paper.vectors.json
~~~

4. 公开发布前核实授权。将单表放入 scales/原始ID/版本号.json，在 registry.json 的 entries 中按 原始ID@版本号 登记 published_at、changelog、min_app，按需加 tags 和 description。日期使用带时区的 ISO 8601。更新目录时间，重新构建并检查 index.json 的版本、大小和摘要。也可用 Publisher.cmd 完成登记。
5. 合并发布后核对 Pages 结果。客户端手动刷新来源，预览、安装并离线作答。只有新增客户端能力才需要协调发版。
