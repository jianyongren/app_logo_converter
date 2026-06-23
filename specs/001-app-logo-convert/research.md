# Research: App Logo 转换程序技术调研

## 1. Pillow 版本选择

### 决策
选用 `Pillow>=10.0`

### 理由
- Pillow 8.0+ 已内置 `IcnsImagePlugin`，支持纯 Python 生成 .icns 文件，无需 macOS 专有工具 `iconutil`
- Pillow 10.0+ 统一使用 `Image.LANCZOS`（移除了已弃用的 `ANTIALIAS` 常量）
- Python 3.11 最低要求 Pillow 9.0，选用 10.0+ 提供更好的向前兼容性

### 替代方案
- `Pillow>=9.0`：兼容但需处理 `ANTIALIAS` → `LANCZOS` 的迁移
- 原生 Python 图像处理：性能不足，不支持 PNG 编码

## 2. macOS .icns 生成方案

### 决策
使用 **Pillow 内置 `IcnsImagePlugin`** 生成 .icns 文件

### 理由
- Pillow 的 `IcnsImagePlugin` 完全用 Python 实现，在所有平台上均可用
- 使用 `img.save("output.icns")` 即可，Pillow 自动处理所有标准尺寸（16→32→64→128→256→512→1024）的图标条目
- 所有代码路径使用 `io.BytesIO` 在内存中处理，无临时文件
- 本项目已依赖 Pillow 进行图像处理，无需额外依赖

### ICNS 文件格式（备查）

| 偏移量 | 大小 | 内容 |
|--------|------|------|
| 0 | 4 | 魔术字节：`0x69 0x63 0x6e 0x73`（ASCII `"icns"`） |
| 4 | 4 | 总文件大小（大端） |
| 8 | 可变 | 连续图标块（每个块：4 字节 OSType + 4 字节大小 + 可变数据） |

### 替代方案
- `icnsutil` 库：提供更显式的块级控制，但不是必需的
- 手动构造二进制 icns：可行但无必要（Pillow 已支持）

## 3. 重采样滤波器选择

### 决策
使用 `Image.LANCZOS`，配合大幅缩小时的 `reducing_gap=3.0`

### 理由
- LANCZOS 使用基于 sinc 的核（8×8 像素邻域），在 Logo 缩放中保持文本和形状的锐利度最佳
- `thumbnail()` 配合 `reducing_gap=3.0` 进行多步缩小，避免大幅缩小时的锯齿和混叠失真

### 代码模式
```python
# 大幅缩小（如 1024→48）使用多步策略
img.thumbnail((target, target), Image.LANCZOS, reducing_gap=3.0)

# 常规缩放
img.resize((size, size), Image.LANCZOS)
```

## 4. 内存使用评估

| 组件 | 预估占用 |
|------|---------|
| 原始像素数据（1024×1024×4 字节） | ~4 MB |
| Pillow 图像对象开销 | ~1 MB |
| 缩放工作缓冲区 | ~8–16 MB |
| 多平台输出缓存 | ~5–6 MB |
| **典型峰值** | **~20–30 MB** |
| **安全上限** | **128 MB** |

## 5. CLI 框架选择

### 决策
使用 `argparse`（Python 标准库）

### 理由
- 符合宪法"标准库优先"原则
- 本工具 CLI 参数简单（`--output`、`--platform`、`--format`），无需 `click` 的复杂特性
- 无额外依赖，减少安装体积

### 替代方案
- `click`：装饰器风格更简洁，但需额外依赖
- `typer`：基于类型注解但依赖 `click`

## 6. 项目依赖总结

| 依赖 | 类型 | 理由 |
|------|------|------|
| `Pillow>=10.0` | 运行时 | 图片加载、处理、缩放、PNG/WebP 编解码、icns 生成、ImageTk UI 集成 |
| `pytest>=7.0` | 开发 | 测试框架（符合宪法要求） |
| `pytest-cov` | 开发 | 覆盖率报告 |

## 7. GUI 框架选择

### 决策
使用 `tkinter`（Python 标准库）

### 理由
- 标准库自带，零新增依赖，符合宪法"标准库优先"原则
- `Pillow` 的 `ImageTk.PhotoImage` 可直接集成，复用现有图像处理管线
- 跨平台支持（macOS/Linux/Windows）
- 预览面板左右分栏（`ttk.PanedWindow`），方形/圆形对比视图
- 无图形环境时自动回退 CLI 模式

### 替代方案
- `PyQt/PySide`：功能强大但引入重型依赖，安装复杂，不符合 YAGNI
- `gradio/streamlit`：Web-based，需要额外依赖和浏览器，非本地桌面工具

## 8. WebP 编解码支持

### 决策
使用 Pillow 内置 WebP 编解码，支持输入（解码）和输出（编码）

### 理由
- Pillow 10.0+ 内置 WebP 支持：`Image.open("file.webp")` 解码、`img.save("file.webp", format="WEBP")` 编码
- WebP 无损格式原生支持 RGBA（Alpha 通道）；有损 WebP 无 Alpha 通道时自动创建 Alpha 通道（与 JPG 处理一致）
- Android 官方推荐 WebP 格式用于应用图标输出
- 与现有 PNG 编解码路径一致，无需额外依赖

### 替代方案
- 无——Pillow 是项目唯一图像处理依赖，WebP 编解码已内置

## 9. 已确认的决策（来自规格说明 Clarifications）

- **错误处理**：输出完整 Python 异常堆栈到 stderr，退出码非 0
- **icns 生成**：纯 Python 实现，不依赖 iconutil
- **Alpha 阈值**：Alpha > 10 视为有效像素
