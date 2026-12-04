# 视觉系统（UI）

> 这里给的是**角色与比例**，不是必须照抄的色值。换品牌时保留「主色阶 / 背景阶 / 强调三态 / 文字四级 / 语义色」这套结构，
> 把色值整体替换即可；最忌讳的是保留结构却东一处西一处手写近似色。

## 1. 画布与容器

```css
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#E2E8F0}
body{
  font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  color:var(--ink);-webkit-font-smoothing:antialiased;
  print-color-adjust:exact;-webkit-print-color-adjust:exact;
}
.long{
  width:794px;margin:0 auto;background:#fff;overflow:hidden;
  box-shadow:0 10px 50px rgba(11,31,79,.18);
}
```

- 794px = A4 @96dpi 的宽度，横向留白统一 40px（内容宽 714px）。
- `meta viewport` 写 `width=794`，让手机浏览器按固定宽度渲染长图。
- `.long` 的 `overflow:hidden` 是必要的：它兜住圆角、装饰光晕，以及为放大产品图而溢出的透明区域。
- 高度**不要写死**，由内容自然撑开；导出时再按真实高度截图。

## 2. 设计令牌

```css
:root{
  /* 主色阶：深 → 亮，4 级 */
  --navy-ink:#0B1F4F; --navy-deep:#15307E; --navy:#1E40AF; --blue:#2563EB;
  /* 背景阶：卡片白 / 页面浅 / 浅蓝底，3 级 */
  --surface:#F8FAFC; --tint:#EEF2FF; --card:#FFFFFF;
  /* 强调三态：亮底用深文字色，深底用亮色 */
  --amber:#F59E0B; --amber-text:#B45309; --amber-on-dark:#FBBF24;
  /* 文字四级：标题 / 正文 / 次级 / 注解 */
  --strong:#0F172A; --ink:#334155; --mid:#475569; --muted:#5A6B80;
  /* 语义色 */
  --danger:#B91C1C; --ok:#047857; --ok-bg:#ECFDF5;
  --line:#E2E8F0;
  --shadow:0 1px 2px rgba(15,23,42,.06);
}
```

**配色职责（60 / 30 / 10）**

| 角色 | 占比 | 用在哪 |
|---|---|---|
| 主色（深蓝） | 约 60% | Hero 渐变、导览条、能力带卡片、CTA、箭头流程条、主标题色 |
| 背景（白 / 浅蓝） | 约 30% | 全部内容区、卡片、章节交替底 |
| 强调（琥珀） | 约 10% | 章节竖线、编号徽章、序号、关键数字、CTA 按钮、时间轴末节点 |

强调色一旦大面积铺开就失去「指路」作用。它的职责是告诉眼睛「这里要看」，不是装饰底色。

## 3. 字号阶梯（px）

| 角色 | 字号 | 字重 | 行高 |
|---|---|---|---|
| 主标题 `h1` | 30 | 700 | 1.32 |
| 章节序号 `.cno` | 24 | 800 | 1 |
| 章节标题 `h2` | 20 | 700 | — |
| 区块标题 `.sec-head b` | 17 | 700 | — |
| 优势卡标题 / CTA 三可 | 14–16 | 700 | — |
| 硬指标标题 | 13 | 700 | — |
| 卡片标题 | 12–12.5 | 700 | 1.4 |
| 正文 / 卡片说明 | 10–11 | 400 | 1.5–1.65 |
| 注解 / 徽章 / 图注 | 9–10 | 500–700 | 1.4 |

794px 宽的图在手机上通常被缩到约 375–414px 显示，实际字号约等于表中的一半。
这就是正文不能低于 10px、标题不能低于 17px 的原因——级差不够，缩放后全糊在一起。
若内容确实更多，优先加章节、不要整体缩字号。

## 4. 卡片规范

```css
.card{
  background:#fff;border:1px solid var(--line);border-radius:9px;
  padding:14px 13px;box-shadow:var(--shadow);
}
```

- 圆角统一在 8–12px 区间：小卡 8–9，大卡 / 容器 10–12。
- 描边 1px，颜色走 `--line` 或主色的极浅变体（如 `#E0E7FF`）。
- 阴影只用 `--shadow` 这一档；长图里卡片成排出现，重阴影会被重复放大成噪音。
- 卡片高度靠内容 + Grid 自动对齐，**不要给文字卡片写死 height**。
- 需要强调归属时，用 `border-left:3px solid var(--ok)` 之类的单侧色条，比整卡换底色更克制。

## 5. 图标规范

```css
.card svg{
  width:26px;height:26px;fill:none;stroke:#60A5FA;
  stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;
}
```

- 全部用内联 SVG，统一 `viewBox="0 0 32 32"`，不引外部图标库、不用 emoji。
- 一整套图标**只用一个描边色**；换色时同步改卡片的半透明描边（如 `rgba(96,165,250,.38)`）。
- 装饰性图标加 `aria-hidden="true"`，避免读屏重复念。
- 图标尺寸 22–26px，配 38px 圆角底色块（背景用 `--tint`）效果最稳。

## 6. 章节头与区块头（重复母题）

