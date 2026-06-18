# 功能规格说明：[功能名称]

**功能分支**：`[###-feature-name]`
**创建日期**：[日期]
**状态**：草稿
**输入**：用户描述："$ARGUMENTS"

## 用户场景与测试 *(必填)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.
  
  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - [简短标题] (优先级：P1)

[用通俗语言描述此用户旅程]

**优先级理由**：[解释此价值及为何具有该优先级]

**独立测试**：[描述如何独立测试——例如"可通过[具体操作]完全测试，并交付[具体价值]"]

**Acceptance Scenarios（验收场景）**：

1. **Given** [初始状态]，**When** [操作]，**Then** [预期结果]
2. **Given** [初始状态]，**When** [操作]，**Then** [预期结果]

---

### User Story 2 - [简短标题] (优先级：P2)

[用通俗语言描述此用户旅程]

**优先级理由**：[解释此价值及为何具有该优先级]

**独立测试**：[描述如何独立测试]

**Acceptance Scenarios（验收场景）**：

1. **Given** [初始状态]，**When** [操作]，**Then** [预期结果]

---

### User Story 3 - [简短标题] (优先级：P3)

[用通俗语言描述此用户旅程]

**优先级理由**：[解释此价值及为何具有该优先级]

**独立测试**：[描述如何独立测试]

**Acceptance Scenarios（验收场景）**：

1. **Given** [初始状态]，**When** [操作]，**Then** [预期结果]

---

[根据需要添加更多User Story，每个都分配优先级]

### Edge Cases（边界情况）

<!--
  需要执行：本节内容为占位符，请填入正确的Edge Cases。
-->

- 当 [边界条件] 时会发生什么？
- 系统如何处理 [错误场景]？

## 需求 *(必填)*

<!--
  需要执行：本节内容为占位符，请填入正确的Functional Requirements。
-->

### Functional Requirements（功能需求）

- **FR-001**：系统必须 [具体能力，如"允许用户创建账户"]
- **FR-002**：系统必须 [具体能力，如"验证邮箱地址"]
- **FR-003**：用户必须能够 [关键交互，如"重置密码"]
- **FR-004**：系统必须 [数据要求，如"持久化用户偏好设置"]
- **FR-005**：系统必须 [行为要求，如"记录所有安全事件"]

*不明确需求的标记示例：*

- **FR-006**：系统必须通过 [NEEDS CLARIFICATION：未指定认证方式——邮箱/密码、SSO、OAuth？] 认证用户
- **FR-007**：系统必须保留用户数据 [NEEDS CLARIFICATION：未指定保留期限]

### 关键实体 *(如功能涉及数据则包含)*

- **[实体 1]**：[其代表什么，关键属性，不含实现细节]
- **[实体 2]**：[其代表什么，与其他实体的关系]

## Success Criteria（成功标准） *(必填)*

<!--
  需要执行：定义可衡量的Success Criteria。
  这些必须与技术无关且可衡量。
-->

### Measurable Outcomes（可衡量结果）

- **SC-001**：[可衡量指标，如"用户可在 2 分钟内完成账户创建"]
- **SC-002**：[可衡量指标，如"系统可处理 1000 个并发用户而不降级"]
- **SC-003**：[用户满意度指标，如"90% 的用户首次尝试即可成功完成主要任务"]
- **SC-004**：[业务指标，如"将与 [X] 相关的支持工单减少 50%"]

## 假设

<!--
  需要执行：本节内容为占位符，请基于功能描述未明确的细节
  填入合理的默认假设。
-->

- [关于目标用户的假设，如"用户具有稳定的网络连接"]
- [关于范围边界的假设，如"移动端支持不在 v1 范围内"]
- [关于数据/环境的假设，如"将复用现有认证系统"]
- [对现有系统/服务的依赖，如"需要访问现有用户画像 API"]
