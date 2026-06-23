# Implementation Plan: App Logo 转换程序

**分支**：`001-app-logo-convert` | **日期**：2026-06-22 | **规格说明**：[spec.md](spec.md)
**输入**：来自 `specs/001-app-logo-convert/spec.md` 的功能规格说明

## Summary（概述）

基于 Python 实现一个跨平台 App Logo 转换程序。整体流程为：**正方形化 → 检测透明边距 → 裁剪为纯净内容 → (UI模式/CLI模式) 分支处理 → 按平台创建画布并绘制输出**。

- **UI 模式**（默认）：基于 tkinter 的交互式预览窗口，绿色有效区域框固定，用户通过滑块控制图像缩放比例（50%–150%）、拖拽控制位置偏移，支持同步/独立调整开关，以绿色框为基准裁剪导出。框内图像正常显示、框外以半透明蒙层覆盖。
- **CLI 模式**（`--cli`）：方形纯净内容直接输出方形图标，同时对方形施加圆形蒙版生成圆形图标。

Android 平台输出方形（`ic_launcher.webp`）和圆形（`ic_launcher_round.webp`）两种图标，统一 WebP 格式。方形安全边距约 10%、圆形约 5%。iOS 和 macOS 仅输出方形 PNG 图标。所有处理在内存中完成，不产生临时文件。

## Technical Context（技术背景）

**语言/版本**：Python 3.9+（目标 3.11+）
**主要依赖**：
- `argparse`（标准库 — CLI 参数解析）
- `tkinter`（标准库 — 交互式 UI，零新增依赖）
- `Pillow>=10.0`（图像处理 — resize、PNG/WebP 编解码、icns 写入、ImageTk 集成）
**存储**：不适用（全部在进程内存中处理，无持久存储）
**测试**：pytest（核心图像处理逻辑自动化测试；tkinter UI 行为手动验证）
**目标平台**：macOS、Linux、Windows（跨平台 CLI + GUI 工具）
**项目类型**：CLI + GUI 双模式工具（默认 GUI）
**性能目标**：10 秒内完成所有平台 Logo 生成（SC-001）；UI 滑块预览刷新 <200ms（SC-009）
**约束条件**：全部在进程内存中处理，不产生临时文件；目标峰值内存 <128 MB；输出目录以 `output-YYYYMMDD-HHMM` 格式自动命名；无图形环境时自动回退 CLI
**规模/范围**：跨平台图标转换工具，3 个目标平台，Android 10 个输出文件（5 方形 + 5 圆形），iOS 18 个，macOS 8 个（7 PNG + 1 icns），共约 36 个输出文件
**输入格式**：PNG、JPG/JPEG、WebP（Pillow 原生支持 WebP 解码）

## Constitution Check

*门禁：必须在第 0 阶段研究前通过。第 1 阶段设计后须重新检查。*

| 门禁项 | 状态 | 说明 |
|--------|------|------|
| **原则一：Python 优先** | ✅ 通过 | Python 3.9+，tkinter 标准库实现 GUI，零新增依赖，PEP 8 编码规范，类型注解 |
| **原则一：外部依赖评审** | ✅ 通过 | Pillow 是图像处理的必需依赖，标准库无法替代。已在技术背景中记录理由。 |
| **原则二：CLI 接口优先** | ✅ 通过 | `--cli` 保持 CLI 行为，argparse 解析参数，退出码遵循惯例。UI 为默认模式，CLI 通过 `--cli` 访问。 |
| **原则三：简洁至上（YAGNI）** | ✅ 通过 | 不做纯色背景检测，圆形直接施加蒙版。UI 用 tkinter 最简方案。 |
| **原则四：测试覆盖** | ✅ 通过 | 核心图像处理逻辑（圆形蒙版、缩放裁剪、WebP 编解码）pytest 自动化测试；tkinter 行为手动验证 |
| **原则五：文档同步** | ✅ 通过 | docstring、README、speckit 制品使用简体中文 |

