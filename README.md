# build-jianying-drafts

一个面向 Codex 的剪映专业版草稿 Skill：把图片、口播、BGM 和剪映内置表情包整理成可直接打开的本地草稿，并规避剪映 11.x 时间线加密造成的“草稿双击打不开”。

> 当前流程在 Windows + 剪映专业版 11.x 上验证。它不是剪映官方项目，也不包含任何口播、图片、音乐或贴纸素材。

## 它解决什么问题

传统的“AI 剪视频”往往只生成一个成片，后续很难精修。这个 Skill 的目标是生成一个仍可在剪映里继续编辑的草稿：

- 理解口播内容，把多张图片按语义和时间对应到时间线；
- 单张图时让画面覆盖整段口播；
- 口播、BGM 分轨，BGM 自动循环到项目结尾；
- 按分贝设置音量，避免把 dB 数值直接写进剪映的线性音量字段；
- 从剪映缓存中寻找真正的内置贴纸素材，支持 GIF 动态表情；
- 每个图片段落放一个右下角表情包；
- 以“新建同级草稿”的方式安装，保留原工程并避免破坏加密时间线；
- 在安装前验证素材路径、轨道、时长和 BGM 音量。

## 这次实战中最重要的结论

1. **不要直接改迁移后的时间线文件。** 剪映 11.x 会把活动时间线保存在 `Timelines/<时间线ID>/draft_content.json`，该文件由剪映管理。把普通 JSON 覆盖进去，会出现草稿卡片存在但双击打不开。
2. **完整内容要一次放进新的明文草稿。** 图片、口播、BGM、贴纸、音量都先在临时目录完成，再用新 ID 安装成一个同级新草稿，让剪映首次打开时自行迁移。
3. **关闭窗口不一定等于完全退出。** 写入正式草稿目录前，要确认剪映窗口和后台 `JianyingPro` 进程都已关闭。
4. **“素材区里有 BGM”不等于“时间线上有 BGM”。** 必须检查独立的 `BGM` 音频轨道、片段覆盖范围和素材路径。
5. **贴纸封面不等于动态贴纸。** 用户截图只用于辨认；静态 PNG 可能只是 GIF 的封面，需要在缓存中寻找对应动画版本。
6. **分贝要换算。** 剪映草稿使用线性倍率：`linear = 10^(dB/20)`。例如：
   - BGM `-20.5 dB` → `0.0944060876285924`
   - 口播 `+9.9 dB` → `3.126079367123955`

## 推荐的完整预设

在提示词中写“沿用完整预设”时，建议采用：

| 项目 | 默认值 |
|---|---|
| 口播音量 | `+9.9 dB` |
| BGM 音量 | `-20.5 dB` |
| BGM 时长 | 循环至口播结束，末段裁切到精确时长 |
| 表情包 | 每个图片段落一个 |
| 表情包位置 | 右下角，保留安全边距 |
| 动态表情 | 使用真实 GIF/动画素材，并循环原始动画周期 |
| 草稿写入 | 新建同级草稿，不覆盖原工程 |

BGM 文件必须由使用者提供或在提示词中指定；本仓库不分发音乐。若没有可用 BGM，AI 应明确说明，而不是假装已添加。

## 安装 Skill

### 方式一：克隆到 Codex Skills 目录

```powershell
git clone https://github.com/miazhang79/build-jianying-drafts.git
Copy-Item -LiteralPath ".\build-jianying-drafts\build-jianying-drafts" `
  -Destination "$env:USERPROFILE\.codex\skills\build-jianying-drafts" `
  -Recurse
```

如果目标文件夹已经存在，请先自行备份并比较内容，不要直接覆盖正在使用的版本。重启 Codex 或新开一个任务后即可识别。

### 方式二：仅下载

下载仓库 ZIP，解压后把仓库内层的 `build-jianying-drafts` 文件夹放到：

```text
C:\Users\<用户名>\.codex\skills\build-jianying-drafts
```

安装正确时，该目录里应直接存在 `SKILL.md`，不能再多套一层目录。

## 使用前准备

- Windows；
- 剪映专业版 11.x；
- Codex；
- Python 3；
- Pillow（贴纸缓存检索脚本需要）：

