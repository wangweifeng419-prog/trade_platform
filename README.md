# 校园二手书交易平台

> 面向校园用户的二手书流转平台，覆盖书籍发布、检索与查看、下单预留和订单取消。

**仓库**：`trade_platform`　·　**课程**：软件工程导论实验　·　**当前阶段**：软件设计

---

## 项目简介

校园二手书交易平台用于整理和流转校园内的闲置图书。平台围绕书籍信息发布、查询浏览和预留订单建立核心业务流程，为后续数据库设计与软件实现提供需求依据。

## 核心业务

| 业务模块 | 主要功能 |
| --- | --- |
| 书籍发布 | 发布书籍信息；一条发布记录对应一本实体书。 |
| 检索与查看 | 按书籍信息检索，并查看书籍详情和当前状态。 |
| 订单管理：下单 | 买家为可售书籍提交预留请求；系统在处理请求时核验书籍状态。 |
| 订单取消 | 买家取消自己的有效预留后，书籍恢复可售，订单历史保留。 |

> **业务边界**：下单表示预留，不包含支付、退款、物流或交易完成流程。当前需求规则以小组评审后的共享版本为准。

## 当前进度

项目已完成需求分析、数据库设计，进入软件设计阶段。本仓库目前存放实验一需求材料、实验二数据库设计材料与建表 SQL，以及实验三的软件设计共享模型；尚未包含可运行的应用程序、技术栈说明或启动脚本，相关内容会在代码纳入仓库后补充。

## 实验三 软件设计

本阶段围绕发布书籍、检索与查看、下单预留、取消订单四项核心业务，完成类图、顺序图、协作图、状态图和活动图，并进行跨模型一致性走查。共享设计入口为 [design/](design/)。

- 许文博（顺序图）：5 张正常/异常交互顺序图，见 [design/sequence/](design/sequence/)。
- 王伟锋（协作图，C 部分）：5 张通信图、对象与消息对应表、10 个场景走查汇总、D 状态图/活动图检查结论，见 [design/collaboration/](design/collaboration/)、[design/walkthrough/](design/walkthrough/) 和 [design/cross-check/](design/cross-check/)。
- 类图（A）见 [订单取消相关类图](design/订单取消/01_取消相关类图.svg)；状态图、活动图（D）见 [状态图目录](<design/UML/Statechart Diagram/>) 和 [活动图目录](<design/UML/Activity Diagram/>)。
- 实验三共享模型统一采用 `book_listing`、`reservation_order`、`user_account` 及 `AVAILABLE/RESERVED`、`ACTIVE/CANCELLED` 命名；实验二发布模块的 `book`/`ON_SALE` 命名差异已记录在走查的 R-01，正式建库前需组内统一。
- 协作图及其映射表由 [design/collaboration/tools/generate_communication.py](design/collaboration/tools/generate_communication.py) 生成，可按 [design/README.md](design/README.md) 第 5 节复现。
- [王伟锋的实验三个人报告（C 部分：协作图、消息对应、场景走查）](docs/reports/实验三/32406300079_王伟锋_实验三.docx) 包含五类 UML 图说明、取消订单协作图与 13 条消息对应、6 个场景走查和 D 状态图/活动图交叉检查结论。
- [林航的实验三个人报告（第四模块：订单取消）](docs/reports/实验三/32406300081_林航_实验三.docx) 包含五类 UML 图和七个设计走查场景。取消按原订单号核验买家和有效状态，订单与书籍在同一事务内更新；旧请求不能释放后来被其他买家预留的书籍。可编辑模型见 [订单取消设计图](design/订单取消/)。

## 实验二数据库设计

本阶段由王伟锋负责发布书籍模块的数据库设计，许文博负责下单模块，吴锦森负责查询模块，林航负责订单取消模块；成果入口为 [database/](database/) 和 [sql/](sql/)。

- 王伟锋（发布模块）：`app_user`、`book_category`、`book` 三张表，设计说明、概念 ER 图、表间关系图和数据字典见 [database/README.md](database/README.md)，建表 SQL 见 [sql/04_book_publish.sql](sql/04_book_publish.sql)。
- 许文博（下单模块）：个人报告见 [docs/reports/实验二/](docs/reports/实验二/)，建表 SQL 见 [sql/](sql/) 下的 `01_user_account.sql`、`02_book_listing.sql`、`03_reservation_order.sql`。
- 吴锦森（查询模块）：个人报告见 [docs/reports/实验二/](docs/reports/实验二/)，建表 SQL 见 [sql/](sql/) 下的 `05_publisher_account.sql`、`06_book_type.sql`、`07_book_info.sql`。
- 林航（订单取消模块）：个人报告见 [docs/reports/实验二/](docs/reports/实验二/)，概念 ER 图与表间关系图见 [docs/reports/实验二/diagrams/](docs/reports/实验二/diagrams/)。订单取消不新增实体和表，复用下单模块的三张表（`user_account`、`book_listing`、`reservation_order`），表名与 [sql/](sql/) 下 `01`～`03` 一致。
- 组级互评交换材料（第 18 组）：[互评交换材料_第18组.docx](docs/reports/实验二/互评交换材料_第18组.docx)，含概念 ER 图、三表数据字典、表间关系图、规范化分析与 4 个走查场景；以 `sql/01`～`03` 的订单链路命名为统一口径，发布模块命名差异在文末标注为组内待合并事项。
- 互评记录（第 18 组审第 19 组）：[互评记录_第18组审第19组.docx](docs/reports/实验二/互评记录_第18组审第19组.docx)，按《03_实验二_互评与提交记录》模板填写第 1～4 项；结论为：概念模型需修改、表结构与约束需修改、表间关系图需修改、业务场景符合。意见处理、修订后复核与提交入口由第 19 组填写。
- 当前两套材料对用户、书籍、订单的命名和状态值尚未统一（例如 `app_user` / `user_account`、`book` / `book_listing`、`ON_SALE` / `AVAILABLE`）；正式合并建库前需组内确认统一命名，暂不覆盖任何一方已提交内容。

