# NeuroScale Library 接手指南

交接基准为 2026-12-29 的 `cf0b3ce`。当前工作区应指向 [World-Homeostasis/NeuroScale-Library](https://github.com/World-Homeostasis/NeuroScale-Library) 的 main。先读 [AGENTS.md](AGENTS.md)，核对本地修改与远端。**推送 main 会触发公开 Pages 部署**，包括仅改文档的提交。

```sh
git status --short --branch -uall
git remote -v
git log -1 --oneline
git diff
git diff --cached
```

## 交接时的线上内容

- [订阅目录](https://world-homeostasis.github.io/NeuroScale-Library/index.json) 的 source_id 为 `neuroscale_official`。客户端按来源 URL、source_id 和原始 scale_id 生成隔离的本地标识。更改前两项会影响既有订阅身份。
- 交接时 index.json 有 44 条版本记录，按未撤回的 scale_id 去重得到 33 项。原 24 份中有 22 份从应用测试定义迁入，另两份沿用完整 Engel v2 和 MIDAS v4。加上两套各四个分部和一个灯笼演示，共 33 项。MIDAS v2 和 v3 已撤回，历史文件仍在。
- 应用与量表独立发版。应用工作区为同级 `NeuroScale-Mobile`，GitHub 仓库名为 [NeuroScale](https://github.com/World-Homeostasis/NeuroScale/blob/main/HANDOFF.md)。目录通过手动刷新获取。用户安装后可以离线作答。不要把文件重新塞回 APK。
- 早期自编模板有测试用途和授权说明。迁入目录不代表临床验证或取得正式版本的分发许可。新文件须确认公开分发权，不收录私人导入包、医院内部材料、实际记录或密钥。

## 添加、修订与撤回

1. 从[作者指南](docs/AUTHOR_GUIDE.md)和 [examples/paper.json](examples/paper.json) 开始。读[格式](docs/FORMAT_SPEC.md)、[计分](docs/SCORING_RULES.md)和[版本约定](docs/VERSIONING.md)。规则、缺失、分支、搜索别名和文献写在文件中，不按 ID 触发特例，不执行脚本。
2. 新文件放到 `scales/<scale_id>/<version>.json`。已发布版本的字节保持不变，包括格式和换行。任何内容修订都增加 version。撤回在 registry.json 对应条目设置 withdrawn，保留文件和历史条目。恢复或更正使用新版本。
3. 在 registry.json 的 entries 增加 `<scale_id>@<version>`，更新目录与条目时间，提供带时区的 published_at、min_app、changelog、description 和 tags。对照真实客户端能力。格式 2 最低 1.0.0，含 rating_form 最低 1.0.2。定义格式、内容版本、应用版本和订阅协议独立。
4. Python 3 环境需要 jsonschema。在量表库根目录运行下列命令。构建脚本读取全部版本，生成受 Git 管理的 index.json 和供 Pages 部署的 _site。不要手改索引摘要或提交 _site。

```sh
python scripts/test_build.py
python scripts/build.py
git diff --check
git status --short
git diff -- registry.json index.json
```

5. 人工核对新旧版本与预期，尤其是缺失、分支切换、上下限、条件题隐藏和非法输入。为新规则准备独立计分样例，参照 [paper.vectors.json](examples/paper.vectors.json)。在相邻应用根目录运行以下命令。第一条演示现有样例，测试新定义时换成对应文件。

```sh
dart tools/check_vectors.dart ../NeuroScale-Library/examples/paper.json ../NeuroScale-Library/examples/paper.vectors.json
flutter test --no-pub -r expanded test/platform_v2_test.dart test/rating_form_test.dart test/source_contract_test.dart
python tools/test_publisher.py
```

6. 若改动超出现有格式，需协调应用仓库。先对齐 schemas、scripts/build.py、应用 tools/validator.py、tools/publisher.py、Dart 校验、界面、会话计算及导出。两份 Python 校验器要保持一致。先发支持新声明的应用，再发布设置了正确 min_app 的量表。

## 发布与验收

- 手动路径只暂存本次定义、registry.json、生成的 index.json 以及相关说明和测试。检查 `git diff --cached --name-status`，确认 scales 下无旧文件修改或删除。已有授权再推送 main。Windows 也可以从相邻应用的 tools/Publisher.cmd 启动发布台，它会写入并推送本仓库。不要同时跑两条发布流程。
- [.github/workflows/pages.yml](.github/workflows/pages.yml) 检查历史文件与生成结果、部署并逐文件核对线上字节。用 `gh run list --workflow pages.yml --limit 3` 找本次提交，查看对应任务。必要时在联网环境运行 `python scripts/build.py --verify`。核对公开索引实际返回的版本、大小与 SHA-256。
- 在应用中手动刷新「量表中心 → 在线量表」，预览、安装、断网重开并用合成数据作答。历史版本的结果不能被新规则重算。单机离线包不随 GitHub 目录更新，已配置工作区可读 `.local/LOCAL.md`。
