# 审稿改动的诊断框架

批注告诉你「哪里要改」，修订告诉你「改成了什么」，但两者都不会告诉你**审稿人为什么这么改**。本文件给出可操作的判读方法：从改动信号 → 审稿意图 → 原写法的问题 → 可借鉴的句式。

核心立场：**审稿人改写同义句，通常不是为了用词偏好，而是为了修一个结构性问题**（术语不透明、焦点错位、信息次序、段落功能缺失）。要判断对错，先判断他修的是什么。

## 一、14 类改动动作

| # | 动作 | 识别信号 | 审稿人的意图 | 原写法的典型问题 | 可借鉴方向 |
|---|---|---|---|---|---|
| 1 | 概念界定与操作化分离 | 定义句里原本混着「怎么测」；改后定义句只说「是什么」，另起一句说「怎么测」 | 定义必须与测量解耦，否则读者会把构念当成指标 | 在定义句里夹带方法（"…measured through an audio–text model"），读者无法区分构念与测量 | 「X, defined as …」+「We develop/measure X with …」两段式 |
| 2 | 术语直白化（透明度） | 一个**非通用搭配**被换成读者能一眼看懂的直白结构 | 该词不是领域广泛使用的说法，别人初看不知道它指什么 | 自造或小众的复合搭配，读者要额外解码 | 拆开写成显式结构：`association … after accounting for …` |
| 3 | 论证强度中性化 | 等级形容词换成可核对的排序或数字；`only/always` 换成对比句 | 形容词超出了证据能支撑的程度 | `leading predictor`（其实排第三）、`complementary robustness evidence`（只是又一组证据） | `ranks third among …`；`whereas X does not display the same pattern` |
| 4 | 构念口径校正 | 词与研究对象不符（把不是处理变量的东西叫 treatment） | 名词要与实际研究对象一致 | 术语借自因果框架，用在非操纵场景 | 按对象改称：focal measure、observational measure |
| 5 | 主题句改成「动作优先」 | 原句以现象/背景开头（"X describes how…"），改后以「我们做什么」开头（"We first examine…"） | 段首必须告诉读者本段要做什么，读者才能定位 | 段首句只是描述性背景，读者读到第三句才知道这段干嘛 | 「We first / We then / We next / Finally, we …」 |
| 6 | 段末小结句 / 承上启下句 | 段末被加一句总结或过渡 | 段落要有闭合或向下一段的过渡，不能戛然而止 | 段落是「材料堆」，没有落点 | 「Thus, A and B represent related but distinct measurement tasks.」 |
| 7 | Roadmap（研究路线图段） | 整段插入，讲「本研究分几步」 | 读者在开头就该知道全篇结构 | 读者要读完全文才知道文章分几块 | 「To investigate this question, we adopt a three-stage approach that …, …, and …. We first … We then … Finally, we …」 |
| 8 | 枚举式过渡 | 段落被改成 "First, …" "Second, …" | 显式序号让论证次序不可争辩 | 隐含次序（读者自己推断） | 「First/Second/Finally」+ 每项一个完整句子 |
| 9 | 贡献段模板 | 贡献段被重排为「文献 → 我们的推进 → 证据 → 含义」 | 每条贡献要能独立成立：先承认已有研究，再说推进在哪 | 先讲自己的结果，再顺带引文献；读者抓不到「推进」 | 「Prior research has demonstrated … We complement these approaches by … Whereas …, DI captures … This perspective extends …」 |
| 10 | 缺口显性化 | 段首被改写成「已有做法 → 但没做到 → 因此」 | 把研究缺口摆到台面上，缺口才是贡献的支点 | 缺口是隐含的，读者要自己推断 | 「Existing approaches characterize A but do not capture B.」 |
| 11 | 章节过渡句（section bridge） | 章节开头插入一句「上一节确立了 X，本节问 Y」 | 章节之间要有逻辑接口，不能各说各话 | 章节并列罗列，没有递进关系 | 「The preceding section establishes X. We now examine a related but distinct question: whether …」 |
| 12 | 方法先说理由 | 批注要求「先介绍为什么这个方法适合本情境」 | 读者不接受「为什么用这个方法」，只看到「怎么用」 | 读者看不出方法选择与研究设计的对应关系 | 先写「为什么该方法适合本情境」，再写「具体怎么做」 |
| 13 | 主文本 / 附录分工 | 批注要求「正文只列要突出的变量，其余移入附录」 | 正文给结论与少数关键证据，附录给完备性 | 正文塞满次要结果与解释，读者找不到重点 | 正文只放要讲的东西 + 一句「完整结果见附录 W5、W6」 |
| 14 | 段落删减 / 合并 | 整段文字被删且段落标记被删；或两段并成一段 | 同一逻辑点只留一次，删掉重复段落 | 同一论点说两遍，第二遍是废话 | 合并后重写承接句，不要直接删 |

## 二、术语改动归因：先分清三类

同一处词语替换，动机可能完全不同。**不要一律解释成「审稿人担心因果过度解读」**——那是**保护结论强度**的问题，与**术语可读性**无关。

