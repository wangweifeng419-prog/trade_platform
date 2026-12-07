# D 状态图 / 活动图交叉检查清单与当前结论

> 主责：C（32406300079 王伟锋，软件243）  
> 检查对象：D 负责的状态图、活动图及相关规则  
> 当前状态：D 已于 `8f34bf2` 提交 2 张状态图、5 张活动图；本文件已按实际图完成核验（2026-12-07）。
> 结论：状态集合、守卫、取消时间、终态和异常出口基本一致；发现 2 项建议修订——取消活动图补显式 rollback 出口、统一 `CancelService` / `CancellationService` 类名。以下结论为设计推演，不代表已经运行程序或执行数据库事务。

---

## 1. 检查依据

1. `design/README.md` 第 2.3 节的统一业务规则；
2. `design/sequence/01`～`05` 的调用顺序、守卫和异常分支；
3. `design/collaboration/01`～`05` 的消息序号与 `alt` 面板；
4. `database/README.md`、`database/design.md`、`database/data-dictionary.md`；
5. `sql/01_user_account.sql`、`sql/02_book_listing.sql`、`sql/03_reservation_order.sql`；
6. 实验一需求基线：发布、检索、下单预留、取消订单；不包含支付、退款、物流、交易完成。

---

## 2. 期望状态模型（用于比对 D 的图）

### 2.1 `BookListing`（书籍发布记录）

| 项目 | 期望内容 | 依据 |
|---|---|---|
| 初始状态 | `AVAILABLE` | `sequence/04` 发布成功；`book_listing.status` 默认值 |
| 合法状态 | `AVAILABLE`、`RESERVED` | `sql/02` 的 `chk_book_listing_status` |
| 终态 | 无（交易完成不在范围；记录不因取消删除） | 实验一范围；`design/README.md` |
| 非法状态 | `SOLD`、`CANCELLED`、`DELETED` 等 | 当前范围不包含交易完成/删除 |
| 迁移 1 | 创建 → `AVAILABLE` [卖家存在、必填齐全、价格 ≥ 0] / 创建记录 | `sequence/04`；`BookService.createListing` |
| 迁移 2 | `AVAILABLE → RESERVED` [买家 ≠ 卖家；无 `ACTIVE` 订单；下单事务成功] / 更新状态 | `sequence/01`；`BookListing.markReserved` |
| 迁移 3 | `RESERVED → AVAILABLE` [取消订单成功；无其他 `ACTIVE` 订单] / 更新状态 | `sequence/02`；`BookListing.markAvailable` |
| 禁止迁移 | `RESERVED → RESERVED`（重复下单不改变状态）、`AVAILABLE → AVAILABLE`（取消已取消订单不重复恢复） | `sequence/01`、`sequence/02` 异常分支 |
| 持久化约束 | `status IN ('AVAILABLE','RESERVED')`；`price >= 0`；书名/作者非空 | `sql/02` |

### 2.2 `ReservationOrder`（预留订单）

| 项目 | 期望内容 | 依据 |
|---|---|---|
| 初始状态 | `ACTIVE` | `sequence/01` 创建订单；`reservation_order.status` 默认值 |
| 合法状态 | `ACTIVE`、`CANCELLED` | `sql/03` 的 `chk_reservation_status_values` |
| 终态 | `CANCELLED`（不可重新激活；历史保留） | 实验一取消约定；状态不可逆设计 |
| 非法状态 | `PAID`、`COMPLETED`、`EXPIRED`、`DELETED` 等 | 支付/交易完成不在范围 |
| 迁移 1 | 创建 → `ACTIVE` [书籍 `AVAILABLE`；买家 ≠ 卖家；唯一有效订单约束满足] / 插入订单 | `sequence/01`；`ReservationOrder.createActive` |
| 迁移 2 | `ACTIVE → CANCELLED` [请求者 = 买家；订单仍 `ACTIVE`] / 更新状态并写 `cancelled_at` | `sequence/02`；`ReservationOrder.markCancelled` |
| 禁止迁移 | `CANCELLED → ACTIVE`（重新激活旧订单）、`CANCELLED → CANCELLED`（重复取消） | `sequence/02`、`sequence/03` 异常分支 |
| 持久化约束 | `status IN ('ACTIVE','CANCELLED')`；`ACTIVE` 时 `cancelled_at IS NULL`，`CANCELLED` 时非空；`active_book_key` 唯一 | `sql/03` |

### 2.3 状态与消息的对应

