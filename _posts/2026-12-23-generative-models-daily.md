---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-23"
date: 2026-12-23 08:53:00 +0800
categories: [每日论文精选]
tags: [少步蒸馏, DiT, 强化学习, 图像编辑]
description: "条件感知蒸馏、少步多样性与 ART 轨迹重放一致性。"
highlights: [{"label":"四步 HPS","value":".3006 → .3200","detail":"ASCSD：CA+DM vs CA+Traj。"},{"label":"多样性 LPIPS","value":".641 → .711","detail":"Imprint vs DMD，同 prompt 不同样本。"},{"label":"Imprint 训练成本","value":"95.9 GPUh","detail":"与其他方法训练预算并不相同。"}]
hero_chart: {"title":"Imprint · 多样性 LPIPS","max":1,"bars":[{"label":"DMD","value":0.641,"display":".641"},{"label":"DMD2","value":0.665,"display":".665"},{"label":"π-Flow","value":0.655,"display":".655"},{"label":"Imprint","value":0.711,"display":".711"}],"note":"同 prompt 的不同生成样本，越高越多样，不代表重建更精确。","source":"https://arxiv.org/abs/2612.35006"}
---

本文为原期研究精选的公开归档，按原发布日期整理。数字为论文作者报告，未独立复现；不同任务、指标和算力预算不直接混比。


## 01 · ASCSD：条件感知和轨迹锚点

[论文](https://arxiv.org/html/2612.35009) · [MIT 代码](https://github.com/851695e35/ASCSD)

将条件和无条件分数之差提取为条件感知的监督（CA），用冻结 teacher 的速度或轨迹锚点减少 Student 偏离。四步 Klein Base 9B、COCO10K：

| 变体 | HPS ↑ | Pick ↑ | FID-T ↓ |
|---|---:|---:|---:|
| CA + DM | .3006 | 22.11 | 23.37 |
| CA + Traj | .3200 | 22.89 | 21.12 |
| CA + Vel | .3185 | 22.79 | 24.49 |
| CA + DM + Vel | .2944 | 22.39 | 13.15 |

<figure class="research-figure"><figcaption><strong>同一四步设置的 HPS</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>CA + DM</span><i style="--bar:85.89%"></i><b>0.3006</b></div>
<div class="research-bar"><span>CA + Traj</span><i style="--bar:91.43%"></i><b>0.32</b></div>
<div class="research-bar"><span>CA + Vel</span><i style="--bar:91.00%"></i><b>0.3185</b></div>
<div class="research-bar"><span>CA + DM + Vel</span><i style="--bar:84.11%"></i><b>0.2944</b></div>
</div><p class="research-note">FID-T 是对 teacher 的距离，并非真实图像 FID；不要与 HPS 合成为单一分数。</p></figure>

另一个 4B 末步感知监督对照：真实 FID 40.13→31.70，但 GenEval .774→.761。质量和条件执行并不总是同向，教师距离也不是实际质量的替代。

**启示：** 固定轨迹、噪声和推理步数，先对比速度 anchor 与轨迹 anchor 的实际方向，再判断是否适合现有蒸馏目标；尚未验证蒸馏完成的权重。

## 02 · Imprint Learning：少步蒸馏中的多样性

[论文](https://arxiv.org/html/2612.35006) · [代码](https://github.com/rayryz/imprint-learning) · [模型及训练 prompt](https://huggingface.co/rayryz/imprint-learning)

<div class="research-flow" aria-label="方法流程"><div><strong>Teacher 样本</strong><small>吸引</small></div><span aria-hidden="true">→</span><div><strong>Student 样本</strong><small>排斥</small></div><span aria-hidden="true">→</span><div><strong>访问中间状态</strong><small>细化方向</small></div><span aria-hidden="true">→</span><div><strong>评估</strong><small>多样性、正确性、成本</small></div></div>

SD3.5-M 512 分辨率、四步对照：

| 方法 | Diversity LPIPS ↑ | GenEval ↑ | GPU-hours |
|---|---:|---:|---:|
| DMD | .641 | .679 | 80.5 |
| DMD2 | .665 | .693 | 149 |
| π-Flow | .655 | .701 | 68.9 |
| Imprint | .711 | .685 | 95.9 |

<figure class="research-figure"><figcaption><strong>同 prompt 多样性 LPIPS（越高越多样）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>DMD</span><i style="--bar:64.10%"></i><b>0.641</b></div>
<div class="research-bar"><span>DMD2</span><i style="--bar:66.50%"></i><b>0.665</b></div>
<div class="research-bar"><span>π-Flow</span><i style="--bar:65.50%"></i><b>0.655</b></div>
<div class="research-bar"><span>Imprint</span><i style="--bar:71.10%"></i><b>0.711</b></div>
</div><p class="research-note">此处 LPIPS 是不同生成样本之间的多样性，不是重建误差；不同方法训练预算不相等。</p></figure>

完整方法 FID 15.08，删除 repulsion 后为 34.93；GenEval .685 vs .504。不可直接外推到 Klein ART 或把选步反传等同于全轨迹精确反传。

## 03 · 工程观察：ART replay 的 CFG 一致性

[verl-omni PR #1106 49f9d9e](https://github.com/verl-project/verl-omni/pull/1106/files/49f9d9e3d1d263b702bb5fde69917d7df590612e)

该更新修正特定 LTX-2.3 CFG 重建及条件分支问题，不证明其他图像训练实现出错。

**最小实验：** 如果缓存中保留实际相邻状态，先将冻结 actor 输入与原采样状态对齐，执行真实 scheduler 步和存储精度转换，再与缓存下一状态比较。这样能够低成本定位转移不一致。但即使转移相等，BF16 缓存也不能可靠反演原始 velocity；需要精确 guidance 时应保留真正的 post-CFG scheduler 输入量。不要把一个公开 PR 当作修改所有训练器的理由。
