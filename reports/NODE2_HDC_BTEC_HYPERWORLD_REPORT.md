# Milestone Node 2 研究报告：`10,240-bit Kanerva HDC` 叠加容量标度、可学习布线 `BTEC` 零浮点布尔微码突破与 `HyperWorld` 非阿贝尔群审计

**节点时间**：`2026-12-11 03:32+08:00`  
**关联数据与图表**：[`results/node2_hdc_btec_report.json`](../results/node2_hdc_btec_report.json) ｜ [`paper/figures/node2_hdc_and_btec_coevolution.pdf`](../paper/figures/node2_hdc_and_btec_coevolution.pdf)

---

## 一、核心实验发现与反自欺诚实审计

### 1.1 $(\mathbb{Z}_2)^{10240}$ Kanerva 超维联想皮层叠加容量实测
基于 Lean 4 第九模块机证定理 `hdcBind_unbinding_exact` 与 `hdcHamming_bind_isometry`，我们在纯 CPU 零浮点算术下实测了单个 `10,240`-bit（仅 `1,280` 字节）二值超向量同时叠加绑定 $K \in [1, 111]$ 组 `(Role ⊕ Filler)` 键值对并在 `101..211` 个候选概念池中精确解绑的准确率：
- 从 $K=1$、Miller 工作记忆尺度 $K=7$ 直至极端高密叠加 **$K=111$**（平均每个键值绑定仅占 `11.5` 字节！），在 40 轮独立试验共 **4,440 次解绑查询中准确率保持 `100.00%` (`1.0000`)**，单次解绑延迟仅 `0.76 ms – 1.99 ms`，完全无需 GPU 显存。

### 1.2 攻克传统 Petersen 固定随机布线 `BTEC` 欠拟合瓶颈（含诚实深度权衡披露）
此前 `DAS-AGI/btec` 在基因组启动子与高阶奇偶任务中出现训练期欠拟合（固定随机二输入扇入拓扑无法在 16 维干扰比特中命中高阶交互线对）。我们在保持导出格式 **100% 兼容零浮点 64-bit `.btec` v2 微码 (`btecfmt.Program`)** 的前提下，提出 **`DAS Learnable Wire-Address Routing`（温度退火直通 Gumbel-Softmax 可学习布线路由）**，并在 16-bit 含 11–14 个无关干扰比特的 5 类离散算法定律上进行了三方盲测对照：

| 离散算法基准 (16-bit 输入) | Petersen 固定布线 `.btec` (`2,880 B`, 0-FP) | **DAS 可学习布线 `.btec` (`1,728 B`, 0-FP)** | 稠密 FP32 ReLU MLP 对照 | PyTorch vs `.btec` 整数虚拟机逐位一致性 |
|---|---:|---:|---:|:---:|
| `order2_xor_16b` ($x_0 \oplus x_1$) | `99.71%` | **`100.00%`** | `100.00%` | `100% Exact` |
| `order3_parity_16b` ($x_0 \oplus x_1 \oplus x_2$) | `74.51%` (拓扑欠拟合) | **`100.00%` (`+25.49 pp`)** | `100.00%` | `100% Exact` |
| `order4_parity_16b` ($x_0 \oplus x_1 \oplus x_2 \oplus x_3$) | `59.47%` (退化近随机) | **`100.00%` (`+40.53 pp`)** | `100.00%` | `100% Exact` |
| `mux4_router_16b` ($x_0 ? (x_1 \oplus x_2) : (x_3 \land x_4)$) | `98.54%` | **`100.00%`** | `100.00%` | `100% Exact` |
| `full_adder_carry2_16b` (4 层混合进位树) | **`98.24%`** (`[96,96,64]`) | `79.79%` (`[64,64,48]`) | `100.00%` | `100% Exact` |

> **反自欺负面/边界披露**：在三阶/四阶奇偶校验与多路选择器上，体积缩小 40%（`1,728 B`）的可学习布线 `.btec` 彻底消除了固定随机布线的拓扑盲区（四阶奇偶从 `59.47%` 跃升至 `100.00%`）；但在电路逻辑深度恰好等于网络总层数的 `full_adder_carry2_16b` 四级混合进位树上，`frac=0.45` 处的硬直通布线跳变 (`STE`) 导致小宽度 `[64,64,48]` 电路出现局部路由锁死（`79.79%` vs 固定宽网络 `98.24%`）。这一实测发现直接指导我们在后续滚动波次中引入**渐进分层冻结布线 (Layer-wise Progressive Wire Freezing)**！

### 1.3 `HyperWorld` 非阿贝尔群顺序敏感性原生 Rust 核验
- 原生纯 Rust `hw.exe verify`：**30 项精确代数与 Clifford+T $\varepsilon$-网核验全部通过 (`30 passed, 0 failed, 0.35s`)**。
- $Q_8$ 四元数左乘穷举词审计 (`das_agi.order_audit`)：词长 $L=12$（4,096 个词）下非交换 Clifford 四元数通道达到 **`4,096 / 4,096` (`100.0%`)** 零碰撞区分，而任意交换律 `XOR` 读出上限仅为 `2,080 / 4,096` (`50.78%`)，从实验侧再次印证了生命体“超维置换绑定 + 四元数非交换状态核”双轨耦合的必要性。

---

## 二、下一滚动节点自动调度（Node 2 $\to$ Node 3）

遵循本地目标驱动无限轮询协议，系统已完成 Node 2 认识自由能更新，并立即排入 **Milestone Node 3（多周期长视界生物清醒-睡眠尖波涟漪 SWR 三值结晶 vs 静态冻结 vs 无睡眠永恒清醒灾难性遗忘三方对照实验，耦合非冯 Rust 微内核吞吐验证）**。
