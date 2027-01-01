# kepu-writing

把一个产品、技术、理论、现象或论文讲给外行听的科普写作 Skill。写成知乎回答或论坛长帖，读者读完能自己说清它是什么、怎么运作、哪里还不确定。

这个 Skill 改自 [human-writing](https://github.com/KKKKhazix/human-writing)，保留它全部去模型腔的规则和检查脚本，在上面加科普自己的取证、深度分档、术语和类比规则。

## 它做什么

动笔之前先过材料关。两道门槛都要过，手里至少五件具体材料，要讲的那条机制链条上每个环节都有来源托住。不够就联网查，再不够就问你要，最多三个问题，你不让问就把文章写短。

动笔前先搭骨架。开头给一句定位，机制按依赖顺序排，每段首句接住上一段。

查完材料定深度档。直觉档只给一个能想明白的模型和一个类比，机制档讲清它怎么运作，硬核档上公式、推导和原始文献。不设默认档，每篇先判断题目硬度和读者再定，你也可以在提示词里直接指定。

写的时候盯三件事。

| 盯什么 | 做法 |
| --- | --- |
| 术语 | 第一次出现给一句人话，说清它是什么、管哪一步、去掉它会怎样 |
| 类比 | 落下之后写清它在哪里不像，写不出来就删掉这个类比 |
| 公式 | 只在硬核档出现，后面跟一句人话说清它在算什么 |

初稿写完跑一遍检查脚本，清掉翻案腔、破折号、提示性冒号、套话开头收尾、模型路标、黑话、术语堆砌、悬空类比、裸公式、比较级堆叠、听感翻案、一句多换算和来源过密。脚本只查形状，判不了文章里有没有人，警告项要回到材料里人工判断。

交付前还有一步脚本做不了的事。把正文里所有数字列出来，逐个对取证台账，对不上的改成定性说法或者删掉。

## 安装

最省事的办法是把下面这句话发给你的 Agent。

```text
帮我安装这个 skill：https://github.com/HDILP/kepu-writing
```

Claude Code 也可以走插件市场。

```text
/plugin marketplace add HDILP/kepu-writing
/plugin install kepu-writing@kepu-writing
```

手动安装把整个 `kepu-writing` 文件夹放进 Skills 目录，文件夹名别改。只复制 `SKILL.md` 不够用，`references/` 和 `scripts/` 也要一起带上。

## 用法

装好以后照常提需求。

```text
用 kepu-writing 讲清楚为什么飞机发动机的叶片是单晶的
用 kepu-writing 写一篇零基础的科普回答，讲讲固态电池
用 kepu-writing 讲讲这篇论文说了什么
```

## 仓库结构

```text
kepu-writing/
├── SKILL.md
├── VERSION
├── references/
│   ├── explain.md
│   ├── reality.md
│   ├── formats.md
│   └── revision.md
└── scripts/
    └── check_prose.py
tests/
docs/adr/
GLOSSARY.md
```

| 位置 | 干什么的 |
| --- | --- |
| `kepu-writing/SKILL.md` | 入口。材料门槛、取证、三档深度、术语与类比、禁令清单 |
| `kepu-writing/references/explain.md` | 讲清一个东西的方法，机制链条怎么拆，三档分别怎么写 |
| `kepu-writing/references/reality.md` | 取证台账、一手来源、证据标记、数字核对面板 |
| `kepu-writing/references/formats.md` | 知乎回答、论坛长帖、论文解读、评测、教程、行业解读、口播 |
| `kepu-writing/references/revision.md` | 初稿写完以后八遍怎么改，含结构、重复和数字核对清单 |
| `kepu-writing/scripts/check_prose.py` | 查成稿有没有踩到硬禁令 |
| `tests/` | 检查脚本和技能包的测试，只用标准库 |
| `docs/adr/` | 四条设计决策的记录 |
| `GLOSSARY.md` | 这个项目自己的术语表 |

## 检查脚本

```text
python3 scripts/check_prose.py 稿件.md
```

失败项清零才能交稿。警告项回到材料和说话位置人工判断。

## 0.2.0 改了什么

第一版跑出来的稿子有两类毛病，这一版针对它们加规则。

- 结构。新增讲解骨架。开头必须给定位，机制按依赖顺序排，每段首句接住上一段，小标题用来定位，检索痕迹不许挡在正文前面。
- 重复。同一个量只用一种口径，同一组数字不在三处重复，尺度类比最多一次。
- 脚本新增四项硬检查。比较级堆叠、听感翻案、一句多换算、来源过密。带单位的数字重复三次以上和检索痕迹挡在正文前面给提醒。

第一版的内容在 CHANGELOG 里。

## 许可与出处

本仓库用 MIT 协议开源。底本 `human-writing` 的版权声明保留在 `LICENSE` 里。

## 参与开发

改了检查脚本，在仓库根目录跑一遍测试。

```bash
python3 -m unittest discover -s tests -v
```

## 反馈

规则和脚本对不上、脚本误报、某个模型上表现不对，欢迎提 Issue。附上提示词和输出片段，排查会快很多。
