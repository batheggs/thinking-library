# 来源和范围

保留技能、知识卡、绘图代码和出处。原技能内的实现、示例和部件用于理解方法与重组。外部资料、素材与第三方代码分别遵循各自条款，不统一更改许可。

## 判断与知识

- [执行与判断](superpowers-judgment/using-superpowers.md)源自 Superpowers Judgment 7.0.0-judgment.1 的 15 个流程模块移植版。上游 [obra/superpowers](https://github.com/obra/superpowers)，保留[许可](superpowers-judgment/LICENSE.txt)。
- [认知心理学](explain-for-transfer/guide.md)保留 21 条原理、20 种检索目的与 [25 项来源](explain-for-transfer/references/evidence.md)，附 [i-have-adhd 许可](explain-for-transfer/references/i-have-adhd-LICENSE.txt)。
- 界面、任务验收、视觉注意、调查、暖灰软浮雕和短视频共 6 个专业方法来自现有技能。排除本机设置、私有案例、原始调研档案和语音服务配置。暖灰软浮雕附 CSS。短视频仅含方法，不含引擎与音频资源。

## 可复用的绘图工具

- [Meng To 插画技能](https://github.com/MengTo/Skills/tree/3ec2dc0857d36e45d032d10063f62f2c773329a3/agent-skills/illustration) 14 套。每套保留原 SKILL、绘图脚本、参考、风格参数、三个 SVG 和预览页。部分技能描述补了 YAML 引号以便工具识别，正文、绘图脚本与示例未变。来源仅留公开部分，许可在各目录的 `LICENSE-upstream-MIT.txt`。
- [Anatomy](https://github.com/wheresryan22/anatomy/tree/1482e8469b0a9e0d8cc18ea2740a01423d29ae80) 保留原技能、构图部件、运行脚本、HTML 范例和文档。兼容性说明移至元数据。移除了发布、会话读取和开发用测试，浏览器启动沿用默认沙箱。[MIT 许可](.library/anatomy/LICENSE)。
- [Postage Collage 与 Signal Print](https://github.com/IshaanKalra2103/creative-skills/tree/0ff554643924c03334b1d8f6f1c7774675210876/skills) 保留 Windows 适配和半调计算修复，使用相对路径。抽帧脚本要求新目录，避免覆盖旧图片。[邮票拼贴许可](.library/postage-collage/LICENSE)和[工业印刷许可](.library/signal-print/LICENSE)。原版的素材来源与处理参数可查 [recipes.json](.library/postage-collage/examples/the-long-post/recipes.json)。

## 边界

宿主提供的 `visualize`、演示文稿、表格、图像生成等能力仅在使用者已经能调用时可用。此包不含它们的代码或访问权。样例里的外部字体可能需要网络，原技能中的执行建议也受使用者的权限、输入可信性和环境约束。

## 公开版的调整

- [根目录许可证](../LICENSE)适用于项目原创部分。原作者的署名和许可证仍在各组件目录中。第三方文献、网站和外部素材不因这里的引用而被重新授权。
- 本版保留插画 SVG 和 HTML 预览、机械图的交互演示和本地绘图脚本。没有打包 JPG 预览、邮票示例照片和预生成的 PDF。已移除对应的预览链接或下载按钮。使用拼贴功能时请提供自己有权使用的图片，原始配方仅用于说明处理方法。
- `soft-plate-ui` 的通用样式是依据观察重写的实现，保留了来源说明。未分发原产品的图片、字体或程序。
