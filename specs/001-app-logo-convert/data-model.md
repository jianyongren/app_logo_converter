# Data Model: App Logo 转换程序

## 1. 核心实体

### SourceImage（原始图片）

用户提供的输入图片文件。

| 字段 | 类型 | 说明 |
|------|------|------|
| `path` | `Path` | 输入文件路径 |
| `width` | `int` | 原始宽度（px） |
| `height` | `int` | 原始高度（px） |
| `format` | `ImageFormat` | 图片格式（PNG / JPEG） |
| `has_alpha` | `bool` | 是否包含 Alpha 通道 |

**验证规则**：
- 文件必须存在且可读
- 支持的格式：PNG（RGBA）、JPG/JPEG（自动添加 Alpha 通道）
- 不支持的格式 → 抛出 `UnsupportedFormatError`
- 损坏的图片文件 → 抛出 `ImageLoadError`

**状态**：加载后为只读，可通过 `PIL.Image.open()` 获取。

---

### SquareCanvas（正方形画布）

原始图片经正方形化处理后的结果——短边两侧补充透明像素。

| 字段 | 类型 | 说明 |
|------|------|------|
| `image` | `PIL.Image` | 正方形化后的 RGBA 图像 |
| `size` | `int` | 边长（px），等于原始较长边 |
| `original_width` | `int` | 原始宽度 |
| `original_height` | `int` | 原始高度 |
| `offset_x` | `int` | 原始内容在正方形画布中的水平偏移 |
| `offset_y` | `int` | 原始内容在正方形画布中的垂直偏移 |

**处理规则**：
- 若 `width > height`：上下两侧各补 `(width - height) / 2` 行透明像素
- 若 `height > width`：左右两侧各补 `(height - width) / 2` 列透明像素
- 若 `width == height`：直接返回原始图片（跳过）
- 补充像素的 Alpha = 0

**状态转换**：
```
SourceImage → SquareCanvas（正方形化）
```

---

### MarginDetectionResult（边距检测结果）

在正方形画布上执行四边扫描后的检测结果。

| 字段 | 类型 | 说明 |
|------|------|------|
| `top` | `int` | 从上往下扫描，检测到有效像素的行距 |
| `bottom` | `int` | 从下往上扫描，检测到有效像素的行距 |
| `left` | `int` | 从左往右扫描，检测到有效像素的列距 |
| `right` | `int` | 从右往左扫描，检测到有效像素的列距 |
| `safe_margin` | `int` | min(top, bottom, left, right)，统一安全边距 |

**检测规则**：
- 逐行/逐列扫描
- 有效像素定义：Alpha 通道值 > 10（屏蔽锯齿透明伪影）
- 一行/列中至少有一个有效像素即视为该行/列非空

---

### PureContent（纯净内容图像）

正方形画布经边距检测和裁剪后得到的最小正方形图像。

| 字段 | 类型 | 说明 |
|------|------|------|
| `image` | `PIL.Image` | 裁剪后的 RGBA 图像 |
| `size` | `int` | 边长（px），等于 `正方形边长 - 2 × safe_margin` |
| `safe_margin` | `int` | 检测到的统一安全边距 |

**处理规则**：
- 裁剪区域：从 `(safe_margin, safe_margin)` 到 `(size - safe_margin, size - safe_margin)`
- 若 `safe_margin == 0`：直接返回正方形画布（不裁剪）

**状态转换**：
```
SquareCanvas → MarginDetection → PureContent（边距检测 + 裁剪）
```

---

### Platform（目标平台枚举）

| 值 | 说明 |
|----|------|
| `ANDROID` | Android 平台 |
| `IOS` | iOS 平台 |
| `MACOS` | macOS 平台 |

---

### PlatformSpec（平台规格）

描述某个平台的画布和安全边距规格。

| 字段 | 类型 | 说明 |
|------|------|------|
| `platform` | `Platform` | 目标平台 |
| `max_size` | `int` | 最大分辨率画布边长（px） |
| `safe_margin_ratio` | `float` | 安全边距比例 |
| `safe_margin` | `int` | 计算后的安全边距（px） |
| `content_area` | `int` | 内容区域边长（px）= `max_size - 2 × safe_margin` |
| `output_sizes` | `list[OutputSize]` | 该平台所有输出分辨率规格 |

**平台规格常量**：

| 平台 | max_size | safe_margin_ratio | safe_margin | content_area |
|------|----------|-------------------|-------------|-------------|
| Android | 192 | ~10%（20px） | 20 | 152 |
| iOS | 1024 | ~5%（51px） | 51 | 922 |
| macOS | 1024 | ~5%（51px） | 51 | 922 |

---

### OutputSize（输出分辨率规格）

| 字段 | 类型 | 说明 |
|------|------|------|
| `size` | `int` | 边长（px） |
| `directory` | `str` | 输出子目录名称 |
| `filename` | `str` | 输出文件名 |
| `safe_margin` | `int` | 该分辨率下的安全边距 |

---

### OutputManifest（输出清单）

描述一次转换操作的完整结果。

| 字段 | 类型 | 说明 |
|------|------|------|
| `output_dir` | `Path` | 输出根目录路径 |
| `original_copy` | `Path` | 原始图片副本路径 |
| `detected_margin` | `int` | 检测到的统一安全边距 |
| `platforms` | `dict[Platform, list[OutputFile]]` | 各平台生成的文件列表 |

**序列化**：
- 人类可读格式（默认）：结构化文本输出
- JSON 格式：通过 `to_dict()` 方法序列化

---

### OutputFile（输出文件记录）

| 字段 | 类型 | 说明 |
|------|------|------|
| `platform` | `Platform` | 所属平台 |
| `directory` | `str` | 子目录名 |
| `filename` | `str` | 文件名 |
| `size` | `int` | 分辨率（px） |

## 2. 实体关系图

```
SourceImage
    │
    ▼ 正方形化
SquareCanvas
    │
    ├──► MarginDetectionResult
    │       │
    │       ▼ 裁剪
    │    PureContent
    │       │
    │       ├──► Android PlatformSpec → [mipmap-mdpi, ..., mipmap-xxxhdpi]
    │       ├──► iOS PlatformSpec     → [iphone-notification, ..., app-store]
    │       └──► macOS PlatformSpec   → [icon_16x16, ..., icon_1024x1024 + icon.icns]
    │
    └──► OutputManifest（汇总结果）
```

## 3. 错误类型

| 错误 | 继承自 | 触发条件 |
|------|--------|---------|
| `UnsupportedFormatError` | `ValueError` | 输入图片格式非 PNG/JPG |
| `ImageLoadError` | `IOError` | 文件无法读取或损坏 |
| `ImageProcessError` | `RuntimeError` | 处理过程中发生意外错误 |
