# OOXML 批注与修订部件速查

`.docx` = ZIP + XML。批注不是一个整体对象，而是分散在几个部件里，靠 id / paraId 关联；修订则完全就地写在正文里。

## 部件一览

| 部件 | 作用 | 关键元素 |
|---|---|---|
| `word/document.xml` | 正文（及表格、内容控件内的段落） | `w:commentRangeStart` / `w:commentRangeEnd` / `w:commentReference`；`w:ins` / `w:del` / `w:moveFrom` / `w:moveTo` / `w:rPrChange` / `w:pPrChange` |
| `word/header*.xml`、`word/footer*.xml` | 页眉页脚，批注可锚在其中 | 同上 |
| `word/footnotes.xml`、`word/endnotes.xml` | 脚注尾注 | 同上 |
| `word/comments.xml` | 批注正文与元数据 | `w:comment` |
| `word/commentsExtended.xml` | 回复关系、是否已解决 | `w15:commentEx` |
| `word/commentsIds.xml` | 跨版本稳定标识 | `w16cid:commentId` |
| `word/people.xml` | 作者信息（头像、providerId） | `w15:person` |
| `[Content_Types].xml` | 声明上述部件类型 | `Override` |

## 命名空间

```
w     http://schemas.openxmlformats.org/wordprocessingml/2006/main
w14   http://schemas.microsoft.com/office/word/2010/wordml
w15   http://schemas.microsoft.com/office/word/2012/wordml
w16cid http://schemas.microsoft.com/office/word/2016/wordml/cid
```

同名字符串在不同版本存在差异（`paraId` 早期在 `w14`，`commentEx` 在 `w15`，`commentId` 在 `w16cid`）。脚本按 **local name** 取属性，不绑定前缀。

## 锚点结构

```xml
<w:p>
  <w:commentRangeStart w:id="0"/>
  <w:r><w:t>被批注的这段文字</w:t></w:r>
  <w:commentRangeEnd w:id="0"/>
  <w:r><w:commentReference w:id="0"/></w:r>
</w:p>
```

- `w:id` 与 `comments.xml` 里 `w:comment/@w:id` 对应，取值只需在同一文档内唯一。
- 锚点可以跨段落：`commentRangeStart` 在上一段，`commentRangeEnd` 在下一段 → 需要维护开放栈，逐段落累加文字。
- 只有 `w:commentReference` 没有 range 时，说明锚点没有文本（图片、表格、删除内容），只能记录所在段落。

## 批注本体

```xml
<w:comment w:id="0" w:author="张三" w:initials="ZS" w:date="2026-01-05T10:12:00Z">
  <w:p w14:paraId="0AAA0001"><w:r><w:t>这里论证跳跃。</w:t></w:r></w:p>
</w:comment>
```

批注内部可以有多个段落、列表、甚至图片。`w:date` 为 ISO 8601 UTC。

## 回复与已解决

```xml
<w15:commentsEx>
  <w15:commentEx w15:paraId="0AAA0004" w15:paraIdParent="0AAA0001" w15:done="0"/>
</w15:commentsEx>
```

- `w15:paraId` 指向该批注**最后一个** `w:p` 的 `w14:paraId`（不是批注 id）。
- `w15:paraIdParent` 存在 → 这条是对父批注的回复。
- `w15:done="1"` → 在 Word 里标记为「已解决 / 完成」。

## durableId

```xml
<w16cid:commentsIds>
  <w16cid:commentId w16cid:paraId="0AAA0001" w16cid:durableId="1122334455"/>
</w16cid:commentsIds>
```

`durableId` 在批注被复制、跨版本保存后仍保持稳定，适合做外部系统的批注映射键；`w:id` 会重排。

## 修订痕迹

修订是**就地改写正文**，没有独立部件。四类文字级修订：

```xml
<w:p>
  <w:r><w:t>保留的文字。</w:t></w:r>
  <w:del w:id="101" w:author="张三" w:date="2026-02-01T09:00:00Z">
    <w:r><w:delText>被删掉的文字</w:delText></w:r>
  </w:del>
  <w:ins w:id="102" w:author="张三" w:date="2026-02-01T09:00:00Z">
    <w:r><w:t>新增的文字</w:t></w:r>
  </w:ins>
</w:p>
```

| 元素 | 文字载体 | 含义 |
|---|---|---|
| `w:ins` | `w:t` | 插入 |
| `w:del` | **`w:delText`**（不是 `w:t`） | 删除 |
| `w:moveFrom` | `w:delText` | 移动的来源处（等价删除） |
| `w:moveTo` | `w:t` | 移动的目标处（等价插入） |

