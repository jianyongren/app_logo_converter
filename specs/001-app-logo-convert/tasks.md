# Tasks: App Logo 转换程序

**输入**：来自 `specs/001-app-logo-convert/` 的设计文档
**前置条件**：plan.md（必需），spec.md（User Story必需），research.md，data-model.md，contracts/，quickstart.md

**组织方式**：任务按User Story分组，以支持每个故事的独立实现和测试。

## Format: `[ID] [P?] [Story] Description`

- **[P]**：可并行执行（不同文件，无依赖）
- **[Story]**：该任务所属的User Story（如 US1、US2、US5）
- 描述中须包含确切文件路径

## 路径约定

- **单项目 CLI + GUI 工具**：仓库根目录的 `src/`、`tests/`
- 结构详见 plan.md 的 Project Structure 章节

---

## 阶段 1：设置（共享基础设施）

**目的**：项目初始化和基本结构

- [X] T001 创建项目目录结构——src/、tests/、tests/fixtures/ 及所有需要的子目录
- [X] T002 [P] 创建 pyproject.toml 配置项目元数据、依赖（Pillow>=10.0）和开发依赖（pytest、pytest-cov）
- [X] T003 [P] 使用 Pillow 脚本生成测试用夹具图片——600×600 px（四周50px透明）、500×400 px（非正方形）、512×512 px（不透明），存入 tests/fixtures/

---

## 阶段 2：基础设施（阻塞性前置条件）

**目的**：任何User Story实现前必须完成的核心基础设施

**⚠️ 关键**：本阶段完成前，不可开始任何User Story的工作

- [X] T004 创建包初始化文件——src/__init__.py、src/core/__init__.py、src/models/__init__.py、tests/__init__.py
- [X] T005 在 src/models/types.py 定义所有核心类型——Platform(enum)、OutputFile、OutputManifest、PlatformSpec、OutputSize dataclasses，以及错误类型 UnsupportedFormatError、ImageLoadError、ImageProcessError
- [X] T006 创建 .gitignore 文件，忽略 __pycache__/、*.pyc、.pytest_cache/、dist/

**检查点**：基础设施就绪——User Story实现现在可以开始

---

## 阶段 3：User Story 1 - 输入原始图片并处理为纯净内容图像 (优先级：P1) 🎯 MVP

**目标**：实现正方形化、透明边距检测、裁剪为纯净内容的核心处理链。支持 PNG、JPG 和 WebP 输入。

**独立测试**：提供一张 600×600 px 图片（居中 500×500 内容，四周 50px 透明），运行测试后验证检测到边距 50px，裁剪后尺寸为 500×500 px。

### User Story 1 的实现

- [X] T007 [US1] 在 src/core/canvas.py 实现 load_image() 函数——加载 PNG/JPG/WebP 图片，验证格式，JPG 和有损 WebP 自动创建 Alpha 通道，返回 RGBA 模式的 PIL.Image 对象。文件路径检查和异常处理。
- [X] T008 [US1] 在 src/core/canvas.py 实现 square_canvas() 函数——短边两侧补充透明像素（Alpha=0），返回正方形 PIL.Image。含偏移量记录。
- [X] T009 [US1] 在 src/core/canvas.py 实现 detect_margins() 函数——四边逐行扫描 Alpha>10 的有效像素，返回 MarginDetectionResult（top/bottom/left/right + safe_margin）。
- [X] T010 [US1] 在 src/core/canvas.py 实现 crop_to_content() 函数——按统一安全边距裁剪正方形画布，返回纯净内容 PIL.Image。
- [X] [P] [US1] 在 tests/test_canvas.py 编写测试——测试正方形化（非正方形输入、已正方形跳过）、边距检测（有透明边距、无边距、不规则透明区域）、裁剪（边距>0、边距=0）、JPG/有损WebP 输入自动加 Alpha 通道、WebP 无损输入保留 Alpha 通道、无效格式/损坏文件错误处理。

**检查点**：此时User Story 1 应完全可用且可独立测试。可通过 Python 交互式导入 src/core/canvas.py 验证处理链。

---

## 阶段 4：User Story 2 - 按平台创建画布并绘制输出 (优先级：P1)

**目标**：基于纯净内容图像为 Android、iOS、macOS 三个平台分别创建含安全边距的画布，缩放到各分辨率并输出到文件系统。

