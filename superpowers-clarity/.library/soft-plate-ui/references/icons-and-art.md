# 图标与插画

原作有三类视觉资产，各自做法不同。

## 1. 界面图标（侧栏、按钮里的小图标）
- 用 Lucide（ISC 许可，可商用）。原作打包里就有 lucide 和 tabler 的痕迹，风格一致。
- 规格：24 网格，`stroke-width: 2`，圆头圆角（`stroke-linecap/linejoin: round`），不填充。显示 20–24px。
- 颜色：平时 `--color-text-emphasis`；选中时变 `--color-brand`，同时外面套一块凸起板（`--plate-rest`），不另加底色块。
- 自画图标时：轮廓用圆角矩形和圆为主，端点圆头，2px 描边，留 2px 安全边，和 Lucide 混用看不出差别。

## 2. 邮票式插画（成就、收藏、解锁物）
特征（实测 200+ 张）：
- 方形邮票，四边锯齿齿孔；左上或右上一个面值数字（`1`、`5`、`48H`、`B3`），等宽粗体。
- 底色只有两种：米白纸 `#F6F3EC` 或暖炭 `#3A3733`；偶尔用深靛 `#232A45`、灰紫、驼色做系列区分。
- 主体是极简几何：六角螺母、黑胶唱片、方块阶梯、滑杆、点阵、计数刻线、波浪线。
- 每张最多 3 色：底色 + 墨黑（或米白）+ 一个点缀色（朱红 `#E0502F`、青绿 `#5FA8A0`、蓝紫 `#6E7FC0`、粉紫 `#C9A3D6` 选一）。
- 同一图案出“米白底”和“炭底”两版，表示未获得 / 已获得或普通 / 稀有。
- 底边有 4–6px 的极小说明字，侧边竖排小字，像真邮票，读不清也没关系。

做法：
- 简单的直接写 SVG（CSS mask 做齿孔，内部放 60×60 的 SVG）。
- 复杂的用生图，提示词模板：
  > flat geometric postage stamp illustration, perforated edges, square, [主体：a hexagon nut / a vinyl record / stacked blocks], minimal Bauhaus / Swiss poster style, only 3 colors: [warm off-white #F6F3EC background | charcoal #3A3733 background], ink black #1D1F22, one accent [vermilion #E0502F], small denomination number "[5]" in top-right corner in monospace bold, tiny caption text along bottom edge, no gradients, no texture, centered, crisp vector look
- 生图后检查：颜色是否超过 3 种、是否出现渐变或阴影，有就重出或手动改 SVG。

## 3. 柔光 3D 小物件（主角物品、卡片背景）
特征：
- 像磨砂塑料或软陶的小设备：唱机、齿轮、量杯、方形压板。圆角大，边缘有柔和高光。
- 物件颜色和界面底色同一色系：浅色模式下是白灰塑料，暗色模式下是炭黑塑料，只有一个部件带品牌色或粉彩。
- 光从左上来，投影落在右下，和界面阴影方向一致。
- 卡片里常常只露一部分（裁出画面），作为背景，文字压在上面。

提示词模板：
> soft 3D render of a [small turntable widget], matte [white-grey | charcoal] plastic, rounded edges, subtle specular rim light, studio lighting from top-left, soft shadow to bottom-right, single accent part in [muted teal #2E7E89], neumorphic product shot, plain [#EDEBE7 | #3B3935] background matching the surface, minimal, no text

- 同一物件出浅、暗两版，背景色分别对齐 `--color-canvas`。
- 放进卡片时用 `object-fit: cover`，故意只露 1/2–2/3，文字区域加 `--color-canvas` 到透明的渐变遮罩保可读性。

## 不要做
- 不要从原作 `assets/` 拷图片进项目，也不要把原作图发给外部生图服务当参考图。只用上面的文字描述。
- 不要用 emoji 当图标；不要混用填充风格图标。
