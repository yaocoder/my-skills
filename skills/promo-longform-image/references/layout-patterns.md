# 图示化模式库

> 选模式的依据是**内容之间的关系**（并列 / 先后 / 分层 / 对流 / 步骤 / 结论），不是行业。
> 所有片段都沿用 `visual-system.md` 的令牌；类名可改，比例关系不要改。
> 每块之前都配一个统一的 `.sec-head`（编号徽章 + 标题 + 右侧限定语）。

## 1. 等列卡片网格 — 并列要点 / 硬指标

```css
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.card{background:#fff;border:1px solid var(--line);border-radius:9px;padding:14px 13px;box-shadow:var(--shadow)}
.card .idx{display:block;font-size:10px;color:var(--amber-text);font-weight:700;margin-bottom:5px}
.card b{display:block;font-size:13px;color:var(--strong)}
.card span{display:block;font-size:10.5px;color:var(--mid);margin-top:6px;line-height:1.5}
```
```html
<div class="grid4">
  <div class="card"><span class="idx">01</span><b>要点名</b><span>一句可核验的说明</span></div>
  <!-- 4 / 8 / 12 条 -->
</div>
```
易错：卡片写死 `height`；长说明被 `nowrap` 截断；条目数不是列数整数倍留下孤儿卡。

## 2. 横向时间轴 — 时间先后

```css
.timeline{position:relative;display:grid;grid-template-columns:repeat(5,1fr);margin-top:10px}
.timeline::before{content:"";position:absolute;left:6%;right:6%;top:10px;height:2px;
  background:linear-gradient(90deg,#BFDBFE,var(--blue),var(--amber))}
.tp{position:relative;padding-top:30px;text-align:center}
.tp i{position:absolute;top:4px;left:50%;transform:translateX(-50%);
  width:14px;height:14px;border-radius:50%;background:#fff;border:3px solid var(--blue)}
.tp:last-child i{border-color:var(--amber);background:var(--amber)}
.tp b{display:block;font-size:12px;color:var(--navy);font-weight:700}
.tp span{display:block;font-size:10px;color:var(--muted);margin-top:3px}
```
```html
<div class="timeline">
  <div class="tp"><i></i><b>日期</b><span>事件</span></div>
  <!-- 5 个 -->
</div>
```
易错：日期又在别处复述（见「一个信息一个出处」）；节点超过 6 个时字会挤，改成分两行或精简事件名。

## 3. 三列小卡 — 地域 / 多主体并列

```css
.strip3{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-top:16px}
.strip3 div{background:#fff;border:1px solid #E0E7FF;border-radius:8px;padding:12px 13px}
.strip3 b{font-size:11.5px;color:var(--navy);font-weight:700}
.strip3 span{display:block;font-size:10px;color:var(--mid);margin-top:4px;line-height:1.5}
```

## 4. 图文卡 — 依据 / 来源 / 证照

```css
.proof{display:grid;grid-template-columns:186px 1fr;gap:20px;align-items:center;
  background:#fff;border:1px solid #E0E7FF;border-radius:10px;padding:14px 16px}
.proof .cover{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:6px}
.proof .cover img{display:block;width:100%;height:auto}
.proof .meta{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:13px}
.proof .meta div{border-left:2px solid var(--amber);padding-left:9px}
```
图框给一个浅底，让本来就是白底的证照图看起来是「有意装裱」而不是漏了裁边。
右侧属性区放**属性维度**（性质 / 发布单位 / 适用对象），不要重复已在时间轴出现的日期。

## 5. 多列单元格 + 底部注释 — 分层依据

```css
.basis{background:#fff;border:1px solid #E0E7FF;border-radius:9px;padding:16px 18px}
.basis .row{display:grid;grid-template-columns:1.1fr 1fr 1fr 1fr;gap:14px}
.basis .note{font-size:10px;color:var(--muted);margin-top:14px;
  padding-top:12px;border-top:1px solid var(--line);line-height:1.6}
```
底部注释写「以当地主管部门现行通知和联调结果为准」这类边界，避免正文里到处加括号。

