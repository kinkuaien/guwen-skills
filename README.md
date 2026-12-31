# 古文写作 Skills

一套为 Codex 编写的文言写作技能，用于创作、改写与审稿。题材可以是今天的人和事。先辨清事实、人物关系和器物用途，再用古典词义与句法落笔。起草时取法，复审时回看范文，检查有无换词套写。

## 如何选体

| 想写什么 | Skill | 主要范本 |
| --- | --- | --- |
| 写七言八句的近体诗，次韵、炼句或审校中二联 | [七律](qilv-writing/SKILL.md) | 白居易《钱塘湖春行》、杜甫《客至》《闻官军收河南河北》 |
| 开馆作序、临行赠言，讲究对偶与声气 | [骈文](pianwen-writing/SKILL.md) | 王勃《滕王阁序》 |
| 借一件事辨明一层道理 | [说](shuo-writing/SKILL.md) | 《师说》《马说》《爱莲说》《捕蛇者说》 |
| 解释成败，回应异议，权衡数种原因 | [论](lun-prose-writing/SKILL.md) | 苏洵《六国论》 |
| 由旧物、处所记人事变迁 | [志](zhi-prose-writing/SKILL.md) | 归有光《项脊轩志》 |
| 记一则人物轶事，篇末加短议 | [世说体](shishuo-writing/SKILL.md) | 《世说新语》选读，末议为本项目约定 |
| 公开声讨，劝受文者有所行动 | [檄文](xiwen-writing/SKILL.md) | 骆宾王《代李敬业讨武氏檄》 |

## 安装

在 Codex 中输入下面这句话。只装一体时保留对应的目录名即可。

> 请用 $skill-installer 从 GitHub 仓库 kinkuaien/guwen-skills 安装以下七个目录中的技能。qilv-writing、pianwen-writing、shuo-writing、lun-prose-writing、zhi-prose-writing、shishuo-writing、xiwen-writing。

也可下载 [古文写作 Skills v0.2.0.zip](https://github.com/kinkuaien/guwen-skills/releases/download/v0.2.0/Skills.v0.2.0.zip) 并解压，把需要的整个技能目录复制到 `~/.codex/skills/` 下。保留目录内的参考文件、脚本和数据。已有同名目录时先备份。重新打开 Codex 后试写。

## 七律试写

> 用 $qilv-writing 写一首七律《山村夜归》。家人留了一盏灯。用平水韵，结尾不要点破谁在等我。

> 用 $qilv-writing 次韵杜甫《客至》，依次押来、开、醅、杯。改写为在城里小屋招待老友，不套用原诗的门径、邻翁。

见[声律与查韵](qilv-writing/references/meter.md)、[试作与改笔](qilv-writing/references/revision.md)。在仓库根目录可用 Python 3 离线初检。稿件只放诗的正文，不含标题。脚本保留多读候选，不能代替语境辨音和对仗审读。

```sh
python3 qilv-writing/scripts/check_qilv.py --lookup 东冬白行
python3 qilv-writing/scripts/check_qilv.py 稿件.txt
```

## 同一件事，三种写法

> 旧书舍中，幼童屡次伸手去取高处的画册，总是够不到。掌书人看见，把画册移到下层。此后孩子能自行取阅，读完放回原处。

- `$shishuo-writing` 记掌书人移书一事。末议说出替他取一次和移书就他的分别。不要添对白。
- `$shuo-writing` 作《置书说》，辨明书虽不禁，是否人人可取。
- `$lun-prose-writing` 论书架高下与幼童自行取书的关系，回应“有人代取即可”。勿推断读书人数因此增加。

## 研读与核查

参见[文体 Skill 开发流程](文体%20Skill%20开发流程.md)。骈文附[逐句分析](pianwen-writing/references/tengwang-cards.md)与[音韵证据说明](pianwen-writing/references/evidence.md)。正文 54 组共 717 字次，12 字次已按语境初选，705 字次待辨。候选读音不能直接当作定论。

在仓库根目录用 Python 3 核对骈文底本，或检查自备稿件中的连续文字重合、重复分句及部分现代措辞。

```sh
python3 pianwen-writing/scripts/check_source.py
python3 pianwen-writing/scripts/check_text.py 稿件.txt --source pianwen-writing/references/source.txt
```

古文底本出处见各目录。七律离线韵表整理自[凑韵](https://github.com/hulbji/couyun/tree/1744e87f850c2205bc231bfdd858256036c0e4db)，附[原许可](qilv-writing/assets/LICENSE-pingshui.txt)。骈文声韵台账与七律试作的《广韵》资料来自 [Project NK2028](https://github.com/nk2028/tshet-uinh-data)（CC0-1.0），通过 [TshetUinh.js](https://github.com/nk2028/tshet-uinh-js) 0.15.4 检索，骈文字形转换使用 [OpenCC-JS](https://www.npmjs.com/package/opencc-js) 1.4.2。仓库未打包这些工具。原典、第三方材料及本项目分析应分别看待。

[更新日志](CHANGELOG.md)