**结论**：所有门禁无违规，无需论证 Exception。

## Project Structure（项目结构）

### 文档（本功能）

```text
specs/001-app-logo-convert/
├── plan.md              # 本文件
├── research.md          # 第 0 阶段输出
├── data-model.md        # 第 1 阶段输出
├── quickstart.md        # 第 1 阶段输出
├── contracts/           # 第 1 阶段输出
└── tasks.md             # 第 2 阶段输出
```

### 源代码（仓库根目录）

```text
src/
├── __init__.py
├── __main__.py          # 修改：根据 --cli 路由到 UI 或 CLI
├── cli.py               # 修改：添加 --cli 标志
├── core/
│   ├── __init__.py
│   ├── canvas.py        # 不变：正方形化 → 透明边距检测 → 裁剪为纯净内容
│   ├── platform.py      # 修改：render_android 增加圆形图标输出；新增 apply_circle_mask()
│   └── icns.py          # 不变
├── models/
│   ├── __init__.py
│   └── types.py         # 修改：新增 ANDROID_ROUND_OUTPUT_SIZES
├── ui/                  # 新增：交互式 UI 模块
│   ├── __init__.py
│   ├── app.py           # 主窗口（Tk, PanedWindow 左右分栏）
│   ├── preview.py       # 预览面板（图标渲染 + 绿色框覆盖层 + 半透明蒙层 + 拖拽交互）
│   └── controls.py      # 同步/独立开关 + 平台复选框 + 缩放滑块 + 导出/重置按钮

tests/
├── __init__.py
├── test_canvas.py       # 不变
├── test_platform.py     # 修改：新增圆形图标测试
├── test_cli.py          # 修改：新增 --cli 参数测试
├── test_ui.py           # 新增：UI 核心逻辑测试（缩放裁剪、模式切换、导出管线）
└── fixtures/
    ├── logo-600.png
    ├── logo-500x400.png
    └── logo-512-opaque.png
```

**结构决策**：在现有单项目 CLI 结构基础上新增 `src/ui/` 包。UI 渲染逻辑（tkinter）与图像处理逻辑分离——`preview.py`/`app.py` 负责渲染和交互，`platform.py`/`canvas.py` 负责图像处理，后者可独立 pytest 测试。

## CLI 模式：圆形图标处理

### 流程

```
pure_content (from US1)
       │
       ├─→ 方形：创建画布 → 居中绘制 → 缩放输出 ic_launcher.webp
       │
       └─→ 圆形：创建画布 → 居中绘制 → apply_circle_mask() → 缩放输出 ic_launcher_round.webp
```

### 圆形蒙版

```python
def apply_circle_mask(img: Image.Image) -> Image.Image:
    """对正方形 RGBA 图像施加内切圆蒙版，圆外 Alpha = 0"""
    size = img.size[0]
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([0, 0, size - 1, size - 1], fill=255)
    img.putalpha(mask)
    return img
```

方形和圆形使用相同的画布规格，区别仅在于圆形额外施加蒙版和圆形使用更小的安全边距（5% vs 10%）。

## 交互式 UI 设计

### 核心概念

- **绿色有效区域框固定不变**：仅作为有效内容区域的边界参考
- **滑块控制图像缩放比例**（50%–150%）：100% = US1 得到的有效图像区域刚好填满绿色框
- **拖拽控制图像位置偏移**：在绿色框内移动图像位置
- **同步/独立开关**：控制滑块和拖拽在方形/圆形之间是联动还是各自独立。同步模式下仅方形面板下方显示一个滑块，双方联动；独立模式下两个面板下方各显示独立滑块，拖拽也只作用于当前面板
- **预览显示**：绿色框内图像正常显示，框外图像以半透明蒙层覆盖
- **导出裁剪**：以绿色框为基准裁剪，不足部分补充透明色