**独立测试**：提供一张纯净内容图像（如 500×500 px），运行全流程后检查输出目录包含所有平台文件，每个文件尺寸符合规格。

### User Story 2 的实现

- [X] T012 [US2] 在 src/core/platform.py 定义平台规格常量——Android(max_size=192, margin_ratio=0.10)、iOS(max_size=1024, margin_ratio=0.05)、macOS(max_size=1024, margin_ratio=0.05)。为每个平台定义 OutputSize 列表（子目录名、文件名、目标分辨率、该分辨率下的安全边距）。iOS 和 macOS 参照 spec.md 中的文件明细表。
- [X] T013 [P] [US2] 在 src/core/platform.py 实现 render_android() 函数——创建 192×192 画布（安全边距 20px），将纯净内容缩放到 152×152 内容区域居中绘制，然后依次缩放到 48/72/96/144/192 px 输出到对应 mipmap 子目录。
- [X] T014 [P] [US2] 在 src/core/platform.py 实现 render_ios() 函数——创建 1024×1024 画布（安全边距 51px），将纯净内容缩放到 922×922 内容区域居中绘制，依次缩放到 spec.md iOS 文件明细表中全部 14 个文件。
- [X] T015 [US2] 在 src/core/icns.py 实现 macOS 输出——创建 1024×1024 画布（安全边距 51px），绘制纯净内容，缩放到 16/32/64/128/256/512/1024 px 7 个尺寸分别输出到 icon_* 子目录。使用 Pillow 的 save() 方法生成 icon.icns（Pillow IcnsImagePlugin 自动处理）。
- [X] T016 [US2] 在 src/core/platform.py 实现 create_output_directory() 函数——按 output-YYYYMMDD-HHMM 格式创建输出目录，复制原始图片到 original/ 子目录。
- [X] T017 [US2] 实现入口函数 convert_logo()——串联 US1（load→square→detect→crop）和 US2（platform render→output directory→file writing），接受 source_path、platforms、output_base 参数，返回 OutputManifest。
- [X] [P] [US2] 在 tests/test_platform.py 编写测试——测试 Android 输出（5个文件、尺寸正确）、iOS 输出（14个文件、尺寸正确）、macOS 输出（7个PNG + icns、尺寸正确）、输出目录结构验证。使用临时目录测试输出。

**检查点**：此时 US1 + US2 应完整可用。运行 `python -m logo_converter <file>` 可生成全部平台 Logo 文件。

---

## 阶段 5：User Story 3 - 查看转换结果摘要 (优先级：P2)

**目标**：转换完成后输出结构化的结果摘要，支持人类可读和 JSON 两种格式。

**独立测试**：运行转换后检查终端输出是否包含输出目录路径和各平台文件列表。`--format json` 输出合法 JSON。

### User Story 3 的实现

- [X] T019 [US3] 在 src/models/types.py 为 OutputManifest 实现 to_text() 方法——输出格式化的摘要文本（含输出目录路径、检测到的边距值、各平台文件列表）。格式参照 contracts/cli.md 中的示例。
- [X] T020 [US3] 在 src/models/types.py 为 OutputManifest 实现 to_dict() 方法——序列化为字典结构，支持 json.dumps() 输出。
- [X] T021 [US3] 在 src/cli.py 集成摘要输出——默认调用 to_text()，根据 --format 参数选择格式。添加 --format json 和 --format text 参数。
- [X] T022 [US3] 在 tests/test_cli.py 编写测试——测试 to_text() 和 to_dict() 输出格式正确性，--format json 输出合法 JSON，默认输出为人类可读文本。

**检查点**：此时 US1 + US2 + US3 完整。转换后终端显示美观的摘要。

---

## 阶段 6：User Story 4 - 自定义输出行为 (优先级：P3)

**目标**：支持通过命令行参数控制输出目录位置和指定生成平台。

**独立测试**：使用 `--output /tmp/test` 参数运行，检查输出目录在指定路径下。使用 `--platform ios` 运行，检查仅 iOS 文件生成。

### User Story 4 的实现