- 修订属性：`w:id`（修订号）、`w:author`、`w:date`，直接写在元素上。
- 移动配对不靠 `w:moveFrom`/`w:moveTo`：`w:name` 挂在 **范围标记** `w:moveFromRangeStart` / `w:moveToRangeStart` 上，两个 RangeStart 之间的内容才是被移动的那一块，RangeEnd 收尾。同一 `w:name` 可能跨很多段落。

```
<w:moveFromRangeStart w:id="373" w:author="FF" w:date="..." w:name="move101202241"/>
  <w:moveFrom w:id="374" w:author="FF" w:date="..."><w:r><w:delText>被移走的文字</w:delText></w:r></w:moveFrom>
<w:moveFromRangeEnd w:id="373"/>
...
<w:moveToRangeStart w:id="110" w:author="FF" w:date="..." w:name="move101202241"/>
  <w:moveTo w:id="111" w:author="FF" w:date="..."><w:r><w:t>被移走的文字</w:t></w:r></w:moveTo>
<w:moveToRangeEnd w:id="110"/>
```

**接受/拒绝的文本规则**：

| | 保留 | 剔除 |
|---|---|---|
| 接受修订（=修改后） | 普通文字、`w:ins`、`w:moveTo` | `w:del`、`w:moveFrom` |
| 拒绝修订（=修改前） | 普通文字、`w:del`、`w:moveFrom` | `w:ins`、`w:moveTo` |

### 结构性修订（不含文字）

| 位置 | 元素 | 含义 |
|---|---|---|
| `w:pPr/w:rPr/w:del` | 删除 | 段落标记被删 → 该段与下一段合并 |
| `w:pPr/w:rPr/w:ins` | 插入 | 段落标记被插 → 该处新增分段 |
| `w:trPr/w:ins` / `w:trPr/w:del` | 插入/删除 | 整行被插入/删除（表格） |
| `w:tcPr/w:cellIns` / `w:cellDel` / `w:cellMerge` | 单元格 | 单元格级修订 |

判定技巧：文字级修订内部一定含 `w:r`，结构性修订不含——用「有没有后代 `w:r`」即可区分。

### 格式修订

```xml
<w:r>
  <w:rPr>
    <w:b/>                                   <!-- 新设置 -->
    <w:rPrChange w:id="106" w:author="李四" w:date="2026-02-02T10:30:00Z">
      <w:rPr><w:b w:val="0"/></w:rPr>        <!-- 旧设置 -->
    </w:rPrChange>
  </w:rPr>
  <w:t>这段被加粗了。</w:t>
</w:r>
```

- **旧设置藏在 change 元素里**（`w:rPrChange` 内嵌 `w:rPr`），**新设置在父级 `w:rPr`**。
- `w:pPrChange` 同理：内嵌 `w:pPr` 是旧段落设置，父级 `w:pPr` 是新设置。
- 其它同类：`w:tblPrChange`、`w:trPrChange`、`w:tcPrChange`、`w:sectPrChange`、`w:tblPrExChange`。
- `w:numberingChange` 以属性形式记录编号变化（`w:original`），不嵌套旧属性。

### 其它相关元素

| 元素 | 说明 |
|---|---|
| `w:delText` | 被删文字的载体；只出现在 `w:del` / `w:moveFrom` 内 |
| `w:instrText` | 域代码（TOC、REF、公式）；本脚本不展开 |
| `w:moveFromRangeStart/End`、`w:moveToRangeStart/End` | 移动范围标记，`w:name` 在这里；与 `moveFrom`/`moveTo` 容器配合 |

## 与批注的区别

| 特征 | 批注 | 修订 |
|---|---|---|
| 元素 | `w:commentRangeStart` 等 | `w:ins` / `w:del` / `w:moveFrom` / `w:moveTo` / `*PrChange` |
| 存放 | `word/comments.xml` | 就地写在正文部件里 |
| 作者/时间 | 在 `comments.xml` | 在修订元素属性上 |
| 正文是否改变 | 否，只在正文旁挂注 | 是，插入/删除直接改变正文 |
| 提取 | `comments.xml` + 正文锚点 | 只需正文部件 |

两者可共存于同一处：批注范围跨在 `w:del` 上时，锚点文本会包含被删内容，而接受修订后的正文里没有。

## 相关规范

- ECMA-376 Part 1（WordprocessingML）
- MS-DOCX 扩展：`[MS-DOCX]` 中的 `commentsEx`、`commentsIds`、`people`
