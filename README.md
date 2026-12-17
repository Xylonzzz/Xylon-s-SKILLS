# Xylon's SKILLS

我在嵌入式开发、电路设计和日常学习中使用的 Agent Skills。每个技能都可以单独安装，点击名称即可查看完整指令。

| Skill | 适用场景 | 示例请求 |
| --- | --- | --- |
| [freertos-development-review](skills/freertos-development-review/SKILL.md) | 设计 FreeRTOS 任务、审阅并发代码、排查异常 | 检查这段中断到任务的交接逻辑，找出可能丢消息的条件。 |
| [easyeda-schematic-edit](skills/easyeda-schematic-edit/SKILL.md) | 整理嘉立创 EDA 专业版原理图，核对网络与 PCB 同步预览 | 整理电源区布局，保持接线不变，逐引脚对比改动前后的网络。 |
| [my-course-tutor](skills/my-course-tutor/SKILL.md) | 根据课件和考纲逐题讲解，按实际作答查漏补缺 | 从上次卡住的公式继续，讲清这一步，再给我一道变式题。 |
| [xylon-study](skills/xylon-study/SKILL.md) | 跨课程学习、项目复盘、追踪决策和后续反馈 | 把当初选型的理由和实测结果放在一起，看看哪些假设需要修正。 |

## 在 Codex 中使用

1. [下载 ZIP](https://github.com/Xylonzzz/Xylon-s-SKILLS/archive/refs/heads/main.zip) 并解压，或运行 `git clone https://github.com/Xylonzzz/Xylon-s-SKILLS.git`。
2. 将 [skills](skills/) 下需要的技能文件夹完整复制到 `~/.agents/skills/`。例如，课程辅导的入口应为 `~/.agents/skills/my-course-tutor/SKILL.md`。
3. 打开新的 Codex 会话，用 `$` 加技能名调用。比如 `$my-course-tutor 根据这份考纲，先讲第一个考点，再等我作答。`

## 使用前准备

- **原理图编辑**需要另装 [easyeda-api](https://github.com/easyeda/easyeda-api-skill)，并在嘉立创 EDA 专业版中启用 Run API Gateway。
- **学习与复盘**需要显式调用 `$xylon-study`。可选的本地记录脚本使用 Python 3.9+。如需接入飞书，请查看[配置与授权说明](skills/xylon-study/references/feishu.md)。请将个人记录、知识库地址和登录凭证保存在仓库外。

## 相关仓库

[FreeRTOS 开发与审阅](https://github.com/Xylonzzz/freertos-development-review) 和 [嘉立创 EDA 原理图改图](https://github.com/Xylonzzz/easyeda-schematic-edit-skill) 也有独立仓库。FreeRTOS 技能沿用原项目的 [MIT 许可证](skills/freertos-development-review/LICENSE)，其适用范围仅限该技能目录。