- [X] T023 [US4] 在 src/cli.py 添加 --platform 参数——支持逗号分隔平台列表（android/ios/macos），默认值 "all" 表示所有平台。实现 parse_platforms() 辅助函数进行验证和解析。
- [X] T024 [US4] 在 src/cli.py 添加 --output 参数——接受目录路径作为输出父目录。默认值 "."（当前目录）。实现验证（检查路径可写）。
- [X] T025 [US4] 在 src/cli.py 更新 convert_logo() 调用——传递解析后的 platforms 和 output_base 参数，实现平台筛选逻辑。
- [X] T026 [US4] 在 tests/test_cli.py 编写测试——测试 --platform（单平台、多平台、无效平台值）、--output（自定义路径、不可写路径）、参数组合正确性、--help 和 --version 输出。

**检查点**：所有 User Story 此时完整可用。支持完整的 CLI 参数组合。

---

## 阶段 7：优化与横切关注点（已完成）

- [X] T027 [P] 创建 README.md——含安装说明、使用示例、参数说明、平台规格列表和常见问题
- [X] T028 运行 quickstart.md 中的所有验证场景——确认 7 个测试场景全部通过
- [X] T029 代码最终审查——确认 PEP 8 合规、类型注解完整、docstring 完善、错误处理覆盖所有场景

---

## 阶段 8：User Story 5（CLI 端）— Android 圆形图标 + WebP 统一格式 (优先级：P2)

**目标**：CLI 模式下，Android 方形图标输出改为 `ic_launcher.webp`（WebP 格式），新增圆形图标 `ic_launcher_round.webp`。圆形通过 `apply_circle_mask()` 对纯净内容施加内切圆蒙版实现，使用更小的安全边距（5% vs 10%）。

**独立测试**：CLI 模式下运行 `--cli --platform android`，检查每个 mipmap 目录含 `ic_launcher.webp`（方形）和 `ic_launcher_round.webp`（圆形），圆形图标圆外 Alpha=0，格式为 WebP。

### User Story 5（CLI 端）的实现

- [X] T030 [US5] 在 src/models/types.py 更新 Android 方形 OutputSize 列表——文件名改为 `ic_launcher.webp`；新增 `ANDROID_ROUND_OUTPUT_SIZES` 常量（5 个 mipmap 尺寸，文件名 `ic_launcher_round.webp`，安全边距为方形的一半）

- [X] T031 [US5] 在 src/core/platform.py 新增 `apply_circle_mask(img: Image.Image) -> Image.Image` 函数——对正方形 RGBA 图像施加内切圆蒙版，圆外 Alpha 置 0

- [X] T032 [US5] 修改 src/core/platform.py 中 `render_android()` 函数——增加圆形图标渲染（创建画布 → 居中绘制 → apply_circle_mask → WebP 输出）；方形输出格式改为 WebP

- [X] T033 [US5] 修改 src/core/platform.py 中 `convert_logo()` 函数——Android 平台调用时同时渲染方形和圆形

- [X] T034 [US5] 更新 src/models/types.py 中 `OutputManifest.to_text()` 和 `to_dict()`，使其正确反映 Android 10 个输出文件

- [X] T035 [P] [US5] 在 tests/test_platform.py 新增测试——Android 输出 10 个文件（5 方形 + 5 圆形）、每个圆形图标圆外 Alpha=0、WebP 格式正确、圆形安全边距正确

**检查点**：CLI 模式下 Android 平台输出 10 个 WebP 文件，圆形图标正确施加蒙版。

---

## 阶段 9：User Story 5（UI 端）— 交互式 UI (优先级：P2)

**目标**：实现基于 tkinter 的交互式预览窗口。左侧方形预览（绿色矩形框 + 框外半透明蒙层）、右侧圆形预览（绿色圆形框 + 框外半透明蒙层）。绿色框固定不变，滑块控制图像缩放比例（50%–150%），拖拽控制位置偏移。同步/独立开关控制滑块和拖拽的联动。导出时以绿色框为基准裁剪（超出裁掉、不足补透明色）。

**独立测试**：不传 `--cli` 运行程序，验证 UI 窗口正常显示、滑块调整实时生效、导出文件正确。

### User Story 5（UI 端）的实现

- [X] T036 [US5] 创建 src/ui/ 包目录及 src/ui/__init__.py

- [X] T037 [P] [US5] 在 src/ui/preview.py 实现 `PreviewPanel` 类（tkinter Frame）——渲染预览图像（Pillow → ImageTk）、绘制绿色有效区域框（方形为矩形描边、圆形为圆形描边）、框外半透明蒙层、支持拖拽位置偏移、响应缩放比例变化