| 状态迁移/动作 | 对应协作图消息 | 对应顺序图 | 检查点 |
|---|---|---|---|
| 创建书籍为 `AVAILABLE` | C-04 `1.1.4` / `1.1.4.1` | `sequence/04` `insert listing(status=AVAILABLE)` | 状态图是否有“创建→AVAILABLE”的初始迁移 |
| 订单创建为 `ACTIVE` | C-01 `1.1.4` / `1.1.4.1` | `sequence/01` `create ACTIVE order` | 状态图是否把 `ACTIVE` 标为初始状态 |
| 书籍 `AVAILABLE → RESERVED` | C-01 `1.1.5` / `1.1.5.1` | `sequence/01` `mark status = RESERVED` | 迁移守卫是否包含“买家 ≠ 卖家、无有效订单” |
| 订单 `ACTIVE → CANCELLED` | C-02 `1.1.3` / `1.1.4` | `sequence/02` `UPDATE status = CANCELLED`、`set cancelled_at` | 迁移动作是否同时写 `cancelled_at` |
| 书籍 `RESERVED → AVAILABLE` | C-02 `1.1.5` / `1.1.5.1` / `1.1.6` | `sequence/02` `findCurrentActiveOrder`、`UPDATE status = AVAILABLE` | 迁移守卫是否包含“无其他 `ACTIVE` 订单” |
| 旧请求晚到拒绝 | C-02 `E3`；C-03 `3.x` | `sequence/02` `alt`；`sequence/03` `alt` | 状态图是否允许 `CANCELLED` 再次迁移；活动图是否有拒绝出口 |
| 重复/并发下单拒绝 | C-01 `E2` / `E3` | `sequence/01` `alt` | 状态图是否有失败停留；活动图是否有回滚出口 |

---

## 3. 期望活动流程（用于比对 D 的图）

### 3.1 发布书籍

```text
开始
→ 接收发布表单
→ 校验卖家存在？ ──否──→ 提示 SELLER_NOT_FOUND → 结束（不创建记录）
→ 校验必填字段和价格？ ──否──→ 提示缺失字段/INVALID_PRICE → 结束（不创建记录）
→ 开启事务
→ 插入 book_listing(status=AVAILABLE)
→ 提交事务
→ 返回 PublishResult
→ 结束
```

活动图检查点：开始/结束、两个判定、异常出口、事务活动、插入活动是否齐全。

### 3.2 下单预留

```text
开始
→ 接收 buyerId、bookId
→ 查询书籍
→ 买家 == 卖家？ ──是──→ 拒绝 SELF_RESERVATION → 结束（不建单）
→ 书籍 AVAILABLE 且无 ACTIVE 订单？ ──否──→ 拒绝 BOOK_RESERVED → 结束（不建单）
→ 开启事务
→ 创建 reservation_order(ACTIVE)
→ 更新 book_listing.status = RESERVED
→ 提交事务
→ 返回 ReservationResult
→ 结束

并发冲突：唯一约束/条件更新失败 → 回滚 → 返回 BOOK_RESERVED → 结束
```

活动图检查点：两个判定、事务、创建/更新两个活动、并发回滚出口。

### 3.3 取消订单

```text
开始
→ 接收 orderId、requesterId
→ 查询订单
→ requesterId == buyerId？ ──否──→ 拒绝 FORBIDDEN → 结束（不改状态）
→ 订单 ACTIVE？ ──否──→ 拒绝 ALREADY_CANCELLED/OLD_REQUEST → 结束（不改状态）
→ 开启事务
→ 订单 status = CANCELLED，写 cancelled_at
→ 查询该书籍其他 ACTIVE 订单（排除本订单）
→ 存在其他 ACTIVE 订单？ ──是──→ 保持书籍 RESERVED
                              └─否──→ 书籍 status = AVAILABLE
→ 提交事务
→ 返回 CancelResult
→ 结束
```

活动图检查点：顺序必须是“先改订单、再查其他订单、最后按条件恢复书籍”；不能先恢复书籍再查询；必须有越权、重复取消、旧请求晚到三个拒绝出口。

### 3.4 取消后重订

```text
开始
→ 订单 A 取消（按 3.3）
→ 书籍恢复 AVAILABLE
→ 买家 B 预留（按 3.2）
→ 订单 B ACTIVE，书籍 RESERVED
→ 订单 A 的旧取消请求晚到
→ 订单 A 已 CANCELLED？ ──是──→ 拒绝 OLD_REQUEST → 结束
→ 不修改订单 B，不修改书籍状态
```

活动图检查点：是否表达“旧请求晚到”是独立的异常出口；是否明确不影响新订单。

### 3.5 检索与查看

