# Tasks: App Logo 转换程序

**输入**：来自 `specs/001-app-logo-convert/` 的设计文档
**前置条件**：plan.md（必需），spec.md（User Story必需），research.md，data-model.md，contracts/，quickstart.md

**组织方式**：任务按User Story分组，以支持每个故事的独立实现和测试。

## Format: `[ID] [P?] [Story] Description`

- **[P]**：可并行执行（不同文件，无依赖）
- **[Story]**：该任务所属的User Story（如 US1、US2、US3）
- 描述中须包含确切文件路径

## 路径约定

- **单项目 CLI 工具**：仓库根目录的 `src/`、`tests/`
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

**目标**：实现正方形化、透明边距检测、裁剪为纯净内容的核心处理链。支持 PNG 和 JPG 输入。

**独立测试**：提供一张 600×600 px 图片（居中 500×500 内容，四周 50px 透明），运行测试后验证检测到边距 50px，裁剪后尺寸为 500×500 px。

### User Story 1 的实现

- [X] T007 [US1] 在 src/core/canvas.py 实现 load_image() 函数——加载 PNG/JPG 图片，验证格式，JPG 自动创建 Alpha 通道，返回 RGBA 模式的 PIL.Image 对象。文件路径检查和异常处理。
- [X] T008 [US1] 在 src/core/canvas.py 实现 square_canvas() 函数——短边两侧补充透明像素（Alpha=0），返回正方形 PIL.Image。含偏移量记录。
- [X] T009 [US1] 在 src/core/canvas.py 实现 detect_margins() 函数——四边逐行扫描 Alpha>10 的有效像素，返回 MarginDetectionResult（top/bottom/left/right + safe_margin）。
- [X] T010 [US1] 在 src/core/canvas.py 实现 crop_to_content() 函数——按统一安全边距裁剪正方形画布，返回纯净内容 PIL.Image。
- [X] [P] [US1] 在 tests/test_canvas.py 编写测试——测试正方形化（非正方形输入、已正方形跳过）、边距检测（有透明边距、无边距、不规则透明区域）、裁剪（边距>0、边距=0）、JPG 输入自动加 Alpha 通道、无效格式/损坏文件错误处理。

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

## 阶段 7：优化与横切关注点

**目的**：影响多个User Story的改进

- [X] T027 [P] 创建 README.md——含安装说明、使用示例、参数说明、平台规格列表和常见问题
- [X] T028 运行 quickstart.md 中的所有验证场景——确认 7 个测试场景全部通过
- [X] T029 代码最终审查——确认 PEP 8 合规、类型注解完整、docstring 完善、错误处理覆盖所有场景

---

## Dependencies & Execution Order（依赖与执行顺序）

### 阶段依赖

- **设置（阶段 1）**：无依赖——可立即开始
- **基础设施（阶段 2）**：依赖设置完成——阻塞所有User Story
- **User Story 1（阶段 3）**：依赖基础设施完成——MVP 核心
- **User Story 2（阶段 4）**：依赖 US1 的 canvas 模块——需要 PureContent 作为输入
- **User Story 3（阶段 5）**：依赖 US2——需要 OutputManifest 来自平台输出
- **User Story 4（阶段 6）**：依赖 US3 的 CLI 结构——在现有 CLI 基础上扩展参数
- **优化（阶段 7）**：依赖所有 User Story 完成

### User Story依赖

- **User Story 1（P1）**：基础设施完成后可开始——不依赖其他故事。**🎯 MVP 范围**
- **User Story 2（P1）**：依赖 US1 的 canvas.py 输出做输入——可通过合成 PureContent 图像独立测试
- **User Story 3（P2）**：依赖 US2 的 OutputManifest——manifest 渲染逻辑可独立测试（mock manifest）
- **User Story 4（P3）**：依赖 US3 的 CLI 结构——参数解析逻辑可独立测试

### 每个User Story内部

- 类型定义先于实现
- 核心处理逻辑先于 CLI 集成
- 每个故事完成检查点后再进入下一优先级

### 并行机会

- 阶段 1：T002 和 T003 可并行
- 阶段 2：T004 和 T006 可并行，但依赖 T001
- 阶段 3：T011 测试编写可与其他 US1 任务并行
- 阶段 4：T013（Android）和 T014（iOS）可并行
- 阶段 5/6：仅在有多个开发者时可考虑阶段 6 与阶段 5 部分并行
- 阶段 7：T027 可与其他任务并行

---

## 并行示例：User Story 1

```bash
# 可同时启动的任务：
# T007 load_image() 实现
# T008 square_canvas() 实现
# T011 测试编写（可基于接口提前编写）
```

## 并行示例：User Story 2

```bash
# 可同时启动的任务：
任务：T013 Android 渲染实现
任务：T014 iOS 渲染实现
# 两个平台实现完全独立

# macOS 依赖 iOS 公用规格，建议 iOS 后做或独立实现
```

---

## Implementation Strategy（实施策略）

### MVP 优先（仅User Story 1）

1. 完成阶段 1：设置
2. 完成阶段 2：基础设施
3. 完成阶段 3：User Story 1（正方形化 + 边距检测 + 裁剪）
4. **停止并验证**：通过 pytest 独立测试 US1
5. **MVP 可用**：核心图像处理管道就绪，可通过 Python API 调用

### 增量交付

1. 完成 设置 + 基础设施 → 基础就绪
2. 添加 User Story 1 → 独立测试 → **MVP 里程碑**
3. 添加 User Story 2（Android / iOS / macOS 输出）→ 全平台 Logo 生成完成
4. 添加 User Story 3（结果摘要）→ 输出体验完善
5. 添加 User Story 4（自定义参数）→ CLI 功能完整
6. 优化和文档 → 发布就绪

### 并行团队策略

多人协作时：

1. 团队共同完成 设置 + 基础设施
2. 基础设施完成后：
   - 开发者 A：User Story 1（处理管线）
   - 开发者 B：User Story 2（平台输出），可在 US1 未完成时先用合成 PureContent 测试
3. US1 + US2 完成后：
   - 开发者 A：User Story 3（结果摘要）
   - 开发者 B：User Story 4（自定义参数）
4. 协同完成优化和文档

---

## 备注

- [P] 任务 = 不同文件，无依赖
- [Story] 标签将任务映射到特定User Story以确保可追溯性
- 每个User Story应可独立完成和测试
- 每个任务或逻辑组完成后提交
- 在任何检查点停止以独立验证故事
- 测试用夹具图片（T003）是开发阻塞项——所有测试和手动验证依赖这些图片
