# Windows 离线使用

[查看十套排版示例](../examples/the-long-post/index.html)。斜线是预留的图片位置。公开版保留原有版式、裁剪配方、印刷效果和放大操作，未附上游照片、预览 JPG 和在线字体。打开页面不会自动取图。

## 创建项目

在技能目录运行以下命令，输出到共享仓库外的新目录。下文用个人临时目录演示，正式作品另选自己的持久目录。

```powershell
$dest = Join-Path $env:TEMP ("postage-" + [guid]::NewGuid())
python -B scripts/new_windows.py "$dest"
```

省略样式名会生成全部十套。需要指定时，在输出路径后追加 `museum pixel botanical` 等名称。

## 配图选一种方式

- 已有可用成品图时，按 `index.html` 的 `data-photo` 名称放到项目内，例如 `assets/astronomer.jpg`。增删图片后运行 `python -B scripts/link_images.py "$dest"`，刷新页面即可。这一步仅需 Python 标准库。
- 需要按原配方裁剪和加颗粒时，把已获授权的原图按 [配方](../examples/the-long-post/recipes.json) 中的 `src` 命名，放到项目的 `assets/raw/`。以单张为例，运行 `python -B scripts/images.py prep "$dest" astronomer`。这会自动更新图片索引，需要 Pillow 和 NumPy。
- 用户授权联网后再按需检索，逐项核对来源、许可和署名。原配方列出参考文件，不代表允许直接发布。`images.py fetch` 会请求配方内所有缺失的来源，运行前先审查和精简配方。

用本机浏览器查看 `index.html`，检查所有图位、文案、替代文字、字体、来源署名和点击放大。上游 `shot.sh` 默认使用 macOS 路径，Windows 可直接用本机浏览器检查。测试宽度应覆盖桌面和手机。
