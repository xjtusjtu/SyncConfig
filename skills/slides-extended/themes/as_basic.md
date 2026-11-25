# Slides Extended Theme: AS_basic

Brief entry for the vault AS_basic / AS_red / AS_blue / AS_SJTU theme stack. Assumes generic Slides Extended syntax from [SKILL.md](../SKILL.md).

## When to Read

Load this file when:

- User loads [`assets/css/AS_basic.css`](../assets/css/AS_basic.css) (with or without `AS_red` / `AS_blue` / `AS_SJTU`)
- User asks for SJTU nav decks, `ASTp-nav-*` templates, or group-meeting presentation styling
- User needs slide classes: `academia`, `fancy-ol-*`, `fglass`, `list-grid`, `list-flex-*`, `list-card-grid`, `grid-align-restore`, `scrollbox-*`, `gallery`, `on-light-bg`, etc.
- Parent `slides-extended` skill delegates via Theme Extensions

Then **lazy-load** the vault references below for full docs and copy-paste examples.

## CSS Load Order

Register in the frontmatter `remoteCSS:` array. Use the **jsDelivr URLs** below. The corresponding `raw.githubusercontent.com` URLs return `Content-Type: text/plain` and did not render as stylesheets in Obsidian's WebView in testing. (Remote URLs go in `remoteCSS:`; the `css:` array is for vault-local files only.)

**Red theme** — use `AS_red.css`; **blue** — swap in `AS_blue.css` (**not both**).

```yaml
remoteCSS:
  - https://cdn.jsdelivr.net/gh/xjtusjtu/SyncConfig@main/skills/slides-extended/assets/css/AS_basic.css
  - https://cdn.jsdelivr.net/gh/xjtusjtu/SyncConfig@main/skills/slides-extended/assets/css/AS_red.css    # OR .../AS_blue.css
  - https://cdn.jsdelivr.net/gh/xjtusjtu/SyncConfig@main/skills/slides-extended/assets/css/AS_SJTU.css   # optional — auto SJTU backgrounds
```

Local alternative: copy `assets/css/` into the vault and use the `css:` array with vault-relative paths instead. If jsDelivr cannot be reached, this local approach avoids remote loading and MIME-type issues.

| File | Role |
|:-----|:-----|
| [`../assets/css/AS_basic.css`](../assets/css/AS_basic.css) | Layout, typography, header/footer, tables, lists, scrollbox, images |
| [`../assets/css/AS_red.css`](../assets/css/AS_red.css) | Red `:root` color tokens |
| [`../assets/css/AS_blue.css`](../assets/css/AS_blue.css) | Blue `:root` color tokens + `filter` tint on `AS_SJTU.css` backgrounds |
| [`../assets/css/AS_SJTU.css`](../assets/css/AS_SJTU.css) | Auto backgrounds — first slide `SJTU-cover-bg.svg`, others `SJTU-bg1.svg` |

When `AS_SJTU.css` is loaded, **omit** frontmatter `bg:` and slide `bg="..."`. Omit `AS_SJTU.css` if you need per-slide custom backgrounds.

Recommended frontmatter for SJTU nav decks:

```yaml
---
width: 1920
height: 1080
theme: white
center: false
remoteCSS:
  - https://cdn.jsdelivr.net/gh/xjtusjtu/SyncConfig@main/skills/slides-extended/assets/css/AS_basic.css
  - https://cdn.jsdelivr.net/gh/xjtusjtu/SyncConfig@main/skills/slides-extended/assets/css/AS_red.css
  - https://cdn.jsdelivr.net/gh/xjtusjtu/SyncConfig@main/skills/slides-extended/assets/css/AS_SJTU.css
---
```

## AS_basic.css Section Map

Source: `../assets/css/AS_basic.css`. Read the CSS file for selectors; use this table to pick slide classes.

