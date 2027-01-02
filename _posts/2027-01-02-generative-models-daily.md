---
layout: research_classic
title: "生成模型日报 01.02 · FlowSEC：重新审视 DiffusionART 的更新方向"
date: 2027-01-02 08:00:00 +0800
categories: [每日论文精选]
tags: [强化学习, Flow Matching, DiffusionART, 少步蒸馏, DiT, 视频生成]
paper_keywords: ["FlowSEC FlowSFC A Tale of Two Centers DiffusionART 2612.49175"]
research_topics: [强化学习, 少步蒸馏, DiT, 视频生成]
description: "FlowSEC 将 ART 的组内共享协方差改为局部端点差；Wan2.1 16步 VBench 84.17→84.42（不同迭代），4步 DMD OCR 0.402→0.874，保留多样性。"
research_date: "2027-01-02"
archive_takeaways:
  - paper: "FlowSEC"
    note: "把 ART 全组共享方向改为逐样本局部方向；OCR 0.93 时 DINOv2 Vendi 高17%，视频16步对照非等预算。"
  - paper: "FlowSEC + DMD"
    note: "4步 SD3.5-M DMD OCR 0.402→0.874；保留蒸馏约束，但没有4/6/8步视频 ART 同预算对比。"
cover_figure:
  url: "https://arxiv.org/html/2612.49175v1/TwoCentersMerged.png"
  number: "Fig. 1"
  label: "速度场中心与样本端点中心"
  author: "Jaemoo Choi et al."
  paper: "https://arxiv.org/abs/2612.49175"
  license: "CC BY 4.0"
---

> **本期精选一篇（A+）**：直接对比 DiffusionART，提出不额外训练 reward critic 的局部更新方向，同时验证4步图像蒸馏模型。值得复现的核心是多模态 reward 下的多样性，不是宣称少步视频已经全面超过 ART。

**A Tale of Two Centers: Understanding and Improving Reward Fine-Tuning of Flow Models**

