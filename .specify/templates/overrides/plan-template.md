# Implementation Plan: [FEATURE]

**分支**：`[###-feature-name]` | **日期**：[日期] | **规格说明**：[链接]
**输入**：来自 `/specs/[###-feature-name]/spec.md` 的功能规格说明

**注意**：本模板由 `/speckit-plan` 命令填充。执行工作流详见 `.specify/templates/overrides/plan-template.md`。

## Summary（概述）

[从功能规格说明中提取：主要需求 + 研究阶段确定的技术方案]

## Technical Context（技术背景）

<!--
  需要采取的行动：将本节内容替换为项目的技术细节。
  此处结构仅作建议，用于指导迭代过程。
-->

**语言/版本**：[如 Python 3.11、Swift 5.9、Rust 1.75 或 NEEDS CLARIFICATION]
**主要依赖**：[如 FastAPI、UIKit、LLVM 或 NEEDS CLARIFICATION]
**存储**：[如适用，如 PostgreSQL、CoreData、文件 或 不适用]
**测试**：[如 pytest、XCTest、cargo test 或 NEEDS CLARIFICATION]
**目标平台**：[如 Linux 服务器、iOS 15+、WASM 或 NEEDS CLARIFICATION]
**项目类型**：[如 库/CLI/Web服务/移动应用/编译器/桌面应用 或 NEEDS CLARIFICATION]
**性能目标**：[领域相关，如 1000 请求/秒、1万行/秒、60 fps 或 NEEDS CLARIFICATION]
**约束条件**：[领域相关，如 <200ms p95、<100MB 内存、支持离线 或 NEEDS CLARIFICATION]
**规模/范围**：[领域相关，如 1万用户、100万行代码、50个页面 或 NEEDS CLARIFICATION]

## Constitution Check

*门禁：必须在第 0 阶段研究前通过。第 1 阶段设计后须重新检查。*

[门禁基于 Constitution 文件确定]

## Project Structure（项目结构）

### 文档（本功能）

```text
specs/[###-feature]/
├── plan.md              # 本文件（/speckit-plan 命令输出）
├── research.md          # 第 0 阶段输出（/speckit-plan 命令）
├── data-model.md        # 第 1 阶段输出（/speckit-plan 命令）
├── quickstart.md        # 第 1 阶段输出（/speckit-plan 命令）
├── contracts/           # 第 1 阶段输出（/speckit-plan 命令）
└── tasks.md             # 第 2 阶段输出（/speckit-tasks 命令 — 非本命令创建）
```

### 源代码（仓库根目录）
<!--
  需要采取的行动：将下方占位树替换为本功能的具体布局。
  删除未使用的选项，用真实路径展开所选结构（如 apps/admin、packages/something）。
  交付的计划中不得包含"选项"标签。
-->

```text
# [如未使用则删除] 选项 1：单项目（默认）
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [如未使用则删除] 选项 2：Web 应用（检测到"前端"+"后端"时）
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [如未使用则删除] 选项 3：移动端 + API（检测到"iOS/Android"时）
api/
└── [同上方后端结构]

ios/ 或 android/
└── [平台特定结构：功能模块、UI 流程、平台测试]
```

**结构决策**：[记录所选结构并引用上方捕获的真实目录]

## Complexity Tracking（复杂度追踪）

> **仅在 Constitution 检查存在必须论证的违规时填写**

| 违规项 | 需要原因 | 被拒绝的更简方案及理由 |
|--------|---------|---------------------|
| [如 第4个项目] | [当前需求] | [为何3个项目不足] |
| [如 Repository 模式] | [具体问题] | [为何直接数据库访问不足] |
