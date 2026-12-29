# NeuroScale Library 维护入口

接手时先读 [HANDOFF.md](HANDOFF.md)，确认仓库、版本和发布边界。本机已有工作区若存在 `.local/LOCAL.md`，可查看本地材料清单，勿将其提交。

再看 [作者指南](docs/AUTHOR_GUIDE.md) 和 [版本约定](docs/VERSIONING.md)。规则字段见 [格式说明](docs/FORMAT_SPEC.md)，结果语义见 [计分规则](docs/SCORING_RULES.md)。本仓库维护格式、样例、校验器与公开目录。

- 仅使用有公开分发许可的定义。医院内部材料、私有导入文件、密钥和真实数据留在仓库外。examples 也公开可见。
- 保留历史文件的每个字节。修改需新建版本。撤回用 withdrawn。禁止按名称替换旧版本。
- 在根目录运行 python scripts/test_build.py 和 python scripts/build.py，检查 git diff。只把预期目录变化提交。不要提交 _site。
- 语义校验以 scripts/build.py 为准。改变协议时同步核对应用的 tools/validator.py、Dart 实现和向量测试。仅增加现有能力内的量表无需改应用。
- 合并到 main 会触发 Pages 发布，须有发布授权。
