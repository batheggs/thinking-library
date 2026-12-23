# 按任务找方法

先读适用的一项，需要时再补充。不要把示例换字当成新设计。子技能中的联网、安装、发布、覆盖及新建会话等操作都服从当前任务授权和本机能力。

| 场景 | 从这里开始 |
| --- | --- |
| 变量、趋势、阈值、动作顺序 | [按读者要看懂的关系选知识](../knowledge/index.md)。支持原生 `visualize` 时用平台工具。没有时利用当前环境可写的 HTML、SVG、Canvas 或普通图表，按题目重新构图。核对极值、临界值、可逆操作和真实尺寸。 |
| 物体结构、剖面、运动机构、交互仪器 | [Anatomy 等距机械图](anatomy/SKILL.md) 自带几何工具、样例、运动检查及导出脚本。纯平面关系优先直接画清关系。 |
| 页面布局、交互和视觉还原 | [用途与界面](purposeful-ui/SKILL.md)。若信息密集，补查[注意线索与扫读](visual-attention-interface-design/SKILL.md)。 |
| 审核人是否能独立办成一件事 | [任务验收](human-task-acceptance/SKILL.md) |
| 判断方案是否可行 | [调查与判断](topic-research/SKILL.md) |
| 制作过程解说、竖屏科普 | [短视频制作](process-explainer-shorts/SKILL.md) 含结构、分镜和验收方法。音色、素材和渲染引擎由使用环境提供。 |
| 工业印刷海报、资产套件 | [Signal Print](signal-print/SKILL.md) |
| 拼贴、邮票、打孔边界 | [Postage Collage](postage-collage/SKILL.md) |
| 明确要暖灰浮雕界面 | [暖灰软浮雕](soft-plate-ui/SKILL.md) 含 CSS 和插画规则。 |

## 需要插画时

按目标选一种。每套含原绘图脚本、风格数据、结构说明和三个 SVG 示例。先看对应说明和绘图部件，再按本题构建新的主体。

| 想要的画面 | 原技能 | 看样例 |
| --- | --- | --- |
| 彩色平面人物 | [Flat](illustration-flat/SKILL.md) | [原预览](illustration-flat/demo/index.html) |
| 黑色块平面人物 | [Flat with black](illustration-flat-with-black/SKILL.md) | [原预览](illustration-flat-with-black/demo/index.html) |
| 黑线卡通 | [Outlined cartoon](illustration-outlined-cartoon/SKILL.md) | [原预览](illustration-outlined-cartoon/demo/index.html) |
| 线描空间 | [Line interior](illustration-line-interior/SKILL.md) | [原预览](illustration-line-interior/demo/index.html) |
| 单线图 | [One-line](illustration-one-line/SKILL.md) | [原预览](illustration-one-line/demo/index.html) |
| 醒目的大色块 | [Bold pop](illustration-bold-pop/SKILL.md) | [原预览](illustration-bold-pop/demo/index.html) |
| 分镜边框 | [Framed panel](illustration-framed-panel/SKILL.md) | [原预览](illustration-framed-panel/demo/index.html) |
| 颗粒水粉 | [Grainy gouache](illustration-grainy-gouache/SKILL.md) | [原预览](illustration-grainy-gouache/demo/index.html) |
| 网点描线 | [Halftone line](illustration-halftone-line/SKILL.md) | [原预览](illustration-halftone-line/demo/index.html) |
| 墨水速写 | [Ink sketch](illustration-ink-sketch/SKILL.md) | [原预览](illustration-ink-sketch/demo/index.html) |
| 单色等距 | [Isometric mono](illustration-isometric-mono/SKILL.md) | [原预览](illustration-isometric-mono/demo/index.html) |
| 青色焦点 | [Teal spot](illustration-teal-spot/SKILL.md) | [原预览](illustration-teal-spot/demo/index.html) |
| 双色笔刷 | [Two-colour brush](illustration-two-colour-brush/SKILL.md) | [原预览](illustration-two-colour-brush/demo/index.html) |
| 复古徽章 | [Vintage emblem](illustration-vintage-emblem/SKILL.md) | [原预览](illustration-vintage-emblem/demo/index.html) |

## 使用环境

只读资料无需安装。原脚本可能需要 Node.js、Chrome 或 Playwright。Windows 下的邮票和工业印刷技能可用各自的 `scripts/new_windows.py` 在新目录建页。部分示例用在线字体，断网时需要核对回退字体。只处理检查过的脚本和可信输入，尤其会执行模板的网点脚本。图片素材按来源单独确认适用范围。

平台插件、模型、外部素材服务、第三方账户、浏览器和宿主会话记忆均未打包。无法运行时说明，给出可用的静态说明。

[来源与保留范围](../SOURCES.md)