```powershell
python -m pip install Pillow
```

准备自己的素材：

```text
D:\AI视频\项目A\图片\
D:\AI视频\项目A\口播.mp3
D:\AI视频\公共素材\bgm.mp3
```

不要把素材放进本仓库，也不要把带有个人信息的绝对路径提交到 GitHub。

## 最省事的调用方式

在任意新对话中直接写：

```text
请使用 `build-jianying-drafts` skill。
图片目录：D:\AI视频\项目A\图片
口播：D:\AI视频\项目A\口播.mp3
BGM：D:\AI视频\公共素材\bgm.mp3

请理解口播后按语义匹配图片，沿用完整预设：口播 +9.9 dB，
BGM -20.5 dB 并循环到结尾；每张图对应一个剪映内置表情包，
放在右下角，能动的表情必须使用动态版本。生成新的剪映草稿，
不要覆盖原草稿。完成后告诉我新草稿名称。
```

只有一张图时：

```text
请使用 `build-jianying-drafts` skill。
图片：D:\AI视频\项目B\价格表.png
口播：D:\AI视频\项目B\口播.mp3
BGM：D:\AI视频\公共素材\bgm.mp3

全程使用这一张图，沿用完整预设，生成一个新的剪映草稿。
```

如果想指定贴纸，可以附上贴纸在剪映里的截图，并写明“截图仅用于查找内置素材，不要把界面截图裁进视频”。

## 完整操作流程

### 1. 整理输入

先明确图片目录、口播文件、BGM 文件、画幅和表情需求。多张图不要只按文件名机械排序；应先转写或理解口播，再为每段内容选择最匹配的图片。

推荐的分段原则：

- 一个完整观点或一个产品型号对应一个画面段落；
- 切点放在语义停顿处，避免半句话换图；
- 图片不足时可以延长最相关画面，不要随机重复；
- 单张表格或信息图可覆盖整段口播。

### 2. 生成临时明文草稿

所有修改先在工作目录完成。临时草稿至少应包含：

```text
draft_content.json
draft_meta_info.json
draft_cover.jpg
```

此时加入：

- 主画面轨道；
- 名为 `口播` 的音频轨道；
- 名为 `BGM` 或以 `BGM` 开头的独立音频轨道；
- 贴纸/覆盖轨道；
- 新的草稿 ID、内容 ID 和正确的项目时长。

不要从已经打开迁移过的草稿复制 `Timelines`、`.backup`、`.locked`、`template-2.tmp` 或 `draft_content.json.bak`。

### 3. 设置口播和 BGM

剪映草稿内的音量是线性倍率，不是 dB。换算公式：

```text
linear = 10^(dB/20)
```

仓库提供的脚本可以克隆一个明文临时草稿，并调整指定音频轨道：

```powershell
python .\build-jianying-drafts\scripts\clone-set-audio-track-volume.py `
  --source-draft "D:\AI视频\staging\项目A" `
  --output-root "D:\AI视频\staging" `
  --draft-name "项目A_口播增强" `
  --track-name "口播" `
  --db 9.9
```

BGM 需要单独成轨，并从 0 秒开始重复到项目结尾。最后一个循环片段应裁短，使总结束时间与口播完全一致。

### 4. 查找剪映内置表情包

先在剪映里点开或预览目标贴纸，使素材进入本地缓存。然后关闭剪映，再生成最近缓存素材的联系表：

```powershell
python .\build-jianying-drafts\scripts\catalog-sticker-cache.py `
  --output-dir "D:\AI视频\sticker-review" `
  --limit 320
```

打开生成的 `contact_1.png`、`contact_2.png` 和 `index.json`，确认正确封面。若目标应当是动态贴纸，而找到的是 PNG，再搜索最相似的 GIF：

```powershell
python .\build-jianying-drafts\scripts\find-animated-sticker-variant.py `
  --target "D:\AI视频\sticker-review\目标封面.png" `
  --output-dir "D:\AI视频\sticker-review\animated" `
  --copy-best
```

检查 `contact.jpg` 和匹配分数后再使用。把确认过的素材复制到稳定的项目素材目录，不要让正式草稿长期引用随时可能被清理的缓存路径。

