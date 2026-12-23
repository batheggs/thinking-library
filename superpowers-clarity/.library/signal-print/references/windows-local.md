# Windows 使用方法

在本技能目录下运行示例。务必使用新的输出目录。

建页（目标使用新目录，不覆盖已有工作）：

```powershell
python "scripts/new_windows.py" "new-page"
```

可附加 `--name ACME --accent '#ff5217' --ink '#1b1916' --paper '#f5f2ea'`。这只做与上游相同的字标及色值替换；新品牌仍须按 grammar.md 重写文案并重新设计 MARK，不能把示例 LOOM 当成新成品。原版 new.sh 的 BSD sed 语法在 Windows / GNU sed 上不通用。

使用本机 Chrome / Edge 或可用的浏览器自动化工具做截图和实际交互检查。上游 shot.sh 默认 macOS 路径，不作为 Windows 已通过的命令；可用 Python 复制模板、用浏览器工具检查，不要求用户自己运行 Bash。

运行时外链主要是 Google Fonts；断网能打开，但字体替换可能改变版面。导出 SVG 不嵌入字体，交付时另外核对字体可用性。示例不是新作品的审美或业务验收。

此版还修复了一处上游像素计算：在1366px等产生小数列宽的窗口，半调canvas原代码用小数作像素行步长，会漏绘大部分图案；现将工作宽高取整数后分配与索引。此版保留该修复。
