---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-21"
date: 2026-12-21 08:00:00 +0800
categories: [每日论文精选]
tags: [强化学习, 视频生成, DiffusionART, DiffusionNFT, Flow-GRPO, DMD]
description: "从梯度响应理解扩散强化学习，以及时空密集奖励的实际实验。"
highlights: [{"label":"跨 prefix 状态波动","value":"0.365 → 0.518","detail":"第 1→8 步，GenEval 重采样。"},{"label":"动作相关波动","value":"0.454 → 0.171","detail":"相同实验，高噪声阶段动作影响更大。"},{"label":"DMD 人评胜率","value":"59.4%","detail":"DenseReward 时空变体 vs 原方法。"}]
hero_chart: {"title":"DenseReward · 总体人评胜率 / %","max":100,"bars":[{"label":"DPO","value":66.3,"display":"66.3%"},{"label":"DiffusionNFT","value":56.9,"display":"56.9%"},{"label":"DMD","value":59.4,"display":"59.4%"}],"note":"相对各自原方法；不同方法的胜率不能当作绝对质量排名。","source":"https://arxiv.org/abs/2612.26930"}
---

本期是 12 月 21 日研究精选的公开归档。仅整理公开论文；以下数值来自作者，未作独立复现。

## 01 · Supercharging Visual Generation：从更新方向理解扩散 RL

NUS / Kling AI / HKUST · [论文](https://arxiv.org/abs/2612.26994) · [作者解读](https://vanzll.github.io/blog/diffusion-rl/) · [DiffusionART 实现](https://github.com/vanzll/DiffusionART)

这不是提出第四种强化学习算法，而是从输出空间梯度、网络 Jacobian 和跨样本聚合的角度审视 Flow-GRPO、DiffusionNFT 与 DiffusionART。关键在于奖励如何进入更新，以及量值相似的 loss 是否真的提供方向相近的参数梯度。

<div class="research-flow" aria-label="强化学习更新路径">
 <div><strong>Rollout</strong><small>采样实际轨迹与最终样本</small></div><span aria-hidden="true">→</span>
 <div><strong>Reward</strong><small>输出评分、组内相对信号</small></div><span aria-hidden="true">→</span>
 <div><strong>指导方向</strong><small>策略梯度或 endpoint covariance</small></div><span aria-hidden="true">→</span>
 <div><strong>参数更新</strong><small>Jacobian、聚合与恢复项</small></div>
</div>

论文 Figure 2 使用同一 prefix 上的动作重采样隔离信用分配。随降噪进行，动作所带来的相对奖励差异收缩，已继承状态造成的差异变大：

<figure class="research-figure">
<figcaption><strong>GenEval 受控重采样：奖励标准差</strong>（Figure 2，作者报告）</figcaption>
<div class="research-bars" aria-label="第1步与第8步组内及跨组标准差">
  <div class="research-bar"><span>第1步 · 动作</span><i style="--bar:87.6%"></i><b>0.454</b></div>
  <div class="research-bar"><span>第8步 · 动作</span><i style="--bar:33%"></i><b>0.171</b></div>
  <div class="research-bar"><span>第1步 · 状态</span><i style="--bar:70.5%"></i><b>0.365</b></div>
  <div class="research-bar"><span>第8步 · 状态</span><i style="--bar:100%"></i><b>0.518</b></div>
</div>
<p class="research-note">同一坐标轴，最大值 0.518。动作指固定 prefix 时的奖励波动；状态指跨 prefix 平均奖励的波动。不是任意调度或四步模型的实测。</p>
</figure>

| 方法（Table 2） | 单状态参数响应 P/F | 跨状态聚合保留率 |
|---|---:|---:|
| Flow-GRPO | 3.8 | 29.7% |
| DiffusionNFT | 41.4 | 24.7% |
| DiffusionART | 128.6 | 27.1% |

大幅不同的参数响应说明不能仅靠 loss 大小来配置恢复项与指导项。表中是指定测量条件的探针，而非推荐训练系数。另一个有价值的结论是高噪声训练可能通过共享参数影响其他推理步；不应直接假定任意四步调度的第一步最有价值。

**最小实验：** 固定实际 rollout、奖励和模型；分别记录各时间步指导与恢复的参数梯度范数、余弦及真实优化步编号。比较全部时间步和实际高噪声子集，确保 rollout NFE 与训练算力分开核算。不要把更新阶段计算下降等同于端到端加速。

## 02 · DenseReward：时空密集奖励

NVIDIA / UIUC · [论文](https://arxiv.org/abs/2612.26930) · [代码](https://github.com/xiahongchi/DenseReward)

把视频整体奖励扩展为短时间窗和空间区域评分，分别适配 DPO、DiffusionNFT 和 reward-weighted DMD 的本地质量信号。全局评分相同的两个视频，可能存在完全不同的局部缺陷；区域权重需要保留整体目标，而不是直接把候选中背景或有效的遮挡认定为错误。

<figure class="research-figure">
<figcaption><strong>时空方案的总体质量人评胜率</strong>（作者 Table 1，%，50% 为平局基准）</figcaption>
<div class="research-bars">
 <div class="research-bar"><span>DPO vs 原方法</span><i style="--bar:66.3%"></i><b>66.3%</b></div>
 <div class="research-bar"><span>DPO vs 仅时间</span><i style="--bar:65%"></i><b>65.0%</b></div>
 <div class="research-bar"><span>NFT vs 原方法</span><i style="--bar:56.9%"></i><b>56.9%</b></div>
 <div class="research-bar"><span>NFT vs 仅时间</span><i style="--bar:55.8%"></i><b>55.8%</b></div>
 <div class="research-bar"><span>DMD vs 原方法</span><i style="--bar:59.4%"></i><b>59.4%</b></div>
 <div class="research-bar"><span>DMD vs 仅时间</span><i style="--bar:56%"></i><b>56.0%</b></div>
</div>
<p class="research-note">90 对视频划分到六种比较，32 名参与者盲评；百分比为选择时空变体的比例。结果不意味着图片任务中相同收益。</p>
</figure>

**最小实验：** 对已经缓存的候选先人工标记局部缺陷与正确区域，检查整体奖励与局部排序是否冲突。固定候选、模型和评测，先比较全图与区域方向，不直接修改训练损失。若错误区域缺乏可观测证据，单独编码待复核，不能用数值零代替未知。

## 小结

两项研究的共同启示：判断强化学习是否有效，不能只看平均 reward 或最优样本。首先区分打分有效性、实际训练更新方向与候选覆盖，再安排新的训练实验。
