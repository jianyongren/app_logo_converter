# Implementation Plan: App Logo 转换程序

**分支**：``（待创建）| **日期**：2026-06-19 | **规格说明**：[spec.md](spec.md)
**输入**：来自 `specs/001-app-logo-convert/spec.md` 的功能规格说明

## Summary（概述）

基于 Python 实现一个跨平台 App Logo 转换程序。输入原始 Logo 图片（PNG/JPG），依次执行**正方形化 → 检测透明边距 → 裁剪为纯净内容**三个公共步骤，然后为 Android（5 个 mipmap 尺寸）、iOS（14 个设备规格）、macOS（7 个尺寸 PNG + 1 个 icns）三个平台分别创建含安全边距的画布并缩放到各级分辨率输出。所有处理在内存中完成，不产生临时文件。使用 Pillow 进行图像处理，利用其内置 icns 保存能力实现原生 macOS .icns 生成。

## Technical Context（技术背景）

**语言/版本**：Python 3.9+（目标 3.11+）
**主要依赖**：
- `argparse`（标准库 — CLI 参数解析，符合宪法"标准库优先"原则）
- `Pillow>=10.0`（图像处理 — resize、png 编码、icns 写入。Pillow 的 IcnsImagePlugin 可在纯 Python 中生成 .icns 文件，无需 iconutil 工具）
**存储**：不适用（全部在进程内存中处理，无持久存储）
**测试**：pytest（符合宪法要求）
**目标平台**：macOS、Linux、Windows（跨平台 CLI 工具）
**项目类型**：CLI 命令行工具
**性能目标**：10 秒内完成所有平台 Logo 生成（SC-001）；单次缩放操作 <200ms
**约束条件**：全部在进程内存中处理，不产生临时文件；目标峰值内存 <128 MB（实际峰值约 20–30 MB）；输出目录以 `output-YYYYMMDD-HHMM` 格式自动命名
**规模/范围**：单一功能的图标转换工具，3 个目标平台，约 30 个输出文件

## Constitution Check

*门禁：必须在第 0 阶段研究前通过。第 1 阶段设计后须重新检查。*

| 门禁项 | 状态 | 说明 |
|--------|------|------|
| **原则一：Python 优先** | ✅ 通过 | Python 3.9+，PEP 8 编码规范，类型注解 |
| **原则一：外部依赖评审** | ✅ 通过 | Pillow 是图像处理的必需依赖，标准库无法替代。已在技术背景中记录理由。 |
| **原则二：CLI 接口优先** | ✅ 通过 | 使用 argparse 标准库解析参数，退出码遵循惯例，支持 `--format json` 和人类可读输出 |
| **原则三：简洁至上（YAGNI）** | ✅ 通过 | 单功能 CLI 工具，职责清晰，无过度抽象 |
| **原则四：测试覆盖** | ✅ 通过 | pytest，核心转换逻辑和 CLI 参数解析均有测试 |
| **原则五：文档同步** | ✅ 通过 | docstring、README、speckit 制品使用简体中文 |

**结论**：所有门禁无违规，无需论证 Exception。

## Project Structure（项目结构）

### 文档（本功能）

```text
specs/001-app-logo-convert/
├── plan.md              # 本文件（/speckit-plan 命令输出）
├── research.md          # 第 0 阶段输出（/speckit-plan 命令）
├── data-model.md        # 第 1 阶段输出（/speckit-plan 命令）
├── quickstart.md        # 第 1 阶段输出（/speckit-plan 命令）
├── contracts/           # 第 1 阶段输出（/speckit-plan 命令）
└── tasks.md             # 第 2 阶段输出（/speckit-tasks 命令 — 非本命令创建）
```

### 源代码（仓库根目录）

```text
src/
├── __init__.py
├── __main__.py          # python -m logo_converter 入口
├── cli.py               # CLI 参数解析（argparse）
├── core/
│   ├── __init__.py
│   ├── canvas.py        # 正方形化 → 透明边距检测 → 裁剪为纯净内容
│   ├── platform.py      # 各平台画布创建、安全边距、缩放输出
│   └── icns.py          # macOS icns 组装（基于 Pillow IcnsImagePlugin）
├── models/
│   ├── __init__.py
│   └── types.py         # 类型定义（OutputManifest、Platform 枚举等）

tests/
├── __init__.py
├── test_canvas.py       # 正方形化和边距检测测试
├── test_platform.py     # 平台画布和输出测试
├── test_cli.py          # CLI 参数解析测试
└── fixtures/            # 测试用图片
    ├── logo-600.png
    ├── logo-500x400.png
    └── logo-512-opaque.png
```

**结构决策**：采用单项目 CLI 结构，以 `src/` 作为源目录。将核心处理逻辑（canvas、platform）和 CLI 入口分离，便于独立测试。models/ 存放类型定义，避免循环依赖。

## Complexity Tracking（复杂度追踪）

所有 Constitution 检查已通过，无需记录复杂度违规。
