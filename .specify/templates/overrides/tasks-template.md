---

description: "功能实施的任务清单模板"
---

# Tasks: [FEATURE NAME]

**输入**：来自 `/specs/[###-feature-name]/` 的设计文档
**前置条件**：plan.md（必需），spec.md（User Story必需），research.md，data-model.md，contracts/

**测试**：下方示例包含测试任务。测试为可选项——仅在功能规格说明中明确要求时才包含。

**组织方式**：任务按User Story分组，以支持每个故事的独立实现和测试。

## Format: `[ID] [P?] [Story] Description`

- **[P]**：可并行执行（不同文件，无依赖）
- **[Story]**：该任务所属的User Story（如 US1、US2、US3）
- 描述中须包含确切文件路径

## Path Conventions（路径约定）

- **单项目**：仓库根目录的 `src/`、`tests/`
- **Web 应用**：`backend/src/`、`frontend/src/`
- **移动端**：`api/src/`、`ios/src/` 或 `android/src/`
- 下方路径假设为单项目——根据 plan.md 结构调整

<!--
  ============================================================================
  重要：下方任务为示例任务，仅供演示之用。

  /speckit-tasks 命令必须根据以下内容替换为实际任务：
  - spec.md 中的User Story（含优先级 P1、P2、P3...）
  - plan.md 中的功能需求
  - data-model.md 中的实体
  - contracts/ 中的接口

  任务必须按User Story组织，以便每个故事可以：
  - 独立实现
  - 独立测试
  - 作为 MVP 增量交付

  请勿在生成的 tasks.md 中保留这些示例任务。
  ============================================================================
-->

## 阶段 1：设置（共享基础设施）

**目的**：项目初始化和基本结构

- [ ] T001 按实施计划创建项目结构
- [ ] T002 初始化 [语言] 项目及 [框架] 依赖
- [ ] T003 [P] 配置代码检查和格式化工具

---

## 阶段 2：基础设施（阻塞性前置条件）

**目的**：任何User Story实现前必须完成的核心基础设施

**⚠️ 关键**：本阶段完成前，不可开始任何User Story的工作

基础设施任务示例（根据项目调整）：

- [ ] T004 设置数据库架构和迁移框架
- [ ] T005 [P] 实现认证/授权框架
- [ ] T006 [P] 设置 API 路由和中间件结构
- [ ] T007 创建所有故事依赖的基础模型/实体
- [ ] T008 配置错误处理和日志基础设施
- [ ] T009 设置环境配置管理

**检查点**：基础设施就绪——User Story实现现在可以并行开始

---

## 阶段 3：User Story 1 - [标题] (优先级：P1) 🎯 MVP

**目标**：[简述此故事交付的内容]

**独立测试**：[如何验证此故事可独立运行]

### User Story 1 的测试（可选——仅在要求测试时） ⚠️

> **注意：先编写这些测试，确保在实现前测试失败**

- [ ] T010 [P] [US1] contracts/ 中 [接口] 的契约测试，文件 tests/contract/test_[name].py
- [ ] T011 [P] [US1] tests/integration/test_[name].py 中 [用户旅程] 的集成测试

### User Story 1 的实现

- [ ] T012 [P] [US1] 在 src/models/[entity1].py 创建 [实体1] 模型
- [ ] T013 [P] [US1] 在 src/models/[entity2].py 创建 [实体2] 模型
- [ ] T014 [US1] 在 src/services/[service].py 实现 [服务]（依赖 T012、T013）
- [ ] T015 [US1] 在 src/[location]/[file].py 实现 [接口/功能]
- [ ] T016 [US1] 添加验证和错误处理
- [ ] T017 [US1] 添加User Story 1 操作的日志记录

**检查点**：此时User Story 1 应完全可用且可独立测试

---

## 阶段 4：User Story 2 - [标题] (优先级：P2)

**目标**：[简述此故事交付的内容]

**独立测试**：[如何验证此故事可独立运行]

### User Story 2 的测试（可选——仅在要求测试时） ⚠️

- [ ] T018 [P] [US2] contracts/ 中 [接口] 的契约测试，文件 tests/contract/test_[name].py
- [ ] T019 [P] [US2] tests/integration/test_[name].py 中 [用户旅程] 的集成测试

### User Story 2 的实现

- [ ] T020 [P] [US2] 在 src/models/[entity].py 创建 [实体] 模型
- [ ] T021 [US2] 在 src/services/[service].py 实现 [服务]
- [ ] T022 [US2] 在 src/[location]/[file].py 实现 [接口/功能]
- [ ] T023 [US2] 与User Story 1 组件集成（如需要）

