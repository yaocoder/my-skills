# 构建、校验与视觉迭代

## 1. 同源单文件原则

HTML 是唯一源文件，PNG 是它的导出物。不要直接改 PNG，也不要维护「HTML 版」和「设计稿版」两套内容。
所有素材放同目录的 `assets/`，用相对路径引用，方便整包搬走。

文件命名要能被搜索到，优先用简短英文名（如 `onepager.html`），避免中文文件名带来的 URL 编码与脚本转义问题。
构建脚本从 HTML 读取而不是硬编码多份路径；改文件名时全局搜引用（脚本 `SRC`、说明文档、预览地址），
改完必须实测一次预览 URL 并跑一次导出验证。

### 本地预览（Python 静态服务器）

```bash
cd 方案输出 && python3 -m http.server 8899
```

- 根路径 `http://localhost:8899/` 直达需要目录下存在 `index.html`。
- 源文件叫 `onepager.html` 这类自定义名时，根路径只会显示目录列表，
  预览必须用完整路径 `http://localhost:8899/onepager.html`；也可以另放一个只做跳转的 `index.html`。
- 中文文件名并非不能访问，但需要 URL 编码；实测一次 `curl -I` 确认 HTTP 200，不要凭印象判断。
- 改文件名后同步：`build.sh` 的 `SRC`、说明文档里的路径、用户手上的预览地址，三者都要改。

## 2. 构建脚本的职责

```
./build.sh           # 只做静态 + 渲染校验，不产出文件
./build.sh --png     # 显式导出 2 倍高清 PNG（唯一图片产物）
```

默认不产出文件很重要：改文案时频繁校验，不该每次都覆盖成品、也不该留下一堆 `1x` 中间图。
导出只保留 `@2x` 一张，旧的 1x 图由脚本清掉。
用户说「导出高清图 / 删除之前的」时，还要在导出成功后删除交付目录里**其他历史 PNG**，
并核对目录只剩一张 `@2x.png`、尺寸为 `宽度×2` 与 `高度×2`；删之前先确认旧图没有被 PPT / Word 外链引用。

## 3. 静态检查项

- `src="assets/..."` 指向的素材文件全部存在
- 章节编号连续（提取 `<em>NN</em>`，与 `01…NN` 比对；章节数由内容决定，不写死）
  —— 期望序列按 `len(nums)` 自动推断，不要写 `range(1,8)` 这类常量；
  定制 `build.sh` 若含业务规则，也要用同样的自动推断，或把常量列入「改章节时必改」清单
- 无分页 / 双面残留：`@page`、`class="page"`、`正面|反面|承上页|接反面|承接正面`
- Hero 数量为 1；章节分组数量与导览条一致
- 内容图片都有 `alt`；装饰 SVG 有 `aria-hidden`

## 4. 渲染检查项（Chrome 无头）

用注入脚本把指标写进 DOM，再 `--dump-dom` 读回来，比解析截图可靠：

```js
window.addEventListener('load',function(){
  var l=document.querySelector('.long');
  var imgs=[].slice.call(document.images);
  var broken=imgs.filter(function(i){return !i.complete||i.naturalWidth===0})
                 .map(function(i){return i.getAttribute('src')});
  var over=[].slice.call(l.querySelectorAll('*'))
              .filter(function(e){return e.getBoundingClientRect().right>794.5}).length;
  document.body.setAttribute('data-metrics',
    JSON.stringify({h:l.offsetHeight,over:over,imgs:imgs.length,broken:broken}));
});
```

判定：横向溢出必须为 0；`broken` 必须为空；高度落在合理区间（如 1500–6000px）。
注入文件写在源 HTML 同目录，用完立刻删除，不要留在项目里。

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=794,1200 \
  --virtual-time-budget=4000 --dump-dom "file://$(pwd)/.check-tmp.html"
```

## 5. 导出

按**真实高度**设窗口，避免底部留白或裁切：

```bash
"$CHROME" --headless=new --disable-gpu --hide-scrollbars \
  --window-size=794,${HEIGHT} --force-device-scale-factor=2 \
  --screenshot="$OUT" --virtual-time-budget=4000 "file://$(pwd)/$SRC"