- [X] T038 [P] [US5] 在 src/ui/controls.py 实现 `ControlPanel` 类（tkinter Frame）——同步/独立切换开关、平台复选框（Android/iOS/macOS）、缩放滑块（50%–150%，100% = US1 有效图像填满绿色框）、重置按钮（恢复 100% + 居中 + 回同步模式）、导出选中平台按钮

- [X] T039 [US5] 在 src/ui/app.py 实现 `AppLogoConverterUI` 主窗口类——左右分栏（PanedWindow）布局、加载 US1 处理结果、数据流串联（滑块/拖拽 → 预览更新；导出 → 绿色框裁剪 + 透明填充 → platform.py 写文件）、同步/独立模式状态管理（切独立保留各自值、切同步以焦点为基准）

- [X] T040 [US5] 在 src/ui/app.py 实现导出管线——获取当前缩放比例和位置偏移 → 以绿色框为基准裁剪图像 → 各平台 render 输出

- [X] T041 [US5] 在 src/ui/app.py 实现 headless 环境检测——tkinter 初始化失败时自动回退 CLI 模式并提示

**检查点**：UI 模式完整可用。用户可通过图形界面预览和调整后导出。

---

## 阶段 10：双模式入口 + CLI/UI 集成 (优先级：P2)

**目标**：实现 `--cli` 参数路由，默认进 UI、加 `--cli` 进 CLI 模式。`-p` 参数在 UI 模式下作为平台复选框初始选中状态。

**独立测试**：`python -m logo_converter logo.png` 启动 UI；`python -m logo_converter logo.png --cli` 走 CLI 模式；`python -m logo_converter logo.png -p android` 启动 UI 且仅预选 Android。

### 双模式入口的实现

- [X] T042 [US4] 在 src/cli.py 添加 `--cli` 标志（`store_true`），默认 False

- [X] T043 [US4] 修改 src/__main__.py —— 解析参数，无 `--cli` 则 `import ui.app` 启动 UI，有 `--cli` 则走原有 CLI 路径

- [X] T044 [US4] 在 tests/test_cli.py 新增测试——`--cli` 参数解析正确性、默认不传 `--cli` 行为

**检查点**：双模式入口完整。用户可自由切换 CLI 和 UI 模式。

---

## 阶段 11：测试与文档

**目的**：UI 核心逻辑测试覆盖和文档更新

- [X] T045 [P] [US5] 在 tests/test_ui.py 编写测试——`apply_circle_mask()` 圆外像素 Alpha=0、绿色框裁剪逻辑（正常/超出/不足）、缩放比例计算正确性、同步/独立模式状态切换逻辑（保留/联动）、重置恢复逻辑

- [X] T046 更新 README.md——增加 UI 模式使用说明、`--cli` 参数说明、Android 圆形图标说明、WebP 格式说明

- [X] T047 运行 quickstart.md 中全部 8 个验证场景确认通过

---

## 阶段 12：WebP 输入格式支持 (优先级：P2)

**目标**：输入图片新增 WebP 格式支持。Pillow 原生支持 WebP 解码——无损 WebP 含 RGBA 通道直接使用，有损 WebP 无 Alpha 通道时自动创建 Alpha 通道（与 JPG 处理一致）。

**独立测试**：提供 WebP 格式的输入图片（包括无损含透明、有损不含透明两种），运行 `--cli` 后验证正常完成所有平台生成。

### WebP 输入支持的实现

- [X] T048 [US1] 生成 WebP 测试夹具——将 tests/fixtures/logo-600.png 分别转换为无损 WebP（logo-600.webp，保留透明通道）和有损 WebP（logo-600-lossy.webp，无 Alpha），存入 tests/fixtures/

- [X] T049 [P] [US1] 在 tests/test_canvas.py 新增 WebP 输入测试——测试无损 WebP 加载后 Alpha 通道保留、有损 WebP 加载后自动创建 Alpha 通道、WebP 输入后的处理链完整性（正方形化→边距检测→裁剪结果与 PNG 输入结果一致）

- [X] T050 [P] [US1] 在 tests/test_platform.py 新增 WebP 端到端测试——提供 WebP 输入运行全流程，验证各平台输出文件与 PNG 输入结果一致