## 文档入口

- [实验一需求分析材料](docs/reports/实验一/)
- [实验二数据库设计材料（王伟锋·发布模块）](database/)
- [实验二个人报告（王伟锋）](docs/reports/实验二/32406300079_王伟锋_实验二.docx)
- [实验二个人报告（许文博·下单模块）](<docs/reports/实验二/32406300083 许文博 软件243.docx>)
- [实验二个人报告（吴锦森·查询模块）](<docs/reports/实验二/32406300082 吴锦森 软件243.docx>)
- [实验二个人报告（林航·订单取消模块）](docs/reports/实验二/32406300081_林航_实验二.docx)
- [实验二互评交换材料（第 18 组）](docs/reports/实验二/互评交换材料_第18组.docx)
- [实验二互评记录（第 18 组审第 19 组）](docs/reports/实验二/互评记录_第18组审第19组.docx)
- [实验二设计图（林航·订单取消模块及组级交换材料）](docs/reports/实验二/diagrams/)
- [实验二建表 SQL](sql/)
- [实验三软件设计共享模型](design/)
- [实验三协作图与消息对应说明](design/collaboration/README.md)
- [实验三场景走查汇总](design/walkthrough/scenarios.md)
- [实验三状态图/活动图交叉检查结论](design/cross-check/state-activity-check.md)
- [实验三个人报告（王伟锋）](docs/reports/实验三/32406300079_王伟锋_实验三.docx)
- [实验三个人报告（许文博）](docs/reports/实验三/32406300083_许文博_实验三.docx)
- [实验三个人报告（吴锦森）](docs/reports/实验三/3240630082_吴锦森_实验三.docx)
- [实验三个人报告（林航）](docs/reports/实验三/32406300081_林航_实验三.docx)
- [AI Agent 开发规范](AGENTS.md)

## 仓库结构

~~~text
.
├── AGENTS.md                # 项目级 AI Agent 开发规范
├── README.md
├── database/                # 实验二发布模块数据库设计材料（王伟锋）
│   ├── README.md
│   ├── design.md
│   ├── data-dictionary.md
│   └── diagrams/            # 概念ER图、表间关系图及生成脚本
├── design/                  # 实验三软件设计共享模型
│   ├── README.md            # 设计范围、命名基线、图索引
│   ├── sequence/            # 顺序图（许文博）
│   ├── collaboration/       # 协作图、消息对应表与生成脚本（王伟锋）
│   ├── walkthrough/         # 场景走查汇总（王伟锋）
│   └── cross-check/         # 状态图/活动图检查结论（王伟锋）
├── docs/
│   └── reports/
│       ├── 实验一/          # 实验一需求分析报告
│       ├── 实验二/          # 实验二数据库设计个人报告、组级互评交换材料与互评记录
│       │   └── diagrams/    # 林航（订单取消模块）及组级交换材料用图、生成脚本
│       └── 实验三/          # 实验三个人报告
└── sql/                     # 实验二建表 SQL
    ├── 01_user_account.sql  # 下单模块：用户
    ├── 02_book_listing.sql  # 下单模块：书籍
    ├── 03_reservation_order.sql # 下单模块：订单
    ├── 04_book_publish.sql  # 发布模块：用户、分类、书籍
    ├── 05_publisher_account.sql  # 管理模块：发布者
    ├── 06_book_type.sql  # 管理模块：书籍类型
    └── 07_book_info.sql  # 管理模块：书籍信息
~~~

## 小组协作信息

| 信息 | 当前状态 |
| --- | --- |
| 小组规模 | 4 人 |
| 小组编号 | 第 18 组 |
| 成员 GitHub 账号与分工 | 待组内确认 |
| GitHub Projects 看板 | 待补充链接 |

---

*需求、数据库设计与个人报告应随小组评审结果同步更新；阶段成果以仓库实际文件为准。*
