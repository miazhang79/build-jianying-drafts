# B站黑金九宫格封面

在另一台电脑克隆本仓库，用 Codex 打开仓库根目录。项目自带 `bili-cover-grid`，并附有原保暖内衣封面的两个比例参考图。

在 Codex 里发一条这样的命令即可开始制作。

```text
$bili-cover-grid 做一个人体工学椅的封面。本期21款，无活动、无主推。
沿用黑金九宫格，交付16:9和4:3两张可下载PNG。
```

有确认稿、产品清单或商品图时，可以一起提供。只给品类也能制作款式示意版。图像创作需要当前会话能使用图像生成工具。

| 成图 | 精确像素 | 文件格式 |
|---|---:|---|
| 16:9 | 1920 × 1080 | PNG |
| 4:3 | 1600 × 1200 | PNG |

## 导出已有成图

当已经有分别按 16:9 和 4:3 排好的图片时，可用脚本裁正细微的画幅误差，并统一输出为 PNG。Windows 可把 `python` 换成 `py`，macOS 可使用 `python3`。

```bash
python -m pip install Pillow
python .agents/skills/bili-cover-grid/scripts/export_png.py --wide wide.png --standard standard.png --name 人体工学椅封面 --output-dir output
```

版式和选品流程见 [SKILL.md](.agents/skills/bili-cover-grid/SKILL.md)。原模板随仓库同步，在断网时也能打开参考。[16:9 参考图](.agents/skills/bili-cover-grid/assets/template-16x9.png) · [4:3 参考图](.agents/skills/bili-cover-grid/assets/template-4x3.png)