```css
/* 章节头：竖线 + 大序号 + 标题 + 右侧注解 */
.chapter-head{display:flex;align-items:baseline;gap:12px;
  border-left:4px solid var(--amber);padding-left:14px}
.chapter-head .cno{font-size:24px;font-weight:800;color:var(--amber-text)}
.chapter-head h2{font-size:20px;color:var(--navy);font-weight:700}
.chapter-head p{font-size:10.5px;color:var(--muted);margin-left:auto}

/* 区块头：编号徽章 + 标题 + 右侧限定语 */
.sec-head{display:flex;align-items:center;justify-content:space-between;gap:12px}
.sec-head em{min-width:26px;height:26px;border-radius:6px;
  background:linear-gradient(135deg,#F59E0B,#D97706);color:#fff;
  font-size:12px;font-weight:700;font-style:normal;display:inline-flex;
  align-items:center;justify-content:center}
.sec-head b{font-size:17px;color:var(--navy);font-weight:700}
.sec-head span{font-size:10px;color:var(--muted);white-space:nowrap}
```

右侧限定语的作用是**给这一块划边界**（「HJ 1480—2026 强制要求」「以当地通知为准」），
不是复述标题。写不出来的话说明这块的范围还没想清楚。

## 7. 徽章 / pill / 数字

```css
.pill{font-size:9.5px;font-weight:700;border-radius:99px;padding:3px 9px;
  white-space:nowrap;display:inline-block}
```

- `white-space:nowrap` 是必需的：徽章一换行，整排卡片的对齐就塌了。
- 大数字（如 `75%`）用 20px / 800 字重 + 强调色，靠 `margin-left:auto` 推到卡片右侧。
- 状态类 pill 用语义色对（`--ok` + `--ok-bg`），不要借用强调色。

## 8. 深色 / 浅色节奏

```
Hero（深蓝渐变）  →  导览条（深）  →  能力带（浅底 + 深色卡）
→  PART 01（白底）  →  PART 02（浅蓝渐变底）  →  CTA（深蓝渐变）  →  Footer（白）
```

- 深色区之间不要连续超过两块，否则整图发闷。
- 章节之间用白底与 `linear-gradient(180deg,#F8FAFC,#EEF2FF)` 轮换，形成纵向段落感。
- Hero 和 CTA 用同一族渐变，首尾呼应；CTA 可以反向或换角度避免完全复制。

## 9. 装饰克制

```css
/* 网格：用 mask 渐隐，不压正文 */
.hero-grid{position:absolute;inset:0;
  background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);
  background-size:30px 30px;
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 30%,#000 80%,transparent);
  mask-image:linear-gradient(90deg,transparent,#000 30%,#000 80%,transparent);
  opacity:.55;pointer-events:none}
/* 强调线：渐隐收尾 */
.hero-quote::after{content:"";display:block;width:140px;height:3px;
  border-radius:2px;margin-top:11px;
  background:linear-gradient(90deg,var(--amber),rgba(245,158,11,0))}
```

装饰一律 `pointer-events:none`、低透明度、放在容器角落或文字背后。
任何装饰都不应该承担「分隔信息」的职责——那是留白和边框的工作。

## 10. 图片处理

```css
.device .img{height:112px;display:flex;align-items:center;justify-content:center;
  padding:10px 16px;overflow:hidden}
.device .img img{max-width:100%;max-height:100%;object-fit:contain}
/* 透明 PNG 的产品占比不同时，按图单独补偿 */
.device .img img[src*="product-bullet.png"]{transform:translateY(-5%) scale(1.62)}
```

- **优先透明 PNG**。带白边、黑边、灰白斜纹底的 JPG 放进浅色卡会形成明显色块，是最高频的观感问题。
- 换图时先确认「产品在整张图里的占比」：从裁切图换成四周留白大的透明图，产品会缩水 30–50%，
  必须用 `transform:scale()` 补偿到与相邻图片视觉体量一致。
- `scale()` 必须配容器 `overflow:hidden`；透明底放大不会露白块，产品若偏画面下方再用 `translateY(-4%~-6%)` 调回。
- 用属性选择器 `img[src*="..."]` 精确命中单张图，不要写到通用 `.img img` 上。
- 证照/标准封面这类**必须保留白底**的图片，给它一个 `--surface` 底的相框容器，让白边看起来是有意的。
- 换素材后全局搜旧文件名，确认 PPT/Word 没有外链到被删除的源文件。

## 11. 打印与导出保色

- `print-color-adjust:exact` 与 `-webkit-print-color-adjust:exact` 同时写，否则 Chrome 导出时深底和渐变会发灰。
- 用 `--force-device-scale-factor=2` 导出，只保留 `@2x` 一张成品，不产出 1x 图。

## 12. 反模式清单

- 每张卡片不同圆角 / 不同阴影 / 手写色值
- 强调色大面积铺底，或同时出现两套强调色
- 图标混用色值、线宽、圆角/直角线帽
- 正文 `white-space:nowrap`（长文案必溢出）
- 文字卡片写死 `height`，或靠负 margin 硬塞
- 图片直接 `width:100%;height:auto`，多张图体量失控
- 透明 PNG 不做占比补偿，或用 `scale()` 却不给容器 `overflow:hidden`
- 用装饰线 / 光晕压住正文，或让装饰承担信息分隔
- 深色区连续三块以上，或全图纯白无节奏