## 6. 三列架构桥接 — 两侧系统关系

```css
.arch{display:grid;grid-template-columns:1fr 92px 1fr;align-items:stretch}
.domain{background:#fff;border:1px dashed #BFD4F5;border-radius:10px;padding:11px 12px;
  display:flex;flex-direction:column}
.bridge{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:0 6px}
.bridge .line{width:100%;height:2px;background:linear-gradient(90deg,#93C5FD,var(--blue));position:relative}
.bridge .line::after{content:"";position:absolute;right:-1px;top:-4px;
  border-left:8px solid var(--blue);border-top:5px solid transparent;border-bottom:5px solid transparent}
```
中间 92px 只放协议名 + 箭头 + 一句接入说明。两侧用**虚线框**区分归属，比换底色更清楚。
桥接下方配一段 `.arch-note`（左琥珀竖线）就地写范围边界。

## 7. 三列状态卡 — 覆盖对照

```css
.check-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.check{background:#fff;border:1px solid var(--line);border-left:3px solid var(--ok);
  border-radius:8px;padding:13px 14px}
.check h4{font-size:12.5px;font-weight:700;display:flex;justify-content:space-between;gap:6px}
.check h4 em{font-size:9px;color:var(--ok);background:var(--ok-bg);
  border-radius:99px;padding:2px 7px;font-style:normal;white-space:nowrap}
.check p{font-size:10.5px;color:var(--mid);line-height:1.6;margin-top:8px}
```
正文用「本方案做法｜…」+「落实方式｜…」两段式，先说怎么做再说怎么验证。

## 8. 双卡 + 大数字 — 差异化优势

```css
.adv{margin-top:26px;background:linear-gradient(135deg,#F8FAFC,#EEF2FF);
  border:1px solid #E0E7FF;border-radius:12px;padding:18px 20px}
.adv-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.adv-card{display:flex;align-items:center;gap:12px;background:#fff;
  border:1px solid #E0E7FF;border-radius:10px;padding:14px 16px}
.adv-card .txt{min-width:0}
.adv-card .num{font-size:20px;font-weight:800;color:var(--amber-text);
  white-space:nowrap;margin-left:auto;flex:none}
```
放在覆盖对照之后：先证明达标，再讲超出标准的那部分。

## 9. 三列图文卡 — 产品形态

```css
.devices{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.device{background:#fff;border:1px solid #E0E7FF;border-radius:9px;overflow:hidden}
.device .img{height:112px;display:flex;align-items:center;justify-content:center;
  padding:10px 16px;background:linear-gradient(180deg,#fff,#F8FAFC);overflow:hidden}
.device .img img{max-width:100%;max-height:100%;object-fit:contain}
.device .role{display:inline-block;font-size:9.5px;color:var(--navy);
  background:var(--tint);border-radius:99px;padding:2px 8px}
```
图区等高、图片按视觉体量给不同 `max-height`；换透明 PNG 后按图补 `scale()`（见 visual-system 第 10 节）。

## 10. 箭头流程条 + 指标行 — 步骤

```css
.flow{display:flex;align-items:stretch;margin-top:6px}
.flow .st{flex:1;height:46px;margin-right:-8px;color:#fff;
  background:linear-gradient(135deg,#1E40AF,#2563EB);
  clip-path:polygon(0 0,calc(100% - 12px) 0,100% 50%,calc(100% - 12px) 100%,0 100%,12px 50%);
  display:flex;align-items:center;justify-content:center;font-size:11.5px}
.flow .st:first-child{clip-path:polygon(0 0,calc(100% - 12px) 0,100% 50%,calc(100% - 12px) 100%,0 100%)}
.flow .st:last-child{clip-path:polygon(0 0,100% 0,100% 100%,0 100%,12px 50%);margin-right:0}
.flow .st:nth-child(even){background:linear-gradient(135deg,#15307E,#1E40AF)}
.flow-metrics{display:flex;justify-content:space-between;align-items:center;margin-top:12px;gap:12px}
```
首块去掉左凹口、末块收平口，否则两端会出现不该有的缺口。

