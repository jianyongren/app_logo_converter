# App Logo Converter

跨平台 App Logo 转换工具。输入一张原始 Logo 图片，自动生成 Android、iOS、macOS 三个平台所需的全部尺寸和格式。

![App Logo Converter UI](docs/screenshots/AppLogoConverter.png)

## 功能

- **智能处理**：自动正方形化、检测透明边距、裁剪为纯净内容
- **双模式运行**：
  - **交互式 UI**（默认）：可视化预览方形/圆形图标效果，支持同步/独立调整缩放和位置偏移
  - **CLI 模式**（`--cli`）：命令行批处理，适合 CI/CD 集成
- **多平台输出**：
  - **Android**：10 个 WebP 文件（5 个方形 `ic_launcher.webp` + 5 个圆形 `ic_launcher_round.webp`），方形安全边距约 10%、圆形约 5%
  - **iOS**：18 个 PNG 文件（20×20 ~ 1024×1024），安全边距约 5%
  - **macOS**：7 个 PNG 尺寸 + icon.icns，安全边距约 5%
- **多格式输入**：支持 PNG、JPG/JPEG、WebP 三种常见图片格式
- **全内存处理**：不产生临时文件
- **纯 Python**：基于 Pillow，无需系统工具（无需 iconutil）

## 安装依赖

```bash
pip install "Pillow>=10.0"
```

## 使用

### 交互式 UI（默认）

```bash
# 启动交互式 UI
python -m src logo.png

# 启动 UI 并预选平台
python -m src logo.png --platform android
```

UI 提供：
- 左右分栏对比预览（方形 / 圆形）
- 同步/独立调整开关
- 缩放滑块（50%–150%）
- 拖拽调整图像位置
- 平台复选框选择导出目标
- 重置 / 导出按钮

### CLI 模式

```bash
# 基本用法（生成所有平台）
python -m src logo.png --cli

# 指定输出目录
python -m src logo.png --cli --output ~/assets

# 仅生成特定平台
python -m src logo.png --cli --platform android
python -m src logo.png --cli --platform ios,macos

# JSON 格式输出
python -m src logo.png --cli --format json

# 查看帮助
python -m src --help
```

### HEADLESS 环境

在无图形界面的环境（SSH、CI 服务器）中运行，程序会自动检测并回退到 CLI 模式。

## 参数

| 参数 | 说明 |
|------|------|
| `INPUT` | 输入 Logo 图片路径（PNG、JPG 或 WebP） |
| `--cli` | 使用 CLI 模式（跳过交互式 UI） |
| `-o, --output` | 输出目录的父目录路径（默认：当前目录） |
| `-p, --platform` | 目标平台，逗号分隔（android/ios/macos），默认全部。UI 模式下作为初始选中状态 |
| `-f, --format` | 结果摘要格式（text/json），默认 text（仅 CLI 模式） |
| `-h, --help` | 显示帮助信息 |
| `-v, --version` | 显示版本信息 |

## 输出目录结构

```
output-YYYYMMDD-HHMM/
├── original/                    # 原始输入图片副本
├── android/                     # Android 平台
│   ├── mipmap-mdpi/             #   ic_launcher.webp + ic_launcher_round.webp (48×48)
│   ├── mipmap-hdpi/             #   (72×72)
│   ├── mipmap-xhdpi/            #   (96×96)
│   ├── mipmap-xxhdpi/           #   (144×144)
│   └── mipmap-xxxhdpi/          #   (192×192)
├── ios/                         # iOS 平台
│   ├── iphone-notification/     #   40×40, 60×60
│   ├── iphone-settings/         #   58×58, 87×87
│   ├── iphone-spotlight/        #   80×80, 120×120
│   ├── iphone-app/              #   120×120, 180×180
│   ├── ipad-notification/       #   20×20, 40×40
│   ├── ipad-settings/           #   29×29, 58×58
│   ├── ipad-spotlight/          #   40×40, 80×80
│   ├── ipad-app/                #   76×76, 152×152
│   ├── ipad-pro-app/            #   167×167
│   └── app-store/               #   1024×1024
└── macos/                       # macOS 平台
    ├── icon_16x16/              #   16×16
    ├── icon_32x32/              #   32×32
    ├── icon_64x64/              #   64×64
    ├── icon_128x128/            #   128×128
    ├── icon_256x256/            #   256×256
    ├── icon_512x512/            #   512×512
    ├── icon_1024x1024/          #   1024×1024
    └── icon.icns                #   整合所有尺寸
```

## 开发

```bash
# 安装开发依赖
pip install pytest pytest-cov

# 运行测试
pytest tests/ -v

# 带覆盖率
pytest tests/ --cov=src --cov-report=term
```

## 技术栈

- Python 3.9+（目标 3.11+）
- Pillow（图像处理、缩放、PNG/WebP/ICNS 编码）
- tkinter（交互式 UI，标准库）
- argparse（CLI 参数解析，标准库）
- pytest（测试框架）

## 许可

MIT
