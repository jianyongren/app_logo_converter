# Quickstart: App Logo 转换程序验证指南

## 前置条件

- Python 3.9+（推荐 3.11+）
- 安装依赖：`pip install Pillow>=10.0`
- 开发测试：`pip install pytest pytest-cov`

## 设置

```bash
# 克隆仓库并进入项目目录
git clone <repo-url>
cd app_logo_converter

# 安装依赖
pip install Pillow>=10.0

# 安装开发依赖（如需运行测试）
pip install pytest pytest-cop
```

## 验证场景

### 场景 1：CLI 模式完整转换（P1 — User Story 1 + 2）

验证三个公共步骤（正方形化 → 边距检测 → 裁剪）和全平台 CLI 输出。

```bash
# 使用测试用 600×600 px 图片（居中 500×500 内容，四周 50px 透明）
python -m logo_converter tests/fixtures/logo-600.png --cli
```

**预期结果**：
- 终端输出结果摘要，包含输出目录路径和检测到的边距值
- Android 每个 mipmap 目录含 `ic_launcher.webp`（方形）和 `ic_launcher_round.webp`（圆形）
- 输出目录结构如下：
  ```
  output-YYYYMMDD-HHMM/
  ├── original/logo.png
  ├── android/（5 个 mipmap 子目录，每个含 2 个 webp 文件）
  ├── ios/（10 个子目录）
  └── macos/（7 个子目录 + icon.icns）
  ```
- 检测到的边距应为 50 px
- 总耗时 < 10 秒

### 场景 2：非正方形输入（P1 — User Story 1）

验证 500×400 px 输入的正方形化处理。

```bash
python -m logo_converter tests/fixtures/logo-500x400.png --cli --format json
```

**预期结果**：
- 先正方形化为 500×500 px
- 裁剪后的纯净内容尺寸 = (500 - 2 × safe_margin) × (500 - 2 × safe_margin)
- JSON 输出包含 `detected_margin` 字段

### 场景 3：无透明边距输入（P1 — User Story 1）

验证 512×512 px 不透明图片的处理。

```bash
python -m logo_converter tests/fixtures/logo-512-opaque.png --cli
```

**预期结果**：
- 正方形化步骤跳过（已是正方形）
- 检测到边距为 0
- 裁剪后的纯净内容尺寸仍为 512×512 px

### 场景 4：交互式 UI 模式（P2 — User Story 5）

验证默认 UI 模式启动和基本操作。

```bash
python -m logo_converter tests/fixtures/logo-600.png
```

**预期结果**：
- 弹出交互式 UI 窗口
- 左侧方形预览、右侧圆形预览
- 默认同步模式、绿色有效区域框固定
- 框外图像以半透明蒙层覆盖
- 可拖动滑块调整缩放、拖拽图像调整位置
- 点击"导出选中平台"生成文件

### 场景 5：CLI 指定输出目录和平台（P3 — User Story 4）

```bash
# 仅 Android
python -m logo_converter logo.png --cli --platform android

# 多平台
python -m logo_converter logo.png --cli --platform ios,macos

# 指定输出目录
python -m logo_converter logo.png --cli --output /tmp/test-output
```

**预期结果**：
- `--platform android`：输出目录仅含 `original/` 和 `android/`
- `--platform ios,macos`：输出目录含 `original/`、`ios/`、`macos/`
- `--output`：目录位于 `/tmp/test-output/output-YYYYMMDD-HHMM/`

### 场景 6：CLI JSON 格式输出（P2 — User Story 3）

```bash
python -m logo_converter logo.png --cli --format json
```

**预期结果**：
- 终端输出合法的 JSON 对象
- JSON 包含 `output_dir`、`detected_margin`、`platforms` 字段

### 场景 7：错误处理

```bash
# CLI 模式 — 文件不存在
python -m logo_converter nonexistent.png --cli

# CLI 模式 — 不支持的格式
python -m logo_converter logo.gif --cli

# CLI 模式 — 无效平台参数
python -m logo_converter logo.png --cli --platform windows
```

**预期结果**：
- 退出码非 0
- 错误信息输出到 stderr（包含异常堆栈或友好提示）

### 场景 8：headless 环境自动回退

在无图形界面的环境（如 SSH 会话、CI 服务器）中运行：

```bash
python -m logo_converter tests/fixtures/logo-600.png
```

**预期结果**：
- 检测到无图形环境，自动回退到 CLI 模式
- 输出提示信息 "未检测到图形环境，自动切换到 CLI 模式"
- 正常完成所有平台生成

### 场景 9：WebP 输入格式（P2 — WebP Input Support）

验证 WebP 格式输入支持。

```bash
# 无损 WebP（含透明通道）
python -m logo_converter tests/fixtures/logo-600.webp --cli

# 有损 WebP（无透明通道，程序自动创建 Alpha）
python -m logo_converter tests/fixtures/logo-600-lossy.webp --cli
```

**预期结果**：
- 无损 WebP 输入处理结果与 PNG 输入一致（相同的边距检测值、相同的输出文件数量）
- 有损 WebP 输入完成全平台生成，自动添加 Alpha 通道

## 自动化测试

```bash
# 运行所有测试
pytest tests/ -v

# 带覆盖率
pytest tests/ --cov=src --cov-report=term

# 按模块运行
pytest tests/test_canvas.py -v
pytest tests/test_platform.py -v
pytest tests/test_cli.py -v
```

## 测试期望摘要

| 测试模块 | 测试内容 | 关键断言 |
|---------|---------|---------|
| `test_canvas.py` | 正方形化、边距检测、裁剪、WebP 输入 | 检测边距值正确、裁剪后尺寸正确、非正方形输入补充透明边距正确、WebP 无损保留 Alpha、有损自动添加 Alpha |
| `test_platform.py` | 平台画布创建、缩放输出、圆形蒙版、WebP 编解码 | 输出文件数量匹配规格（Android 10 文件）、尺寸正确、圆形蒙版生效、WebP 格式正确、WebP 输入端到端一致性 |
| `test_cli.py` | 参数解析、`--cli` 路由、错误处理 | 各参数组合解析正确、无效参数报错、帮助信息完整 |
| `test_ui.py` | 缩放裁剪逻辑、同步/独立切换、导出管线 | 绿色框裁剪正确、透明填充正确、模式切换状态保留/联动正确 |

## 接口契约参考

- CLI 参数定义：[contracts/cli.md](contracts/cli.md)
- 实体和数据模型：[data-model.md](data-model.md)