## 11. 深色三列 CTA — 结论与行动

```css
.cta{background:linear-gradient(155deg,#2563EB 0%,var(--navy) 48%,var(--navy-ink) 100%);
  padding:34px 40px 38px;color:#fff;position:relative;overflow:hidden}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:22px}
.three div{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);
  border-radius:9px;padding:15px 14px;text-align:center}
.three b{display:block;font-size:16px;color:var(--amber-on-dark);font-weight:700}
.cta-line{display:inline-block;background:var(--amber);color:var(--navy-ink);
  font-size:12px;font-weight:700;padding:9px 22px;border-radius:99px}
```

## 12. 推荐产品清单 — 选型参考 / 型号与核心参数

**触发条件**：用户提供正式产品清单（Excel / 型号表）且明确要求把「产品名称、型号、核心参数」
作为推荐产品加入时使用。默认营销口径不写型号，条件见 `information-architecture.md` 第 9 节。

```css
.reco{background:var(--surface);border:1px solid var(--line);border-radius:10px;
  padding:14px 16px;margin-top:14px}
.reco-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:10px}
.reco-head .k{font-size:9.5px;color:var(--amber-text);font-weight:700;letter-spacing:.5px}
.reco-head b{font-size:13px;color:var(--strong)}
.reco-head .src{font-size:9px;color:var(--muted);white-space:nowrap}
.reco-list{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.reco-item{background:#fff;border:1px solid var(--line);border-left:3px solid var(--amber);
  border-radius:8px;padding:12px 13px;min-width:0}
.reco-item .name{display:block;font-size:12px;font-weight:700;color:var(--strong);line-height:1.45}
.reco-item .model{display:inline-block;margin:7px 0;font-size:10px;color:var(--navy);
  background:var(--tint);border-radius:99px;padding:2px 8px;white-space:nowrap}
.reco-item p{font-size:10px;color:var(--mid);line-height:1.6;margin:0}
.reco-note{font-size:9px;color:var(--muted);margin-top:10px;line-height:1.5}
```
```html
<div class="reco">
  <div class="reco-head">
    <div><span class="k">推荐产品</span><b>型号与核心参数</b></div>
    <span class="src">来源：××产品清单 20261206</span>
  </div>
  <div class="reco-list">
    <div class="reco-item"><span class="name">400 万对讲筒型网络摄像机（POE 版）</span>
      <span class="model">JVS-BS104DM-HJ</span><p>核心参数原文…</p></div>
    <!-- 3 款；2 / 4 / 6 款时改 2 列或 3×2，别留孤儿卡 -->
  </div>
  <div class="reco-note">仅作选型参考，不构成规格或供货承诺；产品图仅作形态示意。</div>
</div>
```

要点：

- 卡片三段式「名称 → 型号胶囊 → 参数」，参数照抄清单原文，不改写为已实现能力。
- 型号用 `nowrap` 胶囊，卡片加 `min-width:0`；长型号串加 `overflow-wrap:anywhere` 防撑破。
- 标准号 / 长数字别落在段落末尾：`HJ 1480—2026` 被折成孤字行是最常见的返工点，
  把它移到句首并重新裁切局部复验（见 `build-and-qa.md` 第 6 节）。
- 不写价格、数量、交期；来源与免责必须和型号同屏出现，别只放 Footer。
- 与 PPT / Word 使用**完全相同的三列文本**，HTML 是唯一事实源。

## 通用易错点

- 所有 `gap` 用同一个值族（8 / 10 / 12px），不要每个块自创间距。
- 区块之间用 `margin-top:26–28px` 形成统一段落间隔。
- 每个块都要有「标题 + 内容 + 边界/注解」三层，纯卡片堆叠会让长图失去导航感。
- 新增块先复用现有令牌与卡片，再考虑要不要新 CSS；新规则超过约 10 行通常说明模式选错了。
