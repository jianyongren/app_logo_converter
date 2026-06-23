# Data Model: App Logo 转换程序

## 1. 核心实体

### SourceImage（原始图片）

用户提供的输入图片文件。

| 字段 | 类型 | 说明 |
|------|------|------|
| `path` | `Path` | 输入文件路径 |
| `width` | `int` | 原始宽度（px） |
| `height` | `int` | 原始高度（px） |
| `format` | `ImageFormat` | 图片格式（PNG / JPEG / WebP） |
| `has_alpha` | `bool` | 是否包含 Alpha 通道 |

**验证规则**：
- 文件必须存在且可读
- 支持的格式：PNG（RGBA）、JPG/JPEG（自动添加 Alpha 通道）、WebP（无损含 RGBA，有损自动添加 Alpha 通道）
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

### PureContent（方形纯净内容图像）

正方形画布经边距检测和裁剪后得到的最小正方形图像。

| 字段 | 类型 | 说明 |
|------|------|------|
| `image` | `PIL.Image` | 裁剪后的 RGBA 图像 |
| `size` | `int` | 边长（px），等于 `正方形边长 - 2 × safe_margin` |
| `safe_margin` | `int` | 检测到的统一安全边距 |

**处理规则**：
- 裁剪区域：从 `(safe_margin, safe_margin)` 到 `(size - safe_margin, size - safe_margin)`
- 若 `safe_margin == 0`：直接返回正方形画布（不裁剪）
- UI 模式下作为预览初始状态的基准（100% 缩放 = 此图像刚好填满绿色框）

**状态转换**：
```
SquareCanvas → MarginDetection → PureContent（边距检测 + 裁剪）
                                     │
                     ┌───────────────┴───────────────┐
                     │                               │
               UI 模式                          CLI 模式
           (缩放 + 位置调整)              (直接使用或施加圆形蒙版)
                     │                               │
               导出时以绿色框                          └→ 方形/圆形有效内容
               为基准裁剪
```

### CirclePureContent（圆形纯净内容图像）

CLI 模式下基于方形纯净内容施加圆形蒙版得到（圆外 Alpha = 0）。UI 模式下由用户调整后导出时以绿色圆形框裁剪生成。

**处理规则**：
- CLI：`apply_circle_mask(square_pure_content)` — 内切圆蒙版
- UI：导出时以绿色圆形框为基准裁剪，超出裁掉、不足补透明

### Scale（缩放比例）

UI 模式下用户调整的核心参数。

| 字段 | 类型 | 说明 |
|------|------|------|
| `value` | `float` | 缩放百分比（范围 50%–150%） |
| `offset_x` | `int` | 图像水平位置偏移（px） |
| `offset_y` | `int` | 图像垂直位置偏移（px） |
| `sync_mode` | `bool` | 是否同步模式（True = 方形和圆形联动） |

**处理规则**：
- 100% = US1 得到的有效图像区域刚好填满绿色框
- >100% 放大（超出绿色框部分被裁剪，预览时以半透明蒙层显示）
- <100% 缩小（绿色框内不足部分导出时补透明色）
- 重置恢复为 100% + 居中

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

| 平台 | 形状 | max_size | safe_margin_ratio | safe_margin | content_area |
|------|------|----------|-------------------|-------------|-------------|
| Android | 方形 | 192 | ~10%（20px） | 20 | 152 |
| Android | 圆形 | 192 | ~5%（10px） | 10 | 172 |
| iOS | 方形 | 1024 | ~5%（51px） | 51 | 922 |
| macOS | 方形 | 1024 | ~5%（51px） | 51 | 922 |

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
    │    PureContent（方形纯净内容）
    │       │
    │       ├──► UI 模式：缩放 + 位置调整 → 导出裁剪 → 方形/圆形有效内容
    │       │       │
    │       │       ├──► Android 方形 PlatformSpec → [mipmap-*] ic_launcher.webp
    │       │       ├──► Android 圆形 PlatformSpec → [mipmap-*] ic_launcher_round.webp
    │       │       ├──► iOS PlatformSpec              → [iphone-*, ipad-*, app-store]
    │       │       └──► macOS PlatformSpec            → [icon_*x* + icon.icns]
    │       │
    │       └──► CLI 模式：
    │               ├──► 方形 → Android/iOS/macOS 方形输出
    │               └──► apply_circle_mask() → Android 圆形输出
    │
    └──► OutputManifest（汇总结果）
```

## 3. 错误类型

| 错误 | 继承自 | 触发条件 |
|------|--------|---------|
| `UnsupportedFormatError` | `ValueError` | 输入图片格式非 PNG/JPG/WebP |
| `ImageLoadError` | `IOError` | 文件无法读取或损坏 |
| `ImageProcessError` | `RuntimeError` | 处理过程中发生意外错误 |
