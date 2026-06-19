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

### 场景 1：完整转换流程（P1 — User Story 1 + 2）

验证三个公共步骤（正方形化 → 边距检测 → 裁剪）和全平台输出。

```bash
# 使用测试用 600×600 px 图片（居中 500×500 内容，四周 50px 透明）
python -m logo_converter tests/fixtures/logo-600.png
```

**预期结果**：
- 终端输出结果摘要，包含输出目录路径和检测到的边距值
- 输出目录结构如下：
  ```
  output-YYYYMMDD-HHMM/
  ├── original/logo.png
  ├── android/（5 个 mipmap 子目录）
  ├── ios/（10 个子目录）
  └── macos/（7 个子目录 + icon.icns）
  ```
- 检测到的边距应为 50 px
- 总耗时 < 10 秒

### 场景 2：非正方形输入（P1 — User Story 1）

验证 500×400 px 输入的正方形化处理。

```bash
python -m logo_converter tests/fixtures/logo-500x400.png --format json
```

**预期结果**：
- 先正方形化为 500×500 px
- 裁剪后的纯净内容尺寸 = (500 - 2 × safe_margin) × (500 - 2 × safe_margin)
- JSON 输出包含 `detected_margin` 字段

### 场景 3：无透明边距输入（P1 — User Story 1）

验证 512×512 px 不透明图片的处理。

```bash
python -m logo_converter tests/fixtures/logo-512-opaque.png
```

**预期结果**：
- 正方形化步骤跳过（已是正方形）
- 检测到边距为 0
- 裁剪后的纯净内容尺寸仍为 512×512 px

### 场景 4：指定输出目录（P3 — User Story 4）

```bash
python -m logo_converter logo.png --output /tmp/test-output
```

**预期结果**：
- 输出目录位于 `/tmp/test-output/output-YYYYMMDD-HHMM/`
- 目录结构和内容与全平台输出一致

### 场景 5：指定平台（P3 — User Story 4）

```bash
# 仅 Android
python -m logo_converter logo.png --platform android

# 多平台
python -m logo_converter logo.png --platform ios,macos
```

**预期结果**：
- `--platform android`：输出目录仅含 `original/` 和 `android/`
- `--platform ios,macos`：输出目录含 `original/`、`ios/`、`macos/`

### 场景 6：JSON 格式输出（P2 — User Story 3）

```bash
python -m logo_converter logo.png --format json
```

**预期结果**：
- 终端输出合法的 JSON 对象
- JSON 包含 `output_dir`、`detected_margin`、`platforms` 字段
- `platforms` 中每个平台有完整的文件列表

### 场景 7：错误处理

```bash
# 文件不存在
python -m logo_converter nonexistent.png

# 不支持的格式
python -m logo_converter logo.gif

# 无效平台参数
python -m logo_converter logo.png --platform windows
```

**预期结果**：
- 退出码非 0
- 错误信息输出到 stderr（包含异常堆栈或友好提示）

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
| `test_canvas.py` | 正方形化、边距检测、裁剪 | 检测边距值正确、裁剪后尺寸正确、非正方形输入补充透明边距正确 |
| `test_platform.py` | 平台画布创建、缩放输出 | 输出文件数量匹配规格、尺寸正确、安全边距符合比例 |
| `test_cli.py` | 参数解析、错误处理 | 各参数组合解析正确、无效参数报错、帮助信息完整 |

## 接口契约参考

- CLI 参数定义：[contracts/cli.md](contracts/cli.md)
- 实体和数据模型：[data-model.md](data-model.md)