2026-12-30 提交 · 2027-01-01 公开列表 · Jaemoo Choi, Wei Guo, Molei Tao, Arash Vahdat, Julius Berner, Yongxin Chen · Georgia Tech / NVIDIA · [论文](https://arxiv.org/abs/2612.49175) · [全文](https://arxiv.org/html/2612.49175v1) · [作者项目](https://jaemoo-choi.github.io/FlowCentering/)（尚未核实新训练代码或权重下载）。

## 01 / 方法：为什么不是让所有样本沿同一个方向走？

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.49175v1/TwoCentersMerged.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.49175v1/TwoCentersMerged.png" width="2032" height="748" alt="SFC 与 SEC：速度场均值中心 vs. 每个样本自己的端点" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · SFC 与 SEC：速度场均值中心 vs. 每个样本自己的端点</strong><span>Choi et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.49175">论文</a> · CC BY 4.0 · 原站直链</span></figcaption></figure>

| 方法 | Reward 更新中心 | 特性 |
|---|---|---|
| DiffusionART | 同一 prompt 的样本协方差 | 全组共享方向 |
| FlowSFC | 辅助拟合的 rollout 边缘速度场 | 需要额外拟合与跟踪 |
| FlowSEC | 每个样本的端点及其 reward | 局部方向，不额外训练辅助速度 |

<div class="rr-flow"><div class="rr-flow-row"><div>同一 prompt<br>G 个初始噪声</div><span class="rr-flow-arrow">→</span><div>相关噪声<br>每 n 个为邻域</div><span class="rr-flow-arrow">→</span><div>完整 rollout<br>端点及 reward</div><span class="rr-flow-arrow">→</span><div>每个样本<br>独立方向回归</div></div><p class="rr-note">概念流程重绘，训练使用真实 rollout 状态；不要求 reward 可反传。</p></div>

<div class="rr-math">
\[
z_i=\sqrt{1-s^2}\,z_B+s\epsilon_i,\quad
d_i=\frac1n\sum_{j\in B_i}(r_j-r_i)(x_0^j-x_0^i).
\]
\[
\mathcal L_{\rm SEC}=\frac{t}{D}\left\|v_\theta^i-
\operatorname{sg}\!\left[v_{\rm old}^i-\lambda\frac{d_i}{\operatorname{RMS}(d)}\right]\right\|^2
\]
</div>

这里 D 是 latent 维度。每个初始噪声的边缘分布仍为标准高斯，但同一邻域内相关。ART 的对应方向为组内 Cov(r,x₀)。论文使用 n=4、s=0.1、λ=1，并保留 ART 的正则项。实际实现须处理全部同分时的零 RMS。

**理论边界：**端点足够接近、reward 可局部线性化时，

<div class="rr-math">
\[
\langle d_i,\nabla R(x_0^i)\rangle\approx
\frac1n\sum_{j\in B_i}
\left(\nabla R(x_0^i)^\top(x_0^j-x_0^i)\right)^2\ge0 .
\]
</div>

这是局部一阶结果；阈值型 reward、生成结果跨模式跳变、共享网络参数和中间轨迹传播并不享有无条件单调提升保证。reward 同分时奖励方向为零，但旧策略锚点仍可能产生更新。

## 02 / 视频：VBench 的小幅提升，语义与多样性更值得看

<div class="rr-chart"><h3>Wan2.1-T2V-1.3B · VBench Overall ↑</h3><div class="rr-simplebars"><div><span>Base</span><i style="--w:83.100%"></i><b>83.10</b></div><div><span>DiffusionART</span><i style="--w:84.170%"></i><b>84.17</b></div><div><span>FlowSFC</span><i style="--w:84.390%"></i><b>84.39</b></div><div><span>FlowSEC</span><i style="--w:84.420%"></i><b>84.42</b></div></div><p class="rr-note">Table 4 原始数据重绘 · 0–100 零基准 · ART/SFC 36轮，SEC 45轮，不是同预算胜负。</p></div>

| 方法 | 动态 ↑ | 质量 ↑ | 语义 ↑ | 总分 ↑ | 训练 KL ↓ |
|---|---:|---:|---:|---:|---:|
| Base | 65.28 | 83.72 | 80.64 | 83.10 | 0 |
| DiffusionART | **83.33** | **85.87** | 77.34 | 84.17 | .195 |
| FlowSFC | 75.00 | 85.27 | **80.86** | 84.39 | .068 |
| FlowSEC | 81.94 | 85.54 | 79.97 | **84.42** | .055 |

固定 Wan2.1-T2V-1.3B，480×832、53帧、16步 DPM-Solver-2、CFG 5；每轮32 prompts×8视频，评估946 prompts。动态、画质 ART 略占优。SEC 的低训练 KL 不等于独立质量证明。**不是6/8步部署模型的结果。**

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.49175v1/figs/qualitative_wan/film_wanmain.jpg" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.49175v1/figs/qualitative_wan/film_wanmain.jpg" width="3045" height="2141" alt="同 prompt、同初始噪声的选取视频帧对比" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 同 prompt、同初始噪声的选取视频帧对比</strong><span>Choi et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.49175">论文</a> · CC BY 4.0 · 原站直链</span></figcaption></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.49175v1/figs/qualitative_wan/frames_bossbaby.jpg" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.49175v1/figs/qualitative_wan/frames_bossbaby.jpg" width="2434" height="1038" alt="一个 prompt 的8个未筛选视频中间帧：风格多样性" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 6 · 一个 prompt 的8个未筛选视频中间帧：风格多样性</strong><span>Choi et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.49175">论文</a> · CC BY 4.0 · 原站直链</span></figcaption></figure>

## 03 / 图像：同 OCR 精度、更多模式；4步亦有实测

<div class="rr-chart"><h3>DINOv2 Vendi · 同 OCR 0.93 的 CFG 对照</h3><div class="rr-simplebars"><div><span>DiffusionART</span><i style="--w:72.000%"></i><b>2.16</b></div><div><span>FlowSEC</span><i style="--w:84.000%"></i><b>2.52</b></div></div><p class="rr-note">Fig. 4；0–3 零基准；+17%，作者另报告 recall 约7倍、coverage 超2倍。</p></div>

<div class="rr-chart"><h3>复用 rollout 四遍 · DINOv2 Vendi ↑</h3><div class="rr-simplebars"><div><span>DiffusionART</span><i style="--w:64.333%"></i><b>1.93</b></div><div><span>FlowSEC</span><i style="--w:87.667%"></i><b>2.63</b></div></div><p class="rr-note">Fig. 5；0–3 零基准；不同训练运行，非同样本逐一配对。</p></div>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.49175v1/figs/qualitative_ocr/off_qual.jpg" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.49175v1/figs/qualitative_ocr/off_qual.jpg" width="1858" height="1994" alt="复用 rollout 后，相同 prompt 的未筛选生成结果" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 14 · 复用 rollout 后，相同 prompt 的未筛选生成结果</strong><span>Choi et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.49175">论文</a> · CC BY 4.0 · 原站直链</span></figcaption></figure>

<div class="rr-chart"><h3>4步 DMD student · OCR ↑</h3><div class="rr-simplebars"><div><span>Base</span><i style="--w:40.200%"></i><b>0.402</b></div><div><span>RVM</span><i style="--w:78.500%"></i><b>0.785</b></div><div><span>GuidanceNFT</span><i style="--w:79.800%"></i><b>0.798</b></div><div><span>FlowSFC</span><i style="--w:83.700%"></i><b>0.837</b></div><div><span>FlowSEC</span><i style="--w:87.400%"></i><b>0.874</b></div></div><p class="rr-note">Table 5 与 §5.2 初始值 · 0–1 零基准；SD3.5-M 蒸馏学生；无 CFG。</p></div>

| 4步设置 | 初始 OCR | GuidanceNFT | FlowSFC | FlowSEC |
|---|---:|---:|---:|---:|
| 4-jump flow map | .579 | .910 | .882 | **.933** |
| 4-step DMD student | .402 | .798 | .837 | **.874** |

4步仍保留 flow-map consistency / DMD loss；不增加辅助速度中心。DMD 的初始教师固定。表5 的4步实验未列 ART，OCR 又是训练 reward。独立指标并非全面获胜：DMD 学生 ImageReward 为 SEC 1.314、SFC 1.336；Aesthetic 5.287、5.305。没有中文长文本专项验证。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.49175v1/figs/qualitative_ocr/dmd_qual.jpg" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.49175v1/figs/qualitative_ocr/dmd_qual.jpg" width="1858" height="1616" alt="4步 DMD student：同 prompt 的8张未筛选样本" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 16 · 4步 DMD student：同 prompt 的8张未筛选样本</strong><span>Choi et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.49175">论文</a> · CC BY 4.0 · 原站直链</span></figcaption></figure>

## 04 / 最小复现实验：区分邻域采样与逐样本中心

| 组 | 初始噪声 | Reward 方向 |
|---|---|---|
| A | 独立高斯 | ART 全组协方差 |
| B | 相关高斯邻域 | ART 全组协方差 |
| C | 相关高斯邻域（与 B 同 seed） | SEC 逐样本方向 |

- 同一公开模型 checkpoint、4/6/8部署 grid 分别实验。固定 prompt、NFE、G=8、reward、优化步数；B/C 共用 n=4、s=.1。每组记录总 GPU 小时和 reward 调用数。
- 先测邻域端点距离、有效 reward 差/平局比例、方向余弦、RMS 零值。再比较训练 reward、独立质量/语义/运动、组内 diversity；不能只看平均 reward。
- 对视频使用相同帧率和长度，单列动态/静态 prompt；关键是弱运动与风格坍缩是否改善，而不是将16步结论外推到6/8步。

**推荐理由：**在 ART 基础上只替换奖励方向即可形成干净消融；同时具备可解释的多样性假设和可核对的对照实验。原文暂不能证明等算力更快、少步视频更优或任意 reward 都有效。

[论文 §3.2 / §4.2 / §5 / Appendix C](https://arxiv.org/html/2612.49175v1) · [作者项目页](https://jaemoo-choi.github.io/FlowCentering/)