### 5. 安装前验证

无需关闭剪映即可先进行只读验证：

```powershell
& .\build-jianying-drafts\scripts\install-fresh-draft.ps1 `
  -SourceDraft "D:\AI视频\staging\项目A_完成" `
  -DraftName "项目A_AI剪辑_待安装" `
  -RequireBgm `
  -ExpectedBgmDb -20.5 `
  -ValidateOnly
```

验证至少应确认：

- 所有图片、口播、BGM、贴纸路径真实存在；
- 口播轨道存在且覆盖完整；
- BGM 轨道存在、音量正确并覆盖全程；
- 每个图片段落有且只有一个对应表情包；
- 动态贴纸使用动画源，不是静态封面；
- 项目总时长和口播时长一致；
- 临时草稿不含迁移/加密产物。

### 6. 关闭剪映并安装新草稿

关闭剪映主窗口，再确认后台没有 `JianyingPro` 进程。然后执行：

```powershell
& .\build-jianying-drafts\scripts\install-fresh-draft.ps1 `
  -SourceDraft "D:\AI视频\staging\项目A_完成" `
  -DraftName "项目A_AI剪辑_YYYYMMDD" `
  -RequireBgm `
  -ExpectedBgmDb -20.5
```

安装器会拒绝覆盖同名草稿、刷新 ID，并通过临时目录原子安装到剪映草稿根目录。

### 7. 第一次打开后的人工验收

AI 只能验证文件结构，不能在未打开剪映的情况下声称界面已经成功。请在剪映中检查：

- 新草稿可以双击打开；
- 图片切换与口播语义一致；
- 时间线上能看到独立的口播和 BGM 轨道；
- BGM 明显低于口播，但全程连续；
- 口播音量为预期值；
- 表情包在右下角，没有遮挡核心文字；
- 动态表情确实会动，且没有被拉成慢动作；
- 原草稿仍能正常打开。

## 常见问题

### 草稿卡片有了，但双击打不开

最常见原因是把普通 JSON 写进了剪映已经加密的活动时间线。停止继续覆盖，关闭剪映，恢复原时间线的最近可用备份；修复内容应装进一个全新的同级草稿。

### 时间线上没有 BGM

素材被导入不代表已经进入时间线。检查是否真的存在 `BGM*` 音频轨道、轨道里是否有片段、素材路径是否有效，以及片段是否从 0 秒覆盖到项目结尾。安装时使用 `-RequireBgm -ExpectedBgmDb -20.5` 可阻止漏轨草稿进入正式目录。

### 表情包不动

很可能用了搜索封面的 PNG。用 `find-animated-sticker-variant.py` 在缓存 GIF 中比对，检查联系表后换成真实动画文件；动画较短时应重复循环，而不是把一秒动画整体拉长。

### 改完音量，打开后没变化

如果修改的是旧草稿根目录文件，而剪映实际读取的是迁移后的活动时间线，界面不会采用该修改。请在明文临时草稿中完成音量修改，再安装为新草稿。

### 已经关闭剪映，安装器仍提示正在运行

主窗口关闭后后台进程可能仍在保存或同步。等待片刻并在任务管理器确认 `JianyingPro` 全部退出，再重试。不要在进程仍运行时强行写入正式草稿目录。

## 仓库结构

```text
.
├── README.md
├── LICENSE
└── build-jianying-drafts
    ├── SKILL.md
    ├── agents
    │   └── openai.yaml
    ├── references
    │   ├── jianying-11.3-layout.md
    │   └── stickers-and-audio.md
    └── scripts
        ├── catalog-sticker-cache.py
        ├── clone-set-audio-track-volume.py
        ├── find-animated-sticker-variant.py
        └── install-fresh-draft.ps1
```

## 安全与隐私

- 不要提交自己的口播、图片、BGM、剪映缓存或完整草稿；
- 不要在 issue、日志或截图中暴露用户名、绝对路径、账号信息和商业素材；
- 所有写入操作先针对临时明文草稿；
- 永远保留原草稿，并以新名称安装；
- 本项目不能保证兼容未来版本的剪映，升级后请先用副本测试。

## License

[MIT](LICENSE)
