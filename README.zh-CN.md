# Prompt Enhancer · AEON

**One intent. Any model.**
Adaptive AI Intent & Execution Optimization Layer

[English](README.md) · [MIT](LICENSE) · [版本与迁移](CHANGELOG.md) · [评估](docs/evaluation.md) · [宿主兼容](docs/compatibility.md)

按需整理需求，保留原意和授权边界。简单明确的任务可以直接处理。关键问题先查已有上下文，再集中询问能独立回答的事项。讨论可以停留在讨论阶段。Adaptive、Efficient、Educational、Portable、Faithful 是设计原则，尚无节省时间或 Token 的实测结论。

## 独立试装

在仓库根目录运行以下命令。示例创建全新目录，原安装不变。

```sh
root="$(mktemp -d)"
dest="$root/prompt-enhancer"
mkdir "$dest" && cp -R SKILL.md LICENSE config.md references scripts "$dest/"
python3 "$dest/scripts/policy.py" plan --legacy --intent edit
```

要让宿主发现技能，把该目录放入宿主支持的独立技能根，保持名称 prompt-enhancer，重新加载并查看技能列表。核心是 Markdown 指令，可选脚本只需 Python 3.9+ 标准库。脚本只处理传入的分类和配置，不调用模型。运行 `sh tests/smoke.sh` 复现实例安装、策略检查与移出。升级前保留原目录和旧配置，回滚时移出候选目录并恢复原目录。

## 示例

输入「/增强 润色引言，保留图 2 和‘可能’」。预期成稿可以是「润色引言，保留图 2 和‘可能’」。原文足够好就不改，仍返回增强版、变更说明、待确认项。不会直接改稿。

新流程默认 Balanced 和 Adaptive。说「这次用学习模式」可查看原文、成稿、理由和一个可迁移知识点。说「以后都先确认」可保存偏好。确认时展示完整提示词，支持执行、修改、继续澄清、复制或取消。仅调用技能不授予执行权限。

[偏好与旧参数](config.md) · [输出规范](references/output-template.md) · [贡献](CONTRIBUTING.md)

当前宿主能看到输入，请事先打码。增强阶段不额外联网，只在要求记住偏好时保存枚举值。校验器诊断可能含输入片段，请使用合成样例。
