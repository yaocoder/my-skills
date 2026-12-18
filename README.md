# my-skills

> 作者：dayao（GitHub：[@yaocoder](https://github.com/yaocoder)）

跨 Agent 客户端的自定义技能仓库。基于 [Agent Skills](https://github.com/vercel-labs/skills) 开放标准，可用 `npx skills` 一键安装到 Cursor、Claude Code、Codex、Gemini CLI、OpenCode、CodeBuddy、Trae、Qoder 等 40+ 客户端。

## 技能列表

| 技能 | 描述 | 作者 |
|------|------|------|
| [general-engineering](./skills/general-engineering/) | 领域中立的软件工程承载面：新仓 bootstrap、已有仓 harden、对照价值流出缺口。含目录骨架、文档 taxonomy/索引、ADR、本地 start/stop、env 分层、CI guard、ops/deploy 契约、AGENTS.md 与审计槽位。正式 GO/NO-GO 仍走 `production-readiness-audit` | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [production-readiness-audit](./skills/production-readiness-audit/) | 企业级工程成熟度与生产就绪审计。自主取证、Evidence First、Vibe Engineering 专项、GO/NO-GO 门禁；支持 `/audit-quick`（默认）、`/audit`、`/audit-security`、`/audit-vibe` 等模式 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [ppt-content-designer](./skills/ppt-content-designer/) | PPT 内容策划与设计规范生成器。将原始需求/文档转化为逐页内容大纲 + 视觉设计指引 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [uat-tester](./skills/uat-tester/) | 通用用户验收（UAT）测试体系执行器，框架无关、项目无关。先文档化角色矩阵与追溯矩阵，再落地自动化脚本（Playwright/WebdriverIO/Appium/Detox）。内建四条防回归原则：首屏零噪音、深链接抽屉覆盖、数据范围按角色隔离、幂等造数与隔离 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [project-docs-wiki](./skills/project-docs-wiki/) | 把仓库工程 Markdown 做成 Docs-as-Code 资料库（VitePress）：文档治理 → 策展侧栏 → 一键本地预览 → CI 构建；避免 GitHub Wiki/Notion 双真相源 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [pptx-pipeline](./skills/pptx-pipeline/) | 代码化 PPT 生成流水线（python-pptx）：零内置视觉规范的方法论——项目现场定设计系统、原生形状画流程/架构/飞轮图、强制渲染逐页目检；含中性工具库（东亚字体 XML、图片 cover 裁剪、渲染回看管线）与画法速查 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [a4-bilingual-onepager](./skills/a4-bilingual-onepager/) | 中英双语 A4 一页纸（HTML + Chrome 无头打印）：文案定稿 → 双页镜像模板 → 视觉设计四支柱（配色骨架/排版层级/流程图·架构图图示化/美观细节+等尺寸占位图）→ 高度预算防裁字 → 打印对比度守则（PDF 发虚排查）→ 预览标注迭代；含测高/预览验收/对比度审计三脚本与 design-playbook 设计手册 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [solution-production](./skills/solution-production/) | 从一句话需求产出可交付方案四件套：Markdown 源文 → 正式排版 Word（SimHei/SimSun 字体统一并自动校验）→ 打印级 PDF → 设备配置与参考报价 Excel；含知识库/无知识库两种取证路径、分区架构法、10 条交付质检清单，以及 md→docx 与字体清洗两个脚本 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [promo-longform-image](./skills/promo-longform-image/) | 单列连续营销宣传长图（HTML 同源 + Chrome 无头导出 2x PNG）：先定阅读动线与连续编号，再套设计令牌与 11 种图示化模式，最后跑静态/渲染校验、局部截图目检迭代；只固化 UI/UX 方法与工序，不绑定行业内容与章节数；含通用校验导出脚本及视觉系统/信息架构/模式库/QA 四份参考 | dayao（[@yaocoder](https://github.com/yaocoder)） |
| [enterprise-marketing-site](./skills/enterprise-marketing-site/) | B2B/企业营销官网 playbook：品牌文案袋与色板、IA 锁定、瘦首页、方案包（specialty/feature 配置）、能力 vs 产品、能力专题 `#锚点`、双语 UI 截图、素材流水线、移动壳层、预览纪律、评审与回灌；站点私货只写目标仓 OPTIMIZATION_LOG | dayao（[@yaocoder](https://github.com/yaocoder)） |

## 安装（推荐：npx skills）

前置：已安装 Node.js（含 `npx`）。安装器会把技能放到各客户端对应目录，**新开会话**后生效。

### 常用命令

| 目的 | 命令 |
|------|------|
| 列出本仓库全部技能 | `npx skills add yaocoder/my-skills -l` |
| 交互安装（选技能 + 选客户端） | `npx skills add yaocoder/my-skills` |
| 全局安装全部技能到全部已检测客户端 | `npx skills add yaocoder/my-skills -g --all` |
| **全局只装一个技能** | `npx skills add yaocoder/my-skills -g -s <技能名> -y` |
| 全局只装一个技能到指定客户端 | `npx skills add yaocoder/my-skills -g -a cursor -s <技能名> -y` |
| 全局一次装多个指定技能 | `npx skills add yaocoder/my-skills -g -s production-readiness-audit -s uat-tester -y` |
| 全局装到多客户端 | `npx skills add yaocoder/my-skills -g -a cursor -a claude-code -a codex -y` |
| 项目级只装一个技能（在目标仓库根目录） | `npx skills add yaocoder/my-skills -s <技能名> -y` |
| 项目级安装全部技能 | `npx skills add yaocoder/my-skills --skill '*' -y` |
| 查看已安装（全局） | `npx skills list -g` |
| 查看已安装（当前项目） | `npx skills list` |
| 更新已安装（全局） | `npx skills update -g -y` |
| 更新已安装（当前项目） | `npx skills update -y` |
| 卸载某个技能（全局） | `npx skills remove -g -s <技能名> -y` |
| 复制安装（不用 symlink） | `npx skills add yaocoder/my-skills -g -s <技能名> --copy -y` |

### 只安装单个技能

把 `<技能名>` 换成下表之一即可：

| `-s` 技能名 | 说明 |
|-------------|------|
| `general-engineering` | 工程承载面 bootstrap / harden |
| `production-readiness-audit` | 生产就绪 / 工程成熟度审计 |
| `ppt-content-designer` | PPT 内容与视觉策划 |
| `uat-tester` | UAT 验收测试体系 |
| `project-docs-wiki` | Docs-as-Code 资料库 |
| `enterprise-marketing-site` | 企业营销官网 playbook / 填品牌做站 |

```bash
# 全局：只装审计技能（不指定客户端 = 装到本机已检测到的客户端）
npx skills add yaocoder/my-skills -g -s production-readiness-audit -y

# 全局：只装到 Cursor
npx skills add yaocoder/my-skills -g -a cursor -s production-readiness-audit -y

# 全局：其它技能同理
npx skills add yaocoder/my-skills -g -s general-engineering -y
npx skills add yaocoder/my-skills -g -s ppt-content-designer -y
npx skills add yaocoder/my-skills -g -s uat-tester -y
npx skills add yaocoder/my-skills -g -s project-docs-wiki -y
npx skills add yaocoder/my-skills -g -s enterprise-marketing-site -y

# 项目级：只装 UAT（先 cd 到目标仓库根目录）
npx skills add yaocoder/my-skills -s uat-tester -y
```

### 按客户端示例

```bash
# Cursor（全局，全部技能）
npx skills add yaocoder/my-skills -g -a cursor -y

# Cursor（全局，单个技能）
npx skills add yaocoder/my-skills -g -a cursor -s production-readiness-audit -y

# Claude Code（全局）
npx skills add yaocoder/my-skills -g -a claude-code -y

# Codex（全局）
npx skills add yaocoder/my-skills -g -a codex -y

# Gemini CLI / OpenCode / CodeBuddy / Trae / Qoder
npx skills add yaocoder/my-skills -g -a gemini-cli -y
npx skills add yaocoder/my-skills -g -a opencode -y
npx skills add yaocoder/my-skills -g -a codebuddy -y
npx skills add yaocoder/my-skills -g -a trae -y
npx skills add yaocoder/my-skills -g -a qoder -y
```

> `-a` 取值以 `npx skills` 当前支持列表为准；不确定时用交互安装，或 `-g --all` 装到本机已检测到的全部客户端。

### 范围说明

| 范围 | 何时用 | 效果 |
|------|--------|------|
| **全局**（`-g`） | 个人常用技能 | 写入用户目录（如 `~/.cursor/skills/`、`~/.claude/skills/`），所有项目可用 |
| **项目级**（不加 `-g`） | 团队共享、仓库内约定 | 写入当前仓库（如 `.agents/skills/`），随仓库分发 |

安装后请 **新开 Chat / 新开 session**；已有会话不会自动加载新技能。

## 添加新技能

1. 在 `skills/` 下创建子目录：`mkdir -p skills/<技能名>`
2. 放入 `SKILL.md`（必需）；复杂技能可加 `references/`、`scripts/` 等 bundled resources
3. 更新本 README 的技能列表与快速用法
4. 提交推送：

```bash
git add skills/<技能名> README.md
git commit -m "feat: add <技能名> skill"
git push
```

本地验证能否被 CLI 发现：

```bash
npx skills add ./ -l
# 或
npx skills add yaocoder/my-skills -l
```

## 技能结构要求

```
skills/
└── <技能名>/
    ├── SKILL.md              # 技能定义（YAML frontmatter + Markdown，必需）
    ├── references/           # 可选：按需加载的参考文档
    └── scripts/              # 可选：可执行辅助脚本
```

`SKILL.md` 需包含 YAML frontmatter：

```yaml
---
name: <技能名>
description: >
  技能描述，说明何时触发该技能
---
```

目录布局兼容 `npx skills` 的发现规则：`skills/<name>/SKILL.md`。

## general-engineering 快速用法

在目标仓库对 Agent 说：

| 说法 | 行为 |
|------|------|
| 「按软件工程体系建项目」 | bootstrap：中立骨架 + 文档索引 + ADR + 本地 DX + CI/deploy 槽位 |
| 「这个仓太乱，帮我工程化一下」 | harden：补缺口，拆穿虚假成熟度，不推翻能跑的布局 |
| 「对照需求-开发-测试-验收-发布-运营出缺口」 | align-audit：只出清单，默认不改代码 |
| `/general-engineering` | 显式触发本技能 |

不绑业务域。正式上线裁决请用 `production-readiness-audit`。

## production-readiness-audit 快速用法

在已安装 skill 的项目仓库中，对 Agent 说：

| 命令 / 说法 | 模式 |
|-------------|------|
| `/audit-quick` 或「快速审计」 | 默认：先找 P0/P1 与上线 blocker |
| `/audit` | 完整 21 阶段审计 |
| `/audit-production` | 临上线：Security / Deploy / Backup / Rollback |
| `/audit-security` | 安全专项 |
| `/audit-vibe` | Vibe Coding / AI 工程债务专项 |

审计默认 **只读**，不写业务代码；允许在 `.audit/` 下生成报告。

## project-docs-wiki 快速用法

在目标仓库对 Agent 说：

| 说法 | 行为 |
|------|------|
| 「做资料库 / wiki / 知识库」 | 按技能：盘点 → 治理 → VitePress → `start-wiki.sh` → CI |
| 「整理 docs/」 | 先治理再挂站，不跳过归档/断链修复 |
| `/project-docs-wiki` | 显式触发本技能 |

默认：VitePress 挂现有 `docs/`；站点只渲染，不另起正文真相源。

## 相关资源

- [vercel-labs/skills](https://github.com/vercel-labs/skills) — `npx skills` 安装器与 Agent Skills 生态
- [skills.sh](https://skills.sh) — 技能发现与浏览
- [Cursor Skills 文档](https://cursor.com/docs/skills)