### 主窗口布局

**同步模式**（默认，仅一个全宽滑块，双方联动）：

```
┌─────────────────────────────────────────────────────────┐
│  App Logo Converter                              [− □ ×] │
├─────────────────────────────────────────────────────────┤
│  File: logo.png  │  原始: 600×600                       │
├─────────────────────────────────────────────────────────┤
│  目标平台: [✓ Android]  [✓ iOS]  [✓ macOS]              │
├─────────────────────────────────────────────────────────┤
│  调整模式: [同步 ● / 独立 ○]                             │
├──────────────────────┬───┬──────────────────────────────┤
│  方形预览             │   │  圆形预览                     │
│                      │   │                              │
│  [图像 + 绿色框]      │   │  [图像 + 绿色圆框]             │
│  [框外半透明蒙层]      │   │  [框外半透明蒙层]              │
│                      │   │                              │
├──────────────────────┴───┴──────────────────────────────┤
│  缩放比例: ██████████░░ 100%                             │
├─────────────────────────────────────────────────────────┤
│                   [重置]    [导出]                       │
└─────────────────────────────────────────────────────────┘
```

**独立模式**（两个面板下方各显示独立滑块）：

```
┌─────────────────────────────────────────────────────────┐
│  App Logo Converter                              [− □ ×] │
├─────────────────────────────────────────────────────────┤
│  File: logo.png  │  原始: 600×600                       │
├─────────────────────────────────────────────────────────┤
│  目标平台: [✓ Android]  [✓ iOS]  [✓ macOS]              │
├─────────────────────────────────────────────────────────┤
│  调整模式: [同步 ○ / 独立 ●]                             │
├──────────────────────┬───┬──────────────────────────────┤
│  方形预览             │   │  圆形预览                     │
│                      │   │                              │
│  [图像 + 绿色框]      │   │  [图像 + 绿色圆框]             │
│  [框外半透明蒙层]      │   │  [框外半透明蒙层]              │
│                      │   │                              │
├──────────────────────┼───┼──────────────────────────────┤
│  方形缩放: ████░ 110% │   │  圆形缩放: ████░ 95%         │
├──────────────────────┴───┴──────────────────────────────┤
│                   [重置]    [导出]                       │
└─────────────────────────────────────────────────────────┘
```

### 标注图例

| 元素 | 绘制方式 | 颜色 |
|------|----------|------|
| 有效区域框（方形面板） | 矩形描边，2px | 绿色 `#4CAF50` |
| 有效区域框（圆形面板） | 圆形描边，2px | 绿色 `#4CAF50` |
| 框外半透明蒙层 | 半透明填充 | 灰色 `rgba(128,128,128,0.3)` |

**不绘制外层边框**：预览面板本身即代表完整图标画布。

### 导出管线

```
用户点击"导出选中平台"
    │
    ├─ 以绿色框为基准，裁剪方形预览图像 → 方形有效内容
    │     (超出裁掉，不足补透明色)
    │
    ├─ 以绿色框为基准，裁剪圆形预览图像 → 圆形有效内容
    │
    └─→ 各平台创建画布 → 居中绘制 → 缩放输出
```

## 数据模型变更

与现有 `types.py` 一致的增量变更：

```python
# Android 圆形输出规格（与方形共用 ANDROID_SPEC 的画布尺寸）
ANDROID_ROUND_OUTPUT_SIZES = [
    OutputSize(48,  "mipmap-mdpi",    "ic_launcher_round.webp", 5),
    OutputSize(72,  "mipmap-hdpi",    "ic_launcher_round.webp", 7),
    OutputSize(96,  "mipmap-xhdpi",   "ic_launcher_round.webp", 10),
    OutputSize(144, "mipmap-xxhdpi",  "ic_launcher_round.webp", 15),
    OutputSize(192, "mipmap-xxxhdpi", "ic_launcher_round.webp", 20),
]

# 方形输出规格更新为 WebP
ANDROID_OUTPUT_SIZES = [
    OutputSize(48,  "mipmap-mdpi",    "ic_launcher.webp", 5),
    OutputSize(72,  "mipmap-hdpi",    "ic_launcher.webp", 7),
    OutputSize(96,  "mipmap-xhdpi",   "ic_launcher.webp", 10),
    OutputSize(144, "mipmap-xxhdpi",  "ic_launcher.webp", 15),
    OutputSize(192, "mipmap-xxxhdpi", "ic_launcher.webp", 20),
]
```

