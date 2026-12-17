# Xylon's SKILLS

我把自己写的技能和日常使用的第三方技能分开整理。点击技能名即可查看用法。

[原创 · 5](#original)　·　[第三方源码 · 34](#third-party)　·　[仅链接 · 5](#links)　·　[安装](#install)　·　[来源与许可](third-party/README.md)

<a id="original"></a>
## 我的原创技能

| Skill | 一句话介绍 |
| --- | --- |
| [xylon-study](skills/xylon-study/SKILL.md) | 用课程资料带学，记录进度，并根据后续反馈复盘项目和决策。 |
| [my-course-tutor](skills/my-course-tutor/SKILL.md) | 按考纲和实际作答逐题讲解，找出薄弱环节并安排针对性练习。 |
| [scut-subtitles](skills/scut-subtitles/SKILL.md) | 导出华工百步梯学堂已授权回放的 TXT、SRT 和 JSON 字幕，生成 Word 阅读稿和逐课小结。 |
| [freertos-development-review](skills/freertos-development-review/SKILL.md) | 设计 FreeRTOS 任务与通信机制，审查并发风险并验证故障处理逻辑。 |
| [easyeda-schematic-edit](skills/easyeda-schematic-edit/SKILL.md) | 在嘉立创 EDA 专业版中整理原理图，逐引脚核对网络并检查 PCB 同步预览。 |

`scut-subtitles` 中的[字幕解析与格式转换函数](skills/scut-subtitles/scripts/subtitle.py)来自 RUCBM 的 [jbykkk/scut-courses-replay-extraction](https://github.com/jbykkk/scut-courses-replay-extraction/blob/512c67d7dd8ee7bbff63638d6adb5d578711eb0e/subtitle.py)，保留[原 MIT 许可证](skills/scut-subtitles/scripts/LICENSE)。

<a id="third-party"></a>
## 第三方技能

[学习与工程](#study)　·　[网页与演示](#design)　·　[开发工具](#tools)　·　[Superpowers](#superpowers)　·　[Brooks](#brooks)

<a id="study"></a>
### 学习、科研与工程

| Skill | 一句话介绍 | 原作者或团队 | 原仓库 |
| --- | --- | --- | --- |
| [good-learning](third-party/good-learning/SKILL.md) | 根据考纲、教材和真题制定备考计划，按天组织课程、练习和错题复习。 | yoli-mi | [yoli-mi/good-learning](https://github.com/yoli-mi/good-learning) |
| [nature-figure](third-party/nature-figure/SKILL.md) | 用 Python 或 R 绘制科研图表，检查多面板布局并导出投稿文件。 | Xinrui Ma / Yuan1z0825 | [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills) |
| [easyeda-api](third-party/easyeda-api/SKILL.md) | 连接嘉立创 EDA 专业版，查询接口、操作工程并调试扩展。 | JLCEDA | [easyeda/easyeda-api-skill](https://github.com/easyeda/easyeda-api-skill) |

<a id="design"></a>
### 网页、演示与设计

| Skill | 一句话介绍 | 原作者或团队 | 原仓库 |
| --- | --- | --- | --- |
| [beautiful-html-templates](third-party/beautiful-html-templates/SKILL.md) | 从 HTML 演示模板库挑选视觉风格，预览并制作整套幻灯片。 | Zara Zhang | [zarazhangrui/beautiful-html-templates](https://github.com/zarazhangrui/beautiful-html-templates) |
| [frontend-slides](third-party/frontend-slides/SKILL.md) | 把文字或现有 PPT 转成带动画、可在浏览器中播放的 HTML 演示文稿。 | Zara Zhang | [zarazhangrui/frontend-slides](https://github.com/zarazhangrui/frontend-slides) |
| [frontend-design](third-party/frontend-design/SKILL.md) | 将页面需求转化为有明确视觉风格的网页布局和前端组件。 | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) |
| [glisse](third-party/glisse/SKILL.md) | 使用 Glisse 组件在 React 中搭建液态玻璃风格的界面。 | Kelvin Zhang | [0kzh/glisse](https://github.com/0kzh/glisse) |
| [hatch-pet](third-party/hatch-pet/SKILL.md) | 将角色设定或参考图制作成带多种动作的 Codex 桌面宠物。 | OpenAI | [openai/skills](https://github.com/openai/skills) |

<a id="tools"></a>
### 开发工具与项目管理

| Skill | 一句话介绍 | 原作者或团队 | 原仓库 |
| --- | --- | --- | --- |
| [context-engineering](third-party/context-engineering/SKILL.md) | 规划项目规则和上下文的加载方式，让编码助手优先读取当前任务所需的信息。 | Addy Osmani | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) |
| [create-plan](third-party/create-plan/SKILL.md) | 将具体开发需求整理成一份简短、可执行的任务清单。 | OpenAI | [openai/skills](https://github.com/openai/skills) |
| [planning-with-files](third-party/planning-with-files/SKILL.md) | 把计划、发现和进度写入文件，方便跨会话继续复杂任务。 | Ahmad Adi | [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) |
| [gh-fix-ci](third-party/gh-fix-ci/SKILL.md) | 定位 GitHub Actions 失败的检查，分析日志并提出修复方案。 | OpenAI | [openai/skills](https://github.com/openai/skills) |
| [mcp-builder](third-party/mcp-builder/SKILL.md) | 为外部服务设计和实现 MCP 服务器，让助手能够调用相应工具。 | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) |
| [webapp-testing](third-party/webapp-testing/SKILL.md) | 用 Playwright 操作本地网页，检查交互行为、截取画面并查看浏览器日志。 | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) |

<a id="superpowers"></a>
### Superpowers 开发流程

原作者 Jesse Vincent · 原仓库 [obra/superpowers](https://github.com/obra/superpowers)

| Skill | 一句话介绍 |
| --- | --- |
| [using-superpowers](third-party/using-superpowers/SKILL.md) | 在开始任务时识别适用的技能，并确定调用顺序。 |
| [brainstorming](third-party/brainstorming/SKILL.md) | 在动手实现前澄清需求、比较方案并确定设计。 |
| [writing-plans](third-party/writing-plans/SKILL.md) | 把已确定的设计拆成包含文件、操作和验证方法的实施步骤。 |
| [executing-plans](third-party/executing-plans/SKILL.md) | 按已有计划分步实施，并在关键节点核对结果。 |
| [dispatching-parallel-agents](third-party/dispatching-parallel-agents/SKILL.md) | 将彼此独立的问题分配给多个助手并行处理。 |
| [subagent-driven-development](third-party/subagent-driven-development/SKILL.md) | 按计划逐项委派开发任务，并分别检查需求符合度和代码质量。 |
| [using-git-worktrees](third-party/using-git-worktrees/SKILL.md) | 为独立开发任务建立隔离的 Git 工作目录并验证起始状态。 |
| [test-driven-development](third-party/test-driven-development/SKILL.md) | 先写能暴露缺失行为的测试，再实现功能并重构。 |
| [systematic-debugging](third-party/systematic-debugging/SKILL.md) | 通过复现问题、收集证据和检验假设定位故障根因。 |
| [requesting-code-review](third-party/requesting-code-review/SKILL.md) | 整理变更范围与验收条件，发起有针对性的代码审查。 |
| [receiving-code-review](third-party/receiving-code-review/SKILL.md) | 核实审查意见的技术依据，再决定如何修改和验证代码。 |
| [verification-before-completion](third-party/verification-before-completion/SKILL.md) | 在宣告任务完成前运行验证命令并核对实际结果。 |
| [finishing-a-development-branch](third-party/finishing-a-development-branch/SKILL.md) | 在测试通过后整理开发分支，选择合并、提交 PR 或保留分支。 |
| [writing-skills](third-party/writing-skills/SKILL.md) | 编写或修订技能指令，并用实际任务检验触发条件和执行效果。 |

<a id="brooks"></a>
### Brooks 代码审查

原作者 hyhmrright · 原仓库 [hyhmrright/brooks-lint](https://github.com/hyhmrright/brooks-lint)

| Skill | 一句话介绍 |
| --- | --- |
| [brooks-audit](third-party/brooks-audit/SKILL.md) | 梳理模块依赖和分层边界，找出循环依赖等架构问题。 |
| [brooks-debt](third-party/brooks-debt/SKILL.md) | 识别并分类技术债，按影响和成本安排重构顺序。 |
| [brooks-health](third-party/brooks-health/SKILL.md) | 综合代码审查、架构、技术债和测试质量评估项目健康状况。 |
| [brooks-review](third-party/brooks-review/SKILL.md) | 审查拉取请求中的设计问题，说明潜在后果并提出具体改法。 |
| [brooks-sweep](third-party/brooks-sweep/SKILL.md) | 扫描整个项目并批量修复已识别的代码质量问题。 |
| [brooks-test](third-party/brooks-test/SKILL.md) | 评估测试套件的结构和断言质量，找出脆弱或难以维护的测试。 |

<a id="links"></a>
## 仅收录链接

以下项目受再分发条款限制或未明确授予再分发许可，技能名直接链接到上游。

| Skill | 一句话介绍 | 原作者或团队 | 原仓库 |
| --- | --- | --- | --- |
| [docx](https://github.com/anthropics/skills/tree/fa0fa64bdc967915dc8399e803be67759e1e62b8/skills/docx) | 创建、编辑和分析 Word 文档，处理排版、修订与批注。 | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) |
| [pdf](https://github.com/anthropics/skills/tree/4e6907a33c3c0c9ce7c1836980546aaba78a34b5/skills/pdf) | 提取 PDF 文字和表格，合并、拆分文件或填写表单。 | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) |
| [pptx](https://github.com/anthropics/skills/tree/fa0fa64bdc967915dc8399e803be67759e1e62b8/skills/pptx) | 创建、修改和检查 PowerPoint 幻灯片。 | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) |
| [xlsx](https://github.com/anthropics/skills/tree/fa0fa64bdc967915dc8399e803be67759e1e62b8/skills/xlsx) | 创建和分析电子表格，处理公式、数据清洗与格式调整。 | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) |
| [pr-review](https://github.com/shanemcd/pr-review-skill/tree/1495bea9b880a8974766922513079a36e3e8c88c) | 汇总 GitHub 拉取请求的变更和讨论，辅助审查代码。 | Shane McDonald | [shanemcd/pr-review-skill](https://github.com/shanemcd/pr-review-skill) |

<a id="install"></a>
## 在 Codex 中使用

1. [下载 ZIP](https://github.com/Xylonzzz/Xylon-s-SKILLS/archive/refs/heads/main.zip) 并解压，或运行 `git clone https://github.com/Xylonzzz/Xylon-s-SKILLS.git`。
2. 从 [skills/](skills/) 或 [third-party/](third-party/) 选择需要的技能，查看指令和脚本后，将整个技能文件夹复制到 `~/.codex/skills/` 下。已有同名目录时先比较版本。
3. 新开会话，输入 `$` 加技能名调用，例如 `$my-course-tutor 按这份考纲讲第一个考点，然后等我作答。`

| 使用场景 | 额外准备 |
| --- | --- |
| 华工字幕 | 安装 Python 3.10+ 和 `python-docx`，只处理有权访问的课程，字幕和讲义保存在仓库外。 |
| 学习复盘 | 显式调用 `$xylon-study`，飞书为可选项，详见[配置说明](skills/xylon-study/references/feishu.md)。 |
| 原理图编辑 | 同时安装 [easyeda-api](third-party/easyeda-api/README.zh-Hans.md)，在嘉立创 EDA 专业版中启用 Run API Gateway。 |
| Brooks 系列 | 把 [_shared](third-party/_shared/) 放到与 `brooks-…` 技能同一级的目录，保留原目录名 `_shared`。 |
| Superpowers | 需要整套协作流程时，请按[原项目说明](https://github.com/obra/superpowers)安装，单独复制技能不会安装插件钩子。 |

## 来源与许可

第三方技能按各自的许可证使用，详见[逐项来源、版本与许可](third-party/README.md)。[FreeRTOS 技能](https://github.com/Xylonzzz/freertos-development-review)沿用其 [MIT 许可证](skills/freertos-development-review/LICENSE)。[原理图编辑技能](https://github.com/Xylonzzz/easyeda-schematic-edit-skill)也有独立仓库。
