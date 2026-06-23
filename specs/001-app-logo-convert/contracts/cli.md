# CLI Interface Contract: App Logo 转换程序

## 1. 入口点

```
python -m logo_converter [OPTIONS] <INPUT>
```

或安装后的直接调用：

```
logo-converter [OPTIONS] <INPUT>
```

## 2. 位置参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `INPUT` | `str`（文件路径） | 是 | 输入 Logo 图片路径（PNG、JPG 或 WebP） |

## 3. 可选参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `-o, --output` | `str`（目录路径） | `.`（当前目录） | 输出目录的父目录路径。程序在此路径下创建 `output-YYYYMMDD-HHMM/` 目录 |
| `-p, --platform` | `str`（逗号分隔） | `all` | 目标平台。可选值：`android`、`ios`、`macos`。支持组合：`android,macos` |
| `--cli` | — | — | 使用 CLI 模式运行（跳过交互式 UI）。默认不使用 CLI 模式，启动交互式 UI |
| `-f, --format` | `str` | `text` | 结果摘要输出格式。可选值：`text`、`json`（仅 CLI 模式有效） |
| `-h, --help` | — | — | 显示帮助信息并退出 |
| `-v, --version` | — | — | 显示版本信息并退出 |

## 4. 退出码

| 退出码 | 含义 | 说明 |
|--------|------|------|
| `0` | 成功 | 所有平台 Logo 生成完毕 |
| `1` | 输入错误 | 文件不存在、格式不支持、参数错误等 |
| `2` | 处理错误 | 图像处理过程中发生错误 |

## 5. 标准输出

### 默认格式（`--format text`）

```
✓ App Logo 转换完成
  输出目录：/path/to/output-YYYYMMDD-HHMM/
  检测安全边距：42 px

  ── Android ──
  ✓ mipmap-mdpi/    ic_launcher.webp (48×48)
  ✓ mipmap-mdpi/    ic_launcher_round.webp (48×48)
  ✓ mipmap-hdpi/    ic_launcher.webp (72×72)
  ✓ mipmap-hdpi/    ic_launcher_round.webp (72×72)
  ...（以下省略）
  ── iOS ──
  ✓ iphone-notification/ (40×40, 60×60)
  ...（以下省略）
```

### JSON 格式（`--format json`）

```json
{
  "output_dir": "/path/to/output-YYYYMMDD-HHMM",
  "detected_margin": 42,
  "original_copy": "/path/to/output-YYYYMMDD-HHMM/original/logo.png",
  "platforms": {
    "android": [
      {"directory": "mipmap-mdpi", "filename": "ic_launcher.webp", "size": 48},
      {"directory": "mipmap-mdpi", "filename": "ic_launcher_round.webp", "size": 48},
      {"directory": "mipmap-hdpi", "filename": "ic_launcher.webp", "size": 72}
    ],
    "ios": [],
    "macos": []
  }
}
```

## 6. 错误输出（stderr）

所有错误信息输出到 stderr，退出码非 0。

```
错误：文件 "not-exists.png" 不存在
```

```
错误：不支持的图片格式 "logo.gif"（支持的格式：PNG, JPG/JPEG, WebP）
```

异常场景输出完整 Python 异常堆栈到 stderr：

```
错误：处理图片时发生异常
Traceback (most recent call last):
  ...
```

## 7. 参数验证规则

| 规则 | 行为 |
|------|------|
| INPUT 文件不存在 | 输出错误信息到 stderr，退出码 1 |
| INPUT 格式不支持 | 输出错误信息到 stderr，退出码 1 |
| --platform 值无效 | 输出支持的平台列表，退出码 1 |
| --format 值无效 | 输出支持的值（text/json），退出码 1 |
| --output 路径不可写 | 输出错误信息到 stderr，退出码 1 |
| 图片处理过程中出错 | 输出异常堆栈到 stderr，退出码 2 |

## 8. 使用示例

```bash
# 基本用法（默认启动交互式 UI）
logo-converter logo.png

# CLI 模式（生成所有平台）
logo-converter logo.png --cli

# CLI 模式 + 指定输出目录
logo-converter logo.png --cli --output ~/projects/my-app/assets

# CLI 模式 + 仅生成特定平台
logo-converter logo.png --cli --platform android
logo-converter logo.png --cli --platform ios,macos

# CLI 模式 + JSON 格式输出
logo-converter logo.png --cli --format json

# 组合使用
logo-converter logo.png --cli -o ./output -p ios,macos -f json

# 查看帮助
logo-converter --help

# 查看版本
logo-converter --version
```

## 9. 依赖关系

程序入口 `cli.py` 调用 `core/` 模块执行处理流程，后者使用 `models/` 中的类型定义。完整调用链：

```
__main__.py（入口路由）
  ├── --cli → cli.py（CLI 模式）
  │            └── core/canvas.py（正方形化 → 边距检测 → 裁剪）
  │            └── core/platform.py（各平台画布 → 缩放 → 输出）
  │            └── core/icns.py（macOS icns 组装）
  │            └── models/types.py（OutputManifest 构建与序列化）
  │
  └── 默认 → ui/app.py（交互式 UI 模式）
              └── ui/preview.py（预览面板 + 覆盖层）
              └── ui/controls.py（滑块 + 开关 + 按钮）
              └── core/platform.py（导出管线）
```
