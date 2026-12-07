# 触发示例

| 用户说法 | 模式 / 场景 |
|----------|------|
| 「按我个人风格重新梳理这篇笔记」 | rewrite（按 target 路径是否在 Obsidian 库内判定场景） |
| 「整理这篇普通 Markdown」且 target 不在 Obsidian 库内 | 库外 + rewrite（或按其指定模式） |
| 「参考 A 的思路和框架，重新梳理 B」 | restructure-from-source |
| 「把 A 里额外有价值的内容并入 B，框架仍以 B 为准」 | merge-from-source |
| 提供了 source，但未提框架/思路 | merge-from-source（默认） |
| 「阅读链接 xxx 后整理笔记」 | 先读取链接内容，再按意图选模式 |
| 「重写这篇，顺便把 YAML 补全」 | 才允许改 YAML；否则 YAML 原样保留 |
