# 简谱转 MIDI 生成器

把**纯文本简谱**批量转换成 **MIDI 音乐文件**，并可选地把歌词写入 MIDI 的 Lyrics 元事件。

无需命令行参数：所有可调选项都在脚本顶部的「参数设置区」。

## 功能特点

- 简谱数字 `1`–`7` 映射为大调音阶（C D E F G A B）
- 支持记号：
  | 记号 | 含义 |
  | --- | --- |
  | `#` | 升半音 |
  | `+` | 升八度（可叠加） |
  | `-` | 降八度（可叠加） |
  | `*` | 时值 ×2（可叠加） |
  | `8` | 附点，时值 ×1.5 |
  | `.` | 时值 ÷2 |
- 文件前三行指定**调号、BPM、拍号**
- 附带歌词清洗脚本：从 KRC/QRC 等歌词文本中提取汉字，逐字成行

## 目录结构

```
midishengcheng/
├── zhuan.py        # 简谱 txt → MIDI
├── zhuan.bat       # 双击运行 zhuan.py
├── guci.py         # 歌词清洗脚本
├── geci.bat        # 双击运行 guci.py
├── midi/           # 简谱 txt 输入，生成的 .mid 输出
├── geci/           # 歌词 txt
├── requirements.txt
├── .gitignore
└── README.md
```

## 环境要求

- Python 3.8+
- [mido](https://mido.readthedocs.io/)

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 准备简谱 txt（放入 `midi/`）

格式：前三行为参数，之后每行一个音符。

```text
0        ← 第 1 行：调号（整体升降的半音数，0 为原调）
120      ← 第 2 行：BPM
4/4      ← 第 3 行：拍号
1        ← 以下每行一个音：1-7 为音高，无数字为休止
2*
3
5+
6#.
```

### 2. 准备歌词（可选，放入 `geci/`）

如果是 KRC / QRC 之类的歌词文本，先运行 `geci.bat`（或 `guci.py`）清洗：

- 删除 `karaoke.songname` / `karaoke.singer` 标签行
- 删除所有非中文字符
- 每个汉字单独成行

生成 MIDI 时，脚本会优先匹配与简谱**同名**的歌词文件；若无同名文件，则使用歌词文件夹中的第一个 txt。

### 3. 运行

任选其一：

- 双击 `zhuan.bat`
- 在 VS Code 中打开 `zhuan.py`，按 `F5` / 点右上角运行
- `python zhuan.py`

生成的 `.mid` 与简谱 txt 同名，保存在 `midi/` 中。

## 参数设置区

打开 `zhuan.py`，修改顶部变量即可（无需命令行参数）：

```python
MIDI_FOLDER = './midi'    # 简谱 txt 所在文件夹（生成的 .mid 也放这里）
GECI_FOLDER = './geci'    # 歌词 txt 所在文件夹
TICKS_PER_BEAT = 480      # 每个四分音符的 tick 数
VELOCITY = 80             # 音符力度（0-127）
```

## 常见问题

| 问题 | 说明 |
| --- | --- |
| 提示 `Lyrics file None not found` | 歌词文件夹为空，MIDI 仍会正常生成（纯音乐） |
| 提示 `No module named mido` | 先执行 `pip install -r requirements.txt` |
| 中文乱码 / 报编码错误 | 简谱与歌词 txt 需保存为 **UTF-8** 编码 |
| 音高整体偏高或偏低 | 调整 txt 第一行的调号数值 |

## 许可证

[MIT](LICENSE)