- [X] T051 更新 quickstart.md 中验证场景，增加 WebP 输入使用示例——`python -m logo_converter tests/fixtures/logo-600.webp --cli`

**检查点**：WebP 输入格式支持完成。用户可使用 PNG、JPG、WebP 三种格式作为输入。

---

## Dependencies & Execution Order（依赖与执行顺序）

### 阶段依赖

- **设置（阶段 1）**：无依赖——已完成
- **基础设施（阶段 2）**：依赖设置——已完成
- **User Story 1（阶段 3）**：依赖基础设施——已完成（MVP 核心）
- **User Story 2（阶段 4）**：依赖 US1——已完成
- **User Story 3（阶段 5）**：依赖 US2——已完成
- **User Story 4（阶段 6）**：依赖 US3——已完成
- **优化（阶段 7）**：依赖所有——已完成
- **User Story 5 CLI 端（阶段 8）**：依赖 US2——可立即开始
- **User Story 5 UI 端（阶段 9）**：依赖阶段 8（共用 `apply_circle_mask`、输出规格）
- **双模式入口（阶段 10）**：依赖阶段 9（UI 入口需要 app.py）
- **测试与文档（阶段 11）**：依赖阶段 8–10
- **WebP 输入（阶段 12）**：依赖阶段 7（US1–US4 已稳定）

### User Story 依赖

- **US1（P1）**：基础设施完成后可开始。**🎯 MVP 范围**——已完成
- **US2（P1）**：依赖 US1 的 canvas.py——已完成
- **US3（P2）**：依赖 US2——已完成
- **US4（P3）**：依赖 US3——已完成
- **US5（P2）**：依赖 US2 的 platform.py 输出管线。CLI 端和 UI 端可部分并行

### 每个 User Story 内部

- 数据模型优先于处理逻辑
- 核心处理逻辑优先于 UI 集成
- 测试优先于文档

### 并行机会

- 阶段 8：T035 测试可与 T030–T034 实现并行（基于接口提前编写）
- 阶段 9：T037（preview.py）和 T038（controls.py）可并行（不同文件）
- 阶段 11：T045（test_ui.py）和 T046（README）可并行
- 阶段 12：T049（test_canvas.py）和 T050（test_platform.py）可并行（不同测试文件）

---

## 并行示例：阶段 8（US5 CLI 端）

```bash
# 可同时启动的任务：
任务：T030 更新 types.py 模型（ANDROID_ROUND_OUTPUT_SIZES）
任务：T031 实现 apply_circle_mask()（platform.py）

# T032 render_android 改造依赖 T030 + T031 完成后
# T035 测试可在 T030/T031 完成后基于接口编写
```

## 并行示例：阶段 12（WebP 输入）

```bash
# T048 生成夹具后，以下可同时启动：
任务：T049 新增 test_canvas.py WebP 输入测试
任务：T050 新增 test_platform.py WebP 端到端测试

# T051 更新文档依赖 T048–T050 完成
```

## 并行示例：阶段 9（US5 UI 端）

```bash
# 可同时启动的任务：
任务：T037 实现 preview.py（PreviewPanel）
任务：T038 实现 controls.py（ControlPanel）

# T039 app.py 主窗口依赖 T037 + T038 完成后串联
```

---

## Implementation Strategy（实施策略）

### 当前状态

阶段 1–7 全部完成。CLI 模式可正常运行，Android 输出 5 个 `ic_launcher.png` 文件（PNG 格式）。

### 新一轮增量交付

1. 完成阶段 8：CLI 端圆形图标 + WebP 格式 → **CLI 增加 Android 圆形图标** milestone
2. 完成阶段 9：交互式 UI → **图形界面预览调整** milestone
3. 完成阶段 10：双模式入口 → **CLI/UI 自由切换**
4. 完成阶段 11：测试与文档 → **发布就绪**
5. 完成阶段 12：WebP 输入支持 → **支持 PNG/JPG/WebP 三种输入格式**

---

## 备注

- [P] 任务 = 不同文件，无依赖
- [Story] 标签将任务映射到特定User Story以确保可追溯性
- 每个User Story应可独立完成和测试
- 每个任务或逻辑组完成后提交
- 在任何检查点停止以独立验证故事
- 阶段 8–12 共 22 个新任务（T030–T051）
