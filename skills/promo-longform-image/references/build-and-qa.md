# 构建、校验与视觉迭代

## 1. 同源单文件原则

HTML 是唯一源文件，PNG 是它的导出物。不要直接改 PNG，也不要维护「HTML 版」和「设计稿版」两套内容。
所有素材放同目录的 `assets/`，用相对路径引用，方便整包搬走。

文件命名要能被搜索到：源文件用有意义的名字（如 `宣传长图.html`），
构建脚本从 HTML 读取而不是硬编码多份路径；改文件名时全局搜引用（脚本、说明文档、预览地址），
改完必须跑一次导出验证。

## 2. 构建脚本的职责

```
./build.sh           # 只做静态 + 渲染校验，不产出文件
./build.sh --png     # 显式导出 2 倍高清 PNG（唯一图片产物）
```

默认不产出文件很重要：改文案时频繁校验，不该每次都覆盖成品、也不该留下一堆 `1x` 中间图。
导出只保留 `@2x` 一张，旧的 1x 图由脚本清掉。

## 3. 静态检查项

- `src="assets/..."` 指向的素材文件全部存在
- 章节编号连续（提取 `<em>NN</em>`，与 `01…NN` 比对；章节数由内容决定，不写死）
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
5. 再跑一次静态 + 渲染检查。

第一版几乎总能发现问题。若「一次就全对」，通常是没看仔细，而不是真的没问题。

## 7. 跨物料同步

若同一方案还有 PPT / Word，长图改版后按内容类型分三步同步：

- **口径类**（定位句、指标措辞、术语、产品优势）：必须同步到全部材料。
- **结构类**（删章节、能力带、配色、日期收敛）：先判断是不是长图专属的版面优化。
  长图精简掉的指标，详细方案里往往是标准条款，不能跟着删。
- **疑似笔误**：先向用户确认，不要默默把一个可疑数字扩散到三份材料。

同步后重新导出各自的文本快照做 grep 比对，确认旧口径没有残留。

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
python3 scripts/check_longimage.py --file 宣传长图.html --width 794
python3 scripts/check_longimage.py --file 宣传长图.html --width 794 \
  --chapters 7 --png 长图@2x.png
```

`--chapters` 省略时按 HTML 里出现的最大编号自动推断，只校验连续性。
项目若已有定制的 `build.sh`（带特定业务规则），保留它、把通用脚本用于新项目即可。