**检查点**：此时User Story 1 和 2 应均可独立运行

---

## 阶段 5：User Story 3 - [标题] (优先级：P3)

**目标**：[简述此故事交付的内容]

**独立测试**：[如何验证此故事可独立运行]

### User Story 3 的测试（可选——仅在要求测试时） ⚠️

- [ ] T024 [P] [US3] contracts/ 中 [接口] 的契约测试，文件 tests/contract/test_[name].py
- [ ] T025 [P] [US3] tests/integration/test_[name].py 中 [用户旅程] 的集成测试

### User Story 3 的实现

- [ ] T026 [P] [US3] 在 src/models/[entity].py 创建 [实体] 模型
- [ ] T027 [US3] 在 src/services/[service].py 实现 [服务]
- [ ] T028 [US3] 在 src/[location]/[file].py 实现 [接口/功能]

**检查点**：所有User Story此时应均可独立运行

---

[根据需要添加更多User Story阶段，遵循相同模式]

---

## 阶段 N：优化与横切关注点

**目的**：影响多个User Story的改进

- [ ] TXXX [P] 更新 docs/ 中的文档
- [ ] TXXX 代码清理和重构
- [ ] TXXX 跨所有故事的性能优化
- [ ] TXXX [P] 附加单元测试（如要求）在 tests/unit/
- [ ] TXXX 安全加固
- [ ] TXXX 运行 quickstart.md 验证

---

## Dependencies & Execution Order（依赖与执行顺序）

### 阶段依赖

- **设置（阶段 1）**：无依赖——可立即开始
- **基础设施（阶段 2）**：依赖设置完成——阻塞所有User Story
- **User Story（阶段 3+）**：均依赖基础设施阶段完成
  - User Story此后可并行推进（如有人力）
  - 或按优先级顺序依次推进（P1 → P2 → P3）
- **优化（最终阶段）**：依赖所有期望的User Story完成

### User Story依赖

- **User Story 1（P1）**：基础设施完成后可开始——不依赖其他故事
- **User Story 2（P2）**：基础设施完成后可开始——可能与 US1 集成但应可独立测试
- **User Story 3（P3）**：基础设施完成后可开始——可能与 US1/US2 集成但应可独立测试

### 每个User Story内部

- 测试（如包含）必须在实现前编写且失败
- 模型先于服务
- 服务先于接口
- 核心实现先于集成
- 当前故事完成后再进入下一优先级

### 并行机会

- 设置阶段所有标记 [P] 的任务可并行执行
- 基础设施阶段所有标记 [P] 的任务可并行执行（阶段 2 内部）
- 基础设施阶段完成后，所有User Story可并行开始（如团队人力允许）
- 每个User Story中标记 [P] 的测试可并行执行
- 每个故事中标记 [P] 的模型可并行执行
- 不同团队成员可并行处理不同User Story

---

## 并行示例：User Story 1

```bash
# 同时启动User Story 1 的所有测试（如要求测试）：
任务："contracts/ 中 [接口] 的契约测试，文件 tests/contract/test_[name].py"
任务："tests/integration/test_[name].py 中 [用户旅程] 的集成测试"

# 同时启动User Story 1 的所有模型：
任务："在 src/models/[entity1].py 创建 [实体1] 模型"
任务："在 src/models/[entity2].py 创建 [实体2] 模型"
```

---

## Implementation Strategy（实施策略）

### MVP 优先（仅User Story 1）

1. 完成阶段 1：设置
2. 完成阶段 2：基础设施（关键——阻塞所有故事）
3. 完成阶段 3：User Story 1
4. **停止并验证**：独立测试User Story 1
5. 如就绪则部署/演示

### 增量交付

1. 完成 设置 + 基础设施 → 基础就绪
2. 添加User Story 1 → 独立测试 → 部署/演示（MVP！）
3. 添加User Story 2 → 独立测试 → 部署/演示
4. 添加User Story 3 → 独立测试 → 部署/演示
5. 每个故事在不破坏之前故事的前提下增加价值

### 并行团队策略

多人协作时：

1. 团队共同完成 设置 + 基础设施
2. 基础设施完成后：
   - 开发者 A：User Story 1
   - 开发者 B：User Story 2
   - 开发者 C：User Story 3
3. 各故事独立完成并集成

---

## 备注

- [P] 任务 = 不同文件，无依赖
- [Story] 标签将任务映射到特定User Story以确保可追溯性
- 每个User Story应可独立完成和测试
- 实现前须确认测试失败
- 每个任务或逻辑组完成后提交
- 在任何检查点停止以独立验证故事
- 避免：模糊任务、同文件冲突、破坏独立性的跨故事依赖