```

macOS 若没有 LibreOffice，也不影响——长图链路只依赖 Chrome。
`print-color-adjust:exact` 必须在 CSS 里，否则深底渐变会发灰。

## 6. 视觉迭代循环（不可省）

静态与渲染检查只能证明「没坏」，不能证明「好看」。至少跑完一轮：

1. 按真实高度截整图。
2. 注入坐标探针，取出各区块的 `top/bottom`，用 PIL 裁剪局部放大看。
3. 重点检查：长文案折行、卡片对齐、图片视觉体量、文字是否被裁、装饰是否压正文、间距是否均匀。
4. 修完**复验受影响的区块**——一次修改常带出新问题。
   推荐产品参数里若含标准号 / 长数字，重点看有没有被折成孤字行。
5. 再跑一次静态 + 渲染检查。

第一版几乎总能发现问题。若「一次就全对」，通常是没看仔细，而不是真的没问题。

## 7. 跨物料同步

若同一方案还有 PPT / Word，长图改版后按内容类型分三步同步：

- **口径类**（定位句、指标措辞、术语、产品优势、推荐产品名称 / 型号 / 核心参数）：必须同步到全部材料，
  以长图 HTML 为**唯一事实源**逐字照搬，不在下游改写或补充。
- **结构类**（删章节、能力带、配色、日期收敛）：先判断是不是长图专属的版面优化。
  长图精简掉的指标，详细方案里往往是标准条款，不能跟着删。
- **疑似笔误**：先向用户确认，不要默默把一个可疑数字扩散到三份材料。

### 推荐产品同步落地清单

1. 从清单读取（旧版 `.xls` 是 OLE/CDF 格式，用 `xlrd`；`.xlsx` 用 `openpyxl`，后者读不了 `.xls`），
   抽取「产品名称 / 产品型号 / 产品描述（核心参数）」三列，先与长图 HTML 对齐。
2. **PPT**：复制既有页面的背景 / 装饰 / logo 新增一页，用文本框 + 圆角卡片放三款产品；
   把新页的 slide id 插到目标位置，并重排后续页码（`%02d`），检查相邻页内容与分页。
3. **Word**：在「主要设备形态」对应章节之后插入新小节（如 `6.2 推荐产品型号与核心参数`），
   用三列表格承载，表头与 HTML 一致；确认新表格落在下一章之前。
4. 三份材料都不写价格与数量，都保留「仅作选型参考，不构成规格或供货承诺」。
5. **Office 占用**：写回前检查 `~$...pptx` / `~$...docx` 锁文件；若文件正被打开，
   先确认无未保存修改（macOS 可用 `osascript` 读 PowerPoint 的 `saved` 状态）再保存关闭，
   完成后重新打开，避免覆盖用户手动改过的内容。
6. 没有 LibreOffice 时无法逐页渲染，用 `python-pptx` 几何边界、`python-docx` 表格 / 图片计数、
   `zipfile -t`、media 可解码、文本快照 grep 替代，并在交付说明里建议用户在 Office 中目视分页。
7. 同步后重新导出各自的文本快照做 grep 比对，确认旧口径没有残留。

## 8. 素材清理纪律

- 换图时先全局搜旧文件名，并确认 PPT / Word 的图片是**内嵌**而非外链到 `assets/`。
- 删除源文件前先备份到项目外的临时目录；删除后跑一次渲染检查确认图片仍能加载。
- 未被任何文档引用的旧素材及时清掉，避免 `assets/` 里堆同名的 `crop / web / png` 三兄弟。
- 生成的截图、脚本、文本快照放系统临时目录，不要污染交付目录；
  备份保留到新版确认无误后再清。

## 9. 用通用脚本

`scripts/check_longimage.py` 把上面的静态检查、渲染检查、2x 导出合成一条命令，
不依赖具体行业内容或章节数：

```bash
python3 scripts/check_longimage.py --file onepager.html --width 794
python3 scripts/check_longimage.py --file onepager.html --width 794 --png 长图@2x.png
```

`--chapters` 省略时按 HTML 里出现的编号自动推断连续性，只在需要额外核对总章节数时才传。
项目若已有定制的 `build.sh`（带特定业务规则），可以保留，但要把「文件名、章节数、编号期望值」
改成自动推断或显式配置项；硬编码值在增删章节、改文件名时最容易被漏改。
把通用脚本用于新项目，或作为定制脚本改版后的第二道校验。