| Section | Lines (approx.) | Capability | Slide class / usage |
|:--------|:----------------|:-----------|:--------------------|
| §0 Tokens | 35–109 | Fonts, `--list-*` / `--list-card-*` variables | `:root` (in CSS, not markdown) |
| §1 Slide shell | 111–117 | Global left text-align | default with `center: false` |
| §2 Typography | 119–166 | Headings / links / caption | `#` cover only; body slides use `##` / `###` |
| §3 Layout | 168–1167 | `ltBlock`, **panel `cols-*`/`rows-*`**, `grid-align-restore`, **`list-grid`** (~491), `list-flex-*`, **`list-card-grid`** (~714), `g-columns` | see [Panel layouts](#panel-layouts), [List grid columns](#list-grid-columns), [List card grid](#list-card-grid) |
| §4 Lists | 1168–1194 | Generic nested ul/ol indent; `.steps` | default list styling |
| §5 Code & math | 1195–1215 | Code block / math layout | — |
| §6 Blockquote / callout | — | Blockquote, mark; callout `data-type` modifiers `blank` / `notitle` / `noborder` | see vault `AS_Callouts.md` |
| §7 Adaptive text | — | Auto via `has-light-background` / `has-dark-background` (body or section) | set by reveal/bg; not manual slide classes |
| §8 Tables | — | `.academia`, `.table-fit` (§8.1) | `class="academia"` |
| §9 Header/Footer | — | `::: header` (p+ul), `::: footer` (3 li); nav-shell body grid **`as-body`** | ASTp-nav templates |
| §9.4 Split scroll | — | Split + scrollbox height chain | pair with `scrollbox-*` in columns |
| §9.5 Scroll | — | `scrollbox`, `scrollbox-x`, `scrollbox-y` | element annotation or `<div class="scrollbox-x">` |
| §9.6 Gallery | — | **`gallery`** — horizontal strip of img / mermaid / svg / etc. (independent of `scrollbox-*`) | `::: <!-- element class="gallery" -->` or `<div class="gallery">` |
| §10 Images | — | `.image-container` framed strip | HTML `<div class="image-container">` |
| §11 Form controls | 2345–2419 | Styled checkboxes | native `<input type="checkbox">` / `- [ ]` |
| §12 Footnotes | 2420–2544 | `sup` counter badges | `[^1]` footnotes; cross-slide numbering is a known issue |
| §13 Fancy lists | 2545–2686 | `fglass`, `fancy-ol-sq`, `fancy-ol-ci` | `class="fglass fancy-ol-sq"` (combinable) |
| §15 Cover | 2687–2811 | `cover` — strip heading pseudo-elements; title/subtitle colors | `class="grid-align-restore cover"` + `AsTp-Cover` |
| §16 Transition | — | `trans_a` / `trans_b` + `block.ldiv` / `block.rdiv`; no template | `trans_a` vertical line; `trans_b` image clip + transparent gap + accent line/triangle |
| §14 Local adaptive | 2921–end | `on-light-bg`, `on-dark-bg` nested text | wrap block: `<div class="on-dark-bg">` |

### Heading styles

`AS_basic.css` 提供与 Marp 同名的可选标题方案，通过 Slides Extended 的页面注解启用：

```markdown
<!-- slide class="fancyhead_1r fadehead" -->

## 页面标题

### 分节标题

#### 细节标题
```

| 页面 class | 装饰 |
|:-----------|:-----|
| `fancyhead_1` | `h1` 居中短下划线；`h2` 井号和细线；`h3` 竖条；`h4` 方框；`h5` / `h6` 级别标签 |
| `fancyhead_2` | `h1` 左对齐短下划线；`h2` 淡细线；`h3` 圆点；更低级别保持原样 |
| `fancyhead_1r` | 页面有 `h2` 时，`h2` / `h3` / `h4` 依次为短线、竖条、方框；否则使用 `h3` / `h4` / `h5` |
| `fadehead` | 标题文字逐级渐淡，可与上述任一方案组合 |

保留 AS 的字体与字号；装饰方案替换当前页默认的 `h2` 粗下划线。未启用的页面保持原样；`cover`、`trans_a`、`trans_b` 页面排除这些标题方案。

配色复用现有的 `--r-strong-color`、`--r-heading-color` 及深浅背景变量；`--as-fancyhead-accent` 和 `--fadehead-base` 随背景作用域切换。细线和渐淡文字通过透明混色与实际背景融合，不新增固定色值。

短下划线比例可通过 `--fancyhead-underline-width` 调整：`fancyhead_1` / `fancyhead_2` 默认 60%，`fancyhead_1r` 默认 30%。相对层级方案假定标题连续，页眉、页脚中的标题也会参与 `h2` 判断。

同一标签的多个 class 必须合并在一个属性中，例如 `class="focus-box fragment"`；重复写两个 `class` 可能导致其中一组样式丢失。

示例 → [[AS_Basic Showcase#标题样式]]。

### Adaptive heading gap

加载 `AS_basic.css` 后，纵向 Flex 内容区的起始标题默认使用弹性留白，**无需额外页面或元素 class**。空间充足时取上限 48px，正文增多时逐渐收缩，到下限 12px 后停止；不改变标题字号或装饰：

```markdown
<!-- slide class="fancyhead_1" -->

## 页面标题

正文内容。
```

两个非颜色变量控制上下限，可在自定义 CSS 中统一调整：

```css
:root {
  --as-heading-gap-min: 12px;
  --as-heading-gap-max: 48px;
}
```

这里使用有上下限的 Flex 弹性留白，不依赖窗口尺寸推测正文高度。为保证间隔不叠加，会清除参与调整的标题自身下外边距，以及紧随元素的上外边距；标题与正文原有顺序不变。

支持普通页面、导航正文、原生 Grid 生成的纵向 Flex 容器、模板槽 `.block`，以及 `ldiv` / `mdiv` / `rdiv` / `tdiv` / `bdiv` 子区。每个区块以自身可用高度独立计算，覆盖作为其**首个元素的 `h1`–`h6`**；首个标题后必须还有正文元素。原本是普通块的模板槽和文字子区会建立纵向 Flex 布局，使内部标题也能参与分配。

`cols-*` / `rows-*` 的 Grid 父容器继续使用自己的轨道间距，不插入 Flex 留白；内部文字子栏仍会自动调整。横向 Flex、页眉页脚、封面和过渡页保留原布局。一个内容区中途出现的后续小标题不会被重新排序或额外分配弹性留白；需要独立调整时，将该段组织成自己的内容块。

有明确高度或被父布局拉伸的子区可以按剩余高度收缩；仅随内容增高的区块没有固定的空间预算，通常使用留白上限。该规则不能检测绝对定位内容或图片内部的视觉空白；与会主动填满剩余高度的滚动区组合时，也不保证先压缩留白再开始滚动。留白达到下限仍放不下时，需要精简正文、拆页或滚动，不会继续缩小字号。

旧页面上的 `heading-gap-auto` class 已不再需要，保留也不会改变默认行为；示例 → [[AS_Basic Showcase#标题后的弹性留白]]、[[AS_Basic Showcase#分栏内部的标题也会自动调整]]。

### Panel layouts

Marp-compatible **CSS path** (`AS_basic.css` §3.x): slide class + `::: block` + `<!-- element class="ldiv" -->`. Grid host = bare `section > div` or nav `div.as-body`. Heights: **heading / top = `auto`**; **`cols-*` column band = `auto`** (row height = tallest panel); whole `cols-*` block **vertically centered** (AS align=`left`); **`rows-*` bottom or left+right fill = `1fr`**.

| Slide class | Areas |
|:------------|:------|
| `cols-2` | heading + left/right (`auto`, equal = max content) |
| `cols-3` | heading + left/middle/right (`auto`, equal = max content) |
| `cols-2-73` / `64` / `37` / `46` | heading + proportional columns (`auto` band) |
| `rows-2` | heading + top (`auto`) + bottom (`1fr`) |
| `rows-1-2` | heading + top (`auto`) + left/right (`1fr`) |
| `rows-2-1` | heading + left/right (`auto`) + bottom (`1fr`) |

Panel classes: `ldiv` `rdiv` `mdiv` `tdiv` `bdiv`. **Do not** use `::: left` without a template. `ASTp-grid-rows-*` / `ASTp-nav-grid-rows-1-2` removed — use these classes (+ `ASTp-nav-shell` for nav). Column templates: `ASTp-grid-cols*` / `ASTp-grid-lr`. Demo → `AS_Basic Showcase.md`.

### Transition pages

过渡页由 `AS_basic.css` §16 直接提供两栏布局，使用 `trans_a`（中线）或 `trans_b`（斜边图片与主题色装饰），无需 `template=` 或 `grid-align-restore`：

```markdown
<!-- slide class="trans_b" -->

::: block

# 章节标题

::: <!-- element class="ldiv" -->

::: block

![[章节配图.png]]

::: <!-- element class="rdiv" -->
```

`ldiv` 放标题与正文，`rdiv` 放图片；两栏保持原布局的 45% 宽度、5% 中缝及 5% 右侧留白，左栏内容垂直居中。`trans_b` 的右图自动铺满裁剪区域，使用 `object-fit: cover`，无需手写高度。间隔透出页面背景；装饰颜色沿用 `--as-trans-divider-color` / `--as-trans-accent`。

斜边参数沿用 `--as-trans-b-base-span`、`--as-trans-b-band-width`、`--as-trans-b-shift`、`--as-trans-b-center-line-width`。旧 `ASTp-grid-lr` 写法仍兼容，新页面使用上述普通分块。示例 → [[AS_Basic Showcase#过渡页]]。

### grid-align-restore

Plugin injects `align-items: start` on all grids when `center: false`, overriding template `align="center"`. Add slide class on cover and TOC:

```markdown
<!-- slide id="0" class="grid-align-restore cover" template="[[AsTp-Cover]]" -->
```

CSS rule (do not duplicate inline):

```css
.reveal .slides section.grid-align-restore div {
    align-items: unset !important;
}
```

Details → [P_obsidian-slides-extended.md](../references/P_obsidian-slides-extended.md).

### List grid columns

CSS source: [`../assets/css/AS_basic.css`](../assets/css/AS_basic.css) lines ~491–524 (modifiers ~518–524). Reference: [css_AS_Grid Listi网格列表.md](../references/css_AS_Grid%20Listi网格列表.md). Demo → [showcase/AS_Basic Showcase.md](../showcase/AS_Basic%20Showcase.md) §列表分列.

Use slide class **`list-grid`** (+ `list-grid--*` ratio modifiers) to split a list into columns. **Do not** use `<split wrap>` inside ASTp templates — each `::: 槽` becomes one `div.block`; see [AS-Templates.md](../references/AS-Templates.md).

> **DOM paths**（`AS_basic.css`）：无模板 `section > div > ul|ol`；模板槽 `> div > .block > ul|ol`；nav-shell 正文 `div.as-body > ul|ol`（模板 `<grid class="as-body">`）。`<% content %>` 为占位符，**不**对应任何 CSS class。

| Modifier class | Grid columns |
|:---------------|:-------------|
| *(none — `list-grid` only)* | 2 × `1fr` |
| `list-grid--1-2` | `1fr 2fr` |
| `list-grid--2-1` | `2fr 1fr` |
| `list-grid--3` | 3 × `1fr` |
| `list-grid--1-2-1` | `1fr 2fr 1fr` |
| `list-grid--1-1-2` | `1fr 1fr 2fr` |
| `list-grid--2-1-1` | `2fr 1fr 1fr` |
| `list-grid--4` | 4 × `1fr` |

Multiple classes on one slide (space-separated):

```markdown
<!-- slide class="fglass list-grid fancy-ol-sq" -->

## Section title

1. Item one
2. Item two
3. Item three
4. Item four
```

Combine with §13 fancy list classes (`fglass`, `fancy-ol-sq`, `fancy-ol-ci`) for Marp Antai-style panels. See `Advanced Slides 技巧汇总（官方文档补充）.md`.

**Element class `g-columns`** — two-column grid for **any block content** (not list-specific). Close a `::: block` with element annotation:

```markdown
::: block

![|400](image-a.png)
![|400](image-b.png)

::: <!-- element class="g-columns" -->
```

Reference: [css_AS_任何内容服从两列网格布局.md](../references/css_AS_任何内容服从两列网格布局.md).

### Card title fitting

`list-cards` 的 `card-title-body` 与 `card-custom-title-body` 标题默认在可读下限和原字号之间适配文字长度：能放下时保留较大字号，空间不足时缩小，到下限后仍放不下才换行。默认正文字号为 30px 时，标题下限为 33px，上限为 54px。

`--list-title-min-font-size` 控制标题下限，默认是正文字号的 1.1 倍；现有 `--list-title-font-size` 控制标题上限。可在页面或卡片块的 `style` 中覆盖这两个变量。正文继续使用 `--list-body-font-size`，不会跟着标题缩放；自定义符号的字号也保持原有设置。

支持原生 `text-fit` 的内核按文字实际长度适配，无需 JavaScript；不支持时回退为卡片宽度驱动的有界字号，此时不会逐个测量标题长度。两种路径都保留下限和正常换行。

`list-body-markers-native` 保留正文的原生无序或有序标记，并使用悬挂缩进：续行与首行文字对齐，不回到项目符号左侧；带段落和嵌套的列表同样适用。默认隐藏正文标记时不增加这段缩进。

### List card grid

CSS source: `../assets/css/AS_basic.css` lines ~714–1166. Demo → [showcase/AS_Basic Showcase.md](../showcase/AS_Basic%20Showcase.md) §卡片矩阵.

Use slide class **`list-card-grid`** (+ column modifiers `--3` / `--4` + style modifiers) for R×C card matrices. Each top-level list item is one card; rows auto-wrap by item count. Default is **2 columns** (no `--2` class).

> **列 vs 行（容易混）** — **列数由 class 决定，行数由条目数决定**：
> - 列数：`list-card-grid` = 2；`--3` = 3；`--4` = 4。
> - 行数：自动换行 = ⌈条目数 ÷ 列数⌉，**class 不控制行数**；同样的 class，条目数不同则行数不同。
> - 因此**标题只写列数**（“3 列”），行数是条目数的结果，写在正文里说明。

> **DOM paths** — same as [List grid columns](#list-grid-columns): `section > div > ul|ol`; template slot `> div > .block > ul|ol`; nav-shell `div.as-body > ul|ol`.

| Modifier | Effect |
|:---------|:-------|
| `list-card-grid` | Base — default **2 columns** |
| `list-card-grid--3` / `--4` | Explicit 3 or 4 columns |
| `list-card-grid--icon` | Unordered — top-level symbol/emoji; nested **bold** = title, plain = body |
| `list-card-grid--ordered` | Ordered — left `01`/`02` counter; use `ol` |
| `list-card-grid--tint` | Pastel background per card (4-color cycle) |
| `list-card-grid--inline` | Marker and title same line; nested list flush with marker |
| `list-card-grid--badge` | Top-centered **hollow ring** on card edge; nested title + body centered |
| `list-card-grid--accent-odd` / `--accent-even` | Top bar color; combine both for row alternation (pair with default 2-col or `--3`; cycle = 4n for 2 cols, 6n for `--3`, i.e. **alternation is per row**) |

**Writing conventions**

| Pattern | Markdown structure |
|:--------|:-------------------|
| `--ordered` (default) | Top-level `**Title**` + nested bullet lines |
| `--icon` | Top-level `- ✓` (or emoji) + **blank line** + nested `**Title**` / body |
| `--badge` | Top-level emoji + **blank line** (→ `<p>`) + nested `**Title**` / body; or emoji as 1st nested li |
| `--inline` + `--ordered` | Top-level `**Title**` + single nested line (title beside counter) |

```markdown
<!-- slide class="list-card-grid list-card-grid--icon" -->

### Card grid with icon marker

- ✓

	- **可用性**
	- 用户能否完成核心任务？
	- 界面提示是否清晰？
```

Combine modifiers on one slide (space-separated), e.g. `list-card-grid list-card-grid--3 list-card-grid--ordered list-card-grid--inline list-card-grid--accent-odd list-card-grid--accent-even`.

## SJTU Nav Deck Structure

```
cover (AsTp-Cover, id="0", class="grid-align-restore cover")
→ TOC (ASTp-toc-a, optional)
→ chapter break (`trans_a` / `trans_b` + `block.ldiv` / `block.rdiv`, optional)
→ body (ASTp-nav-shell or ASTp-nav-grid-*)
→ closing (ASTp-lastpage)
```

Assign anchors: `<!-- slide id="c-1" ... -->`. Highlight current chapter: `==[章节名](#c-N)==`.

> [!tip] 轻量替代：原生 `<nav>` 章节栏
> 不想引入 `AS_basic.css` + `ASTp-nav-*` 模板时，可在正文里直接写一条 HTML 导航栏（当前章节 `<strong>`，其余 `<a href="#id">`），reveal.js 会按 slide id 跳转 → [AS_Section Nav Bar.md](../references/AS_Section%20Nav%20Bar.md)。

### Header: p + ul

```markdown
::: header
[Deck Short Title](#0)

- [Chapter 1](#c-1)
- ==[Chapter 2](#c-2)==
- [Chapter 3](#c-3)
:::

::: footer
- Presenter / Project
- Deck short title
- Date
:::
```

`p` = left title link; `ul` = right chapter nav. **Do not** use a single `ul` with first `li` as title.

### Nav templates

| Template | Body layout |
|:---------|:--------------|
| `ASTp-nav-shell` | Full-width content |
| `ASTp-nav-grid-lr` | 50/50 `::: left` / `::: right` |
| `ASTp-nav-grid-cols2-64` | 55/40 columns |
| `ASTp-nav-grid-tb` | Top / bottom |
| `ASTp-nav-shell` + `class="rows-1-2"` | Nav + CSS 上+左右（替代已删 `ASTp-nav-grid-rows-1-2`） |

Per-slide: `<!-- slide id="c-2" template="[[ASTp-nav-shell]]" class="academia" -->` — no `defaultTemplate`.

### Slide classes (quick ref)

| Class | Effect |
|:------|:-------|
| `cover` | Cover title style; removes all heading `::before`/`::after` |
| `trans_a` | CSS left/right blocks (`ldiv` / `rdiv`) + center vertical divider; no template |
| `trans_b` | CSS left/right blocks + full-height image clip, transparent gap, accent line and right triangle; no template |
| `academia` | Academic table borders/shadows |
| `fancy-ol-sq` | Square numbered list markers |
| `fancy-ol-ci` | Circular numbered list markers |
| `fglass` | Frosted-glass list panel (combine with `fancy-ol-*`) |
| `grid-align-restore` | Restore grid alignment under `center: false` |
| `list-grid` | CSS Grid on slide list — default 2 columns; pair with `list-grid--*` modifiers |
| `list-grid--1-2` / `list-grid--2-1` | 2-column list, unequal width (with `list-grid`) |
| `list-grid--3` (+ `--1-2-1`, `--1-1-2`, `--2-1-1`) | 3-column list ratios (with `list-grid`) |
| `list-grid--4` | 4 equal columns (with `list-grid`) |
| `list-flex-row` | Horizontal flex step list with fragment highlight (element or slide) |
| `list-flex-col` | Vertical flex step list with fragment highlight |
| `list-flex-step` | Horizontal ordered step cards (`01`/`02` counter) |
| `list-card-grid` | Card matrix base — default **2 columns**, rows auto-wrap |
| `list-card-grid--3` | **3 columns** (e.g. 6 items → 2×3, 9 items → 3×3) |
| `list-card-grid--4` | **4 columns** |
| `list-card-grid--icon` | Unordered card grid — top-level symbol/emoji (blank line before nested list); nested **bold** = title, plain = body |
| `list-card-grid--ordered` | Ordered card grid with left counter (with `list-card-grid`, use `ol`) |
| `list-card-grid--tint` | Pastel background per card (4-color cycle, any grid size) |
| `list-card-grid--inline` | Title beside marker (same size); nested list flush with marker start |
| `list-card-grid--badge` | Top-centered emoji **hollow ring** on card edge; nested **title** + body centered. Emoji line needs blank line before nested list (→ `<p>`), or put emoji as 1st nested li |
| `list-card-grid--accent-odd` | Top bar primary color; alone → all cards same color |
| `list-card-grid--accent-even` | Top bar alt color; alone → all cards same color |
| `list-card-grid--accent-odd` + `list-card-grid--accent-even` | Top bar alternates by row — pair with default 2-col or `--3` |
| `g-columns` | Element class — 2-column grid for arbitrary block content |
| `cols-2` / `cols-3` / `cols-2-73|64|37|46` | Panel layout — heading + columns (`ldiv`/`rdiv`/`mdiv`) |
| `rows-2` / `rows-1-2` / `rows-2-1` | Panel layout — top/bottom / 上+左右 / 左右+下 |
| `ldiv` `rdiv` `mdiv` `tdiv` `bdiv` | Panel element classes (on `::: block` or `<div>`) |
| `gallery` | Horizontal strip (img / mermaid / svg / …); independent of `scrollbox-*` — [[AS-Scrollbox#gallery]] |
| `has-light-background` / `has-dark-background` | Auto text palette (body or section) — set by reveal / `bg`, not hand-authored slide classes |
| `on-light-bg` / `on-dark-bg` | Manual local adaptive text on nested block |

## Scrollbox (summary)

Wide/long tables in `::: left` / `::: right` slots — read full note before writing.

| Class | Scroll direction | Typical use |
|:------|:-----------------|:------------|
| `scrollbox` | Both | Code blocks, mixed content |
| `scrollbox-x` | Horizontal | Wide `.academia` tables |
| `scrollbox-y` | Vertical | Long result tables |
| `gallery` | Horizontal strip | img / SVG / mermaid corridor; **not** combined with `scrollbox-x` |

- **A.** Close slot: `:::  <!-- element class="scrollbox-x" -->` or `::: <!-- element class="gallery" -->`
- **B.** Wrap content: `<div class="scrollbox-y">` / `<div class="gallery">` inside slot

Do **not** nest `::: block` inside `::: left` — content falls into `<% content %>`. Full gallery note → vault `AS-Scrollbox.md` § gallery. Do **not** use callout `nowrap` for multi-line images (parser truncates) — see `AS_Callouts.md`.

## Layout Selection (non-nav)

```
AsTp-Cover → ASTp-toc-* → trans_a / trans_b (CSS class + block.ldiv / block.rdiv)
→ columns: ASTp-grid-cols* OR slide class cols-* + block
→ rows-*: slide class only (`rows-2` / `rows-1-2` / `rows-2-1`; nav → shell + class)
→ ASTp-lastpage
```

Panel vs template → [Panel layouts](#panel-layouts). Catalog → [references.md](../references.md). List layouts → [List grid columns](#list-grid-columns). Demo → `AS_Basic Showcase.md`.

## Key Pitfalls

| Issue | Fix |
|:------|:----|
| `center: false` breaks cover/TOC grid centering | Add `grid-align-restore` on those slides |
| `AS_red` + `AS_blue` both loaded | Mutually exclusive — pick one |
| Redundant `bg:` with `AS_SJTU.css` | Omit `bg:` / `bg="..."` when `AS_SJTU.css` loaded |
| Header nav `ul` width collapses | Use **p + ul** header structure |
| Scrollbox in `::: left` via `::: block` | Use写法 A or B from `AS-Scrollbox.md` |
| Multi-line images inside callout | Truncates after first image — use `gallery` or one-line embeds (`AS_Callouts.md`) |
| Inline duplicate `.academia` CSS | Styles live in `AS_basic.css` §8 — no `<style>` paste |
| Theme Directory 404 on Windows | Path separator bug — see [P_obsidian-slides-extended.md](../references/P_obsidian-slides-extended.md) (#301) |
| Custom theme/CSS outside vault | Theme Directory files must be **inside** the vault |
| Block comment syntax in doc slide body | Do not write triple-colon slot markers in explanatory slides (backticks do not escape); use **slot 槽** labels and see [AS-Templates.md](../references/AS-Templates.md) |
| `fglass` / `on-light-bg` unknown | See §13 / §14 in this file; full CSS in `AS_basic.css` |
| Mermaid node text vertically off-center after fontSize change | Mermaid line-height measure/render mismatch (same root cause as bold-text clipping) — do NOT pin font-size in CSS; see [AS_Mermaid.md](../references/AS_Mermaid.md) 使用日志 @2026-10-10 |

Per-slide annotations, separators, speaker notes → see [SKILL.md](../SKILL.md).

## Authoritative References (lazy-load)

| Need | File |
|:-----|:-----|
| Fork config, Theme Directory, `center: false` grid bug | [P_obsidian-slides-extended.md](../references/P_obsidian-slides-extended.md) |
| Scrollbox 写法 A/B, export DOM notes | [AS-Scrollbox.md](../references/AS-Scrollbox.md) |
| Templates 机制、Grid 嵌套 | [AS-Templates.md](../references/AS-Templates.md) |
| 布局与 nav 用法演示（权威成品 demo） | [showcase/AS_Basic Showcase.md](../showcase/AS_Basic%20Showcase.md) |
| Tips, export workflow, math escaping, `fglass` combo | [Advanced Slides 技巧汇总（官方文档补充）.md](../references/Advanced%20Slides%20技巧汇总（官方文档补充）.md) |
| List grid columns (`list-grid`, `list-grid--*`) | [css_AS_Grid Listi网格列表.md](../references/css_AS_Grid%20Listi网格列表.md) |
| Flex step lists (`list-flex-row/col/step`) | [css_AS列表横向、纵向逐步显示.md](../references/css_AS列表横向、纵向逐步显示.md) |
| Card grid lists (`list-card-grid`, modifiers) | [showcase/AS_Basic Showcase.md](../showcase/AS_Basic%20Showcase.md) §卡片矩阵 |
| Block content 2-col grid (`g-columns`) | [css_AS_任何内容服从两列网格布局.md](../references/css_AS_任何内容服从两列网格布局.md) |
| ASTp template catalog | [references.md](../references.md) § ASTp Layout Templates |
| Grid `drag`/`drop`/`align` | [AS_Grid Component.md](../references/AS_Grid%20Component.md) |
| Full CSS source | [`../assets/css/AS_basic.css`](../assets/css/AS_basic.css) |

Read the skill-local references on demand; use [AS_Basic Showcase.md](../showcase/AS_Basic%20Showcase.md) for working slide snippets.