| 类别 | 识别问题 | 例 | 性质 |
|---|---|---|---|
| **术语透明度** | 这个词是领域里广泛使用的说法吗？读者需要额外解码才知道它指什么吗？ | `adjusted association` → `association … after accounting for …`（非通用搭配，读者不知道 adjust 了什么） | 可读性 |
| **论证强度** | 形容词/副词是否超出了证据能支撑的程度？ | `leading predictor` → `ranks third among`；`robustness evidence` → `additional evidence` | 证据边界 |
| **构念口径** | 词本身是否准确描述了研究对象？ | `focal treatment` → `focal measure` | 概念准确性 |

判断顺序：先问「这个词是不是通用词、读者能不能一眼看懂」，再问「是不是夸大了」，最后才考虑概念口径。

## 三、句式模板库

以下是审稿人改写后**实际使用的骨架**，可直接套用：

| 位置 | 模板 |
|---|---|
| 段首主题句 | `We first/then/next examine X to <目的>.` / `We next examine the <属性> of X by <手段>.` |
| 章节过渡句 | `The preceding section establishes <结论>. We now examine a related but distinct question: whether <问题>.` |
| Roadmap 段 | `To investigate this question, we adopt a <N>-stage approach that <动宾>, <动宾>, and <动宾>.` 后接 `We first … We then … Finally, we …` |
| 缺口句 | `Existing <做法> characterize <A> but do not capture <B>.` |
| 定义句 | `We introduce <概念> (<缩写>), defined as <本质属性>.` |
| 边界句 | `Rather than reflecting any single <属性>, <概念> captures <整体属性> arising from <多个来源> considered together.` |
| 贡献句 | `This study makes <N> contributions to <领域> research. First, …` |
| 贡献展开 | `Prior research has demonstrated the importance of <X> (…). We complement these approaches by <推进>.` |
| 证据句 | `We provide evidence that <发现>, and <与对照的差异>.` |
| 含义句 | `For <读者>, these findings position <概念> as <定位>.` |
| 收束句 | `Together, these findings <动词> <结论> that <意义>.` |
| 对比替代绝对 | `<X> exhibits significant positive relationships with <Y> after <多重校正>, whereas <对照> does not display the same consistent pattern.` |

## 四、判断「同义改写」的意图：五问

遇到意思相同、只是换了个说法的改写，依次问：

1. **被删的词属于哪一类？** 非通用搭配、等级形容词、绝对词、范围词——每一类被删都有具体理由（见第二节的三分类）。
2. **句子的焦点变了吗？** 谁是主语不重要，重要的是**什么被放到句首**。原句以背景开头、改后以动作开头，通常是段落功能变了（从「描述」变「推进」）。
3. **信息次序变了吗？** 结论前置（先说发现再摆证据）还是证据前置？论文里结论前置更常见，但方法节相反。
4. **这一段的功能变了吗？** 从「背景交代」变成「研究缺口」，从「方法描述」变成「方法理由」，从「结果罗列」变成「结果解读」。
5. **上下文接得上吗？** 改后句首是否回答了上一段的末句？改后段末是否接住了下一段的首句？段与段之间的逻辑接口，通常是审稿人最在意的东西。

## 五、产出模板

审稿意见处理表（把上面的判读写进表格）：

| # | 位置（段号） | 改动类型 | 审稿人意图 | 原写法的问题 | 可借鉴的句式 | 是否成立 | 是否照做 |
|---|---|---|---|---|---|---|---|

- **是否成立**：按「问题需要处理、优点需要借鉴」分开记；审稿人的判断可能不成立（见下节），成立与否要写理由。
- **是否照做**：可以与「是否成立」不同——即使审稿人的具体改法不理想，他的**问题意识**通常值得采纳，此时建议按他的问题、换一种改法。

## 六、审稿人可能自相矛盾

**必须先做一致性检查，再决定采纳**。常见情形：

- 批注禁用某个术语，**审稿人自己的改稿里却仍在用**（例如批注要求全文避免 "adjusted association"，而审稿人改写的摘要与小节标题里保留了它）；
- 批注要求「正文精简、其余移入附录」，审稿人同时又往正文加了长段落；
- 要求「先讲为什么」，改稿中仍在先讲怎么做；
- 改稿本身留下语法/标点问题（重复空格、缺空格、句号粘连）。

处理方式：

1. 用 `--find "词条"` 全文定位，把不一致处列出来（**修改前**与**修改后**分别看——修改后仍在的说明审稿人自己也没改干净）；
2. 在处理表里单列「审稿人自身不一致」一栏；
3. 建议作者按**审稿人指出的问题**修，但**不要照抄有问题的具体改法**，并在回复信中礼貌说明；
4. 审稿意见全部落实后，再自查一遍术语与体例的统一性——这部分通常没有审稿人替你把关。

## 七、跨层级检查清单

| 层级 | 检查什么 | 工具 |
|---|---|---|
| 词 | 非通用搭配、术语大小写与一致性、夸大词 | `--find "词条"` |
| 句 | 主题句、论证强度、主语与焦点 | `--by-paragraph` 看前/后对照 |
| 段 | 段首段尾功能、段落删并 | `--by-paragraph` 的结构信号 |
| 节 | 章节过渡、章节内论证次序 | `--outline` 看每节改动密度与首段 |
| 篇 | 标题与摘要的定位、roadmap、主文本/附录分工 | `--outline` + 批注 `--cross` |

改完之后回到第 3 行：同一个问题在全文是否都改了。审稿人常只在一处举例，但意图是全文。

**最后一条纪律**：改动密度只说明**审阅落在哪里**。未改动的章节不等于被认可，不能当黄金标准反推写法。