## 实现步骤

### 阶段 1：CLI 圆形图标 + WebP 输出

| ID | 任务 | 文件 |
|----|------|------|
| C1 | `ANDROID_OUTPUT_SIZES` 文件名改为 `.webp`；新增 `ANDROID_ROUND_OUTPUT_SIZES` | `src/models/types.py` |
| C2 | 新增 `apply_circle_mask()` 函数 | `src/core/platform.py` |
| C3 | `render_android` 增加圆形图标渲染；WebP 编码输出 | `src/core/platform.py` |
| C4 | 编写圆形图标 + WebP 测试 | `tests/test_platform.py` |

### 阶段 2：交互式 UI

| ID | 任务 | 文件 |
|----|------|------|
| U1 | 创建 `src/ui/` 包结构 | `src/ui/__init__.py` |
| U2 | 实现 `preview.py` — 预览面板（图标渲染 + 绿色框/圆形覆盖层 + 框外半透明蒙层 + 拖拽） | `src/ui/preview.py` |
| U3 | 实现 `controls.py` — 同步/独立开关 + 平台复选框 + 缩放滑块(50%–150%) + 重置/导出按钮 | `src/ui/controls.py` |
| U4 | 实现 `app.py` — 主窗口（左右分栏）、导出管线（绿色框裁剪 + 透明填充 → 平台输出） | `src/ui/app.py` |

### 阶段 3：双模式入口

| ID | 任务 | 文件 |
|----|------|------|
| M1 | CLI 添加 `--cli` 标志；无图形环境自动回退 CLI | `src/cli.py` |
| M2 | `__main__.py` 路由：无 `--cli` → UI，有 `--cli` → CLI | `src/__main__.py` |

### 阶段 4：测试

| ID | 任务 | 文件 |
|----|------|------|
| T1 | 圆形图标输出 + WebP 编码测试 | `tests/test_platform.py` |
| T2 | 绿色框裁剪 + 透明填充逻辑测试 | `tests/test_ui.py` |
| T3 | 同步/独立模式切换、重置逻辑测试 | `tests/test_ui.py` |
| T4 | `--cli` 参数路由测试 | `tests/test_cli.py` |

## Complexity Tracking（复杂度追踪）

所有 Constitution 检查已通过，无需记录复杂度违规。

### 2026-06-22 — 增量更新

更新 plan.md 以对齐 spec.md 中的交互式 UI、圆形图标、双模式入口、Android WebP 统一格式和同步/独立开关等变更。新增 `src/ui/` 包结构，更新 Constitution Check 以反映 tkinter 标准库使用。

**Modified Sections**: Summary, Technical Context, Constitution Check, Project Structure, 新增 CLI 模式/UI 设计/数据模型变更/实现步骤章节

### 2026-06-23 — 增量更新：WebP 输入格式支持

对齐 spec.md 变更——输入图片新增 WebP 格式支持。更新 Technical Context（Pillow 依赖描述从"PNG/WebP 编码"改为"PNG/WebP 编解码"，新增输入格式条目）；同步更新 research.md（#8 从仅编码扩展为编解码）、data-model.md（SourceImage 格式/验证规则/错误类型）、contracts/cli.md（INPUT 参数描述/错误消息格式列表）。

**Modified Sections**: Technical Context（依赖描述、输入格式）
