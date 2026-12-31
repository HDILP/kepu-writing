# 给维护这个仓库的 Agent

这个仓库发布一个中文科普写作 Skill「kepu-writing」，Skill 本体在 `kepu-writing/`，用户经插件市场或直接复制这个文件夹安装。

## 改动和发版

- 版本号写在四处。`kepu-writing/VERSION`、`kepu-writing/SKILL.md` 的标题、`CHANGELOG.md` 最新一节的标题、`.claude-plugin/marketplace.json` 的 `version`。测试会一起核对。
- 改了 `kepu-writing/` 里的内容就升版本，修正加第三位，新能力加第二位，同时在 CHANGELOG 新加一节。
- 改了 `kepu-writing/references/revision.md` 里的硬禁词、硬停词、模型路标或科普三组标记词，`kepu-writing/scripts/check_prose.py` 跟着改，测试核对两边一致。
- README 要过仓库自己的检查脚本，测试会对它跑 `check_prose.py`。
- 只改 README、AGENTS.md、测试或 CI 的，不升版本。

## 约束

- 测试只用标准库，不引入第三方依赖。
- Skill 文件夹里不放测试、评测和 LICENSE，它们在仓库根目录。
- 这个 Skill 改自 human-writing，底本的版权声明留在 LICENSE 里，不要删。