```text
开始
→ 接收关键词/分类
→ 查询匹配书籍
→ 有匹配？ ──否──→ 提示无结果 → 结束
→ 展示列表（带 AVAILABLE/RESERVED 状态）
→ 选择书籍查看详情
→ 记录存在？ ──否──→ 提示详情不可用 → 结束
→ 展示详情和当前状态
→ 结束
```

活动图检查点：只读；没有更新状态的 activity；`RESERVED` 必须原样展示。

---

## 4. 核验结论

| 编号 | 检查项 | D 图位置 | 发现/依据 | 结论 |
|---|---|---|---|---|
| SA-01 | `BookListing` 初始状态与合法状态 | `UML/Statechart Diagram/BookListing 状态图.png` | 初始 `AVAILABLE`；只出现 `AVAILABLE`、`RESERVED`；无 `SOLD/PAID/COMPLETED/DELETED` | 一致 |
| SA-02 | `ReservationOrder` 初始状态与终态 | `UML/Statechart Diagram/ReservationOrder 状态图.png` | 初始 `ACTIVE`；`ACTIVE → CANCELLED`；`CANCELLED` 有终止符，无回归 `ACTIVE` | 一致 |
| SA-03 | 下单迁移守卫 | `BookListing 状态图` | `[买家 ≠ 卖家 ∧ 无 ACTIVE 订单 ∧ 事务提交成功]`，对应 C-01 消息 1.1.4～1.1.6 | 一致 |
| SA-04 | 取消迁移守卫 | `BookListing 状态图` | `[订单 ACTIVE ∧ 请求者 = 买家 ∧ 无其他 ACTIVE 订单]`，对应 C-02 消息 1.1.5～1.1.6 | 一致 |
| SA-05 | 取消动作写时间 | `ReservationOrder 状态图` | `ACTIVE → CANCELLED` 的动作包含 `cancelledAt = now`，与 `sql/03` 的 CHECK 一致 | 一致 |
| SA-06 | 非法迁移与失败停留 | 两张状态图 | 重复取消、越权、旧请求晚到均以红色虚线表达“拒绝请求、保持原状态” | 一致 |
| SA-07 | 活动图起止与判定 | `UML/Activity Diagram/01`～`05` | 发布、检索、下单、取消、重订均有开始/结束和判定节点；越权、重复、无结果等有异常出口 | 一致 |
| SA-08 | 活动图事务顺序与回滚 | `04_取消订单活动图.png`、`03_下单预留活动图.png` | 下单图有显式 `rollback` 节点；取消图只在底部注记“数据库写入失败时执行 rollback”，没有显式回滚活动 | 基本一致，建议补显式回滚出口 |
| SA-09 | 只读业务 | `02_检索与查看活动图.png` | 没有 `markReserved` / `markAvailable` 等写活动，`RESERVED` 只作为状态展示 | 一致 |
| SA-10 | 命名与消息对应 | 类图 + 协作图 + 顺序图 | 类图 `CancelService` 与协作图 `CancellationService` / “取消服务”语义相同但名称未统一 | 建议统一类名 |

---

## 5. 高风险点复核结果

1. **状态名分叉**：D 使用 `AVAILABLE/RESERVED`、`ACTIVE/CANCELLED`，未沿用实验二的 `ON_SALE`；一致。
2. **取消顺序画反**：取消活动图先改订单、再查其他 `ACTIVE` 订单、最后按条件恢复书籍；顺序正确。
3. **缺少守卫**：`RESERVED → AVAILABLE` 已包含“无其他 `ACTIVE` 订单”守卫；一致。
4. **重复取消**：`CANCELLED` 为终态，重复取消以红色虚线表达拒绝；一致。
5. **旧请求晚到**：`05_取消后重订活动图` 有独立 `OLD_REQUEST` 拒绝出口，不修改订单 B 和书籍状态；一致。
6. **只读业务**：检索/查看活动图没有状态更新活动；一致。
7. **异常出口**：发布缺字段/负价、自购、重复下单、越权取消、重复取消均有异常结束或返回节点；一致。
8. **事务边界**：下单/取消活动图均有开启事务、提交和回滚说明；取消图的回滚目前只在注记中，建议补显式节点。

---

## 6. 交叉检查记录

| 日期 | 检查人 | D 的提交版本/链接 | 发现问题数 | 处理结果 | 复核人 |
|---|---|---|---|---|---|
| 2026-12-07 | 王伟锋（C） | `8f34bf2` | 2 项建议 | 已记录：取消活动图补显式 rollback 出口；统一 `CancelService` / `CancellationService` 类名 | 待 A/D 复核 |

---

*本文件结论为设计推演；未运行程序，未执行数据库建表或事务测试。*
