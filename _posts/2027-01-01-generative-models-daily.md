---
layout: research_classic
title: "生成模型日报 01.01 · 逐步奖励、生成式 Critic 与反思自蒸馏"
date: 2027-01-01 08:00:00 +0800
categories: [每日论文精选]
tags: [强化学习, Flow Matching, OPD, 少步蒸馏, DiT, VLM Judge]
paper_keywords: ["FMPI Flow Map Credit Assignment 2612.48168", "FlowMentor 2612.48368", "T2I-OPSD Learning from Reflection 2612.47972"]
research_topics: [强化学习, 少步蒸馏, DiT, VLM Judge]
description: "FMPI：单轨迹对称信用分配，20步 HPSv3 13.41→15.62；FlowMentor：潜空间评价与蒸馏联合，GenEval-2 18.1→32.4；T2I-OPSD：反思目标带冻结锚点，GenEval 77.17→85.04。"
research_date: "2027-01-01"
archive_takeaways:
  - paper: "FMPI"
    note: "一条 SDE 轨迹加对称端点探测；20步 HPSv3 13.41→15.62，在线蒸馏出2/4步学生。"
  - paper: "FlowMentor"
    note: "同一潜空间 Critic 兼教师；跨任务 GenEval-2 18.1→32.4，40步评测，代码尚未发布。"
  - paper: "T2I-OPSD"
    note: "学生生成图及反思作教师条件，冻结锚点抑制漂移；GenEval 77.17→85.04，50步评测。"
cover_figure:
  url: "https://arxiv.org/html/2612.48168v1/figure1.png"
  number: "Fig. 1"
  label: "流映射端点评价与对称信用分配"
  author: "Ke Hu et al."
  paper: "https://arxiv.org/abs/2612.48168"
  license: remote
---

> **本期判断**：12月30日提交、31日进入公开列表的三篇工作，分别把生成过程中的「哪一步更好」「如何给出正确方向」「如何防止教师随学生共同漂移」变成可检验的目标。优先读 FMPI 的成本/信用分配，以及 T2I-OPSD 的反思失效诊断。三篇尚未核实有可直接运行的新增训练代码；选择依据是团队、方法和对照实验，不是开源承诺。

| 优先级 | 工作 | 最关键对照 | 可借鉴点 |
|---|---|---|---|
| A+ | FMPI | FLUX.1-dev / 20步 HPSv3 13.41→15.62 | 单轨迹信用，在线蒸馏 critic |
| A+ | T2I-OPSD | BAGEL / GenEval 77.17→85.04 | 冻结锚点、固定输入反思诊断 |
| A | FlowMentor | SD3.5-M / 40步 GenEval-2 18.1→32.4 | 局部 reward + 可信状态蒸馏 |

## 01 / FMPI：用流映射做信用分配，训练同时产生少步模型

**Flow Map Credit Assignment for Diffusion Reinforcement Learning**

2026-12-30 · Ke Hu, Lingxiao Yang, Chengru Song, Peiqin Sun · KlingAI Research · [原文](https://arxiv.org/abs/2612.48168) · [全文](https://arxiv.org/html/2612.48168v1)（未核实作者新代码/权重发布）

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.48168v1/figure1.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.48168v1/figure1.png" width="1600" height="900" alt="Flow map policy iteration：单轨迹、对称探测、在线蒸馏" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · Flow map policy iteration：单轨迹、对称探测、在线蒸馏</strong><span>Hu et al. · 作者原图 · 原站直链 · <a href="https://arxiv.org/abs/2612.48168">论文</a> · 原站直链</span></figcaption></figure>
### 同一个中间状态，两条对称候选

普通 group reward 需要为同一 prompt 生成 K 条完整轨迹。FMPI 用 flow map 近似当前策略从任意噪声状态到清洁端点的确定性映射。在随机转移的同一个 SDE 均值周围取正负噪声，对两种扰动分别预测端点，再用现有黑盒 reward 评分。只执行正样本为实际轨迹；负样本用来估计该步信用。

<div class="rr-flow"><div class="rr-flow-row"><div>当前策略<br>单条 SDE rollout</div><span class="rr-flow-arrow">→</span><div>同一步<br>正/反噪声探测</div><span class="rr-flow-arrow">→</span><div>Flow map<br>两个预测端点</div><span class="rr-flow-arrow">→</span><div>终点 reward 差<br>该步 policy gradient</div></div><p class="rr-note">概念流程重绘。Flow map 随策略在线蒸馏，而不是固定一个预训练 reward 网络。</p></div>

<div class="rr-math">
\[
x^\pm=\mu_\theta^{\mathrm{SDE}}(s_k)\pm\sigma_k\epsilon_k,\qquad
Q_\phi(s_k,x)=R(F_\phi(x,t_{k+1}),c)
\]
\[
A_k^{\mathrm{sym}}=\frac{Q_\phi(s_k,x^+)-Q_\phi(s_k,x^-)}{2},\quad
\mathbb E_\epsilon[A_k^{\mathrm{sym}}]=0.
\]
</div>

这不是从 ODE 均值随意添加噪声：论文用保持连续时间边缘分布的反向 SDE，有限步离散近似仍需验证。按论文 Eq. 16，对高斯策略的 log-prob 梯度乘上对称优势及正系数的倒数。无须 reward 可微，但要求 flow map 的端点差足够可靠。在线蒸馏用当前速度场为教师，sCM 为默认方案；附录还比较了 PSD/LMD。三个 critic 版本都先从冻结 FLUX.1-dev 蒸馏 10,000 updates（附录 B 的对照），不能只计算策略训练 rollout。

### 原文数据：20步同骨干的 reward

<div class="rr-chart"><h3>HPDv2 测试集 HPSv3 ↑（20步；训练 reward）</h3><div class="rr-simplebars"><div><span>Base</span><i style="--w:83.813%"></i><b>13.41</b></div><div><span>Flow-GRPO K=8</span><i style="--w:94.125%"></i><b>15.06</b></div><div><span>Flow-GRPO K=24</span><i style="--w:95.688%"></i><b>15.31</b></div><div><span>MixGRPO</span><i style="--w:95.938%"></i><b>15.35</b></div><div><span>TempFlow-GRPO</span><i style="--w:97.000%"></i><b>15.52</b></div><div><span>FMPI</span><i style="--w:97.625%"></i><b>15.62</b></div></div><p class="rr-note">Table 1 原始数据重绘；400个 HPDv2 测试 prompts · 0–16 零基准</p></div>
 
| 方法 | HPSv3 10步 ↑ | 20步 ↑ | 50步 ↑ | 独立 PickScore ↑ | 独立 HPSv2.1 ↑ |
|---|---:|---:|---:|---:|---:|
| Base | 12.82 | 13.41 | 13.53 | .876 | .303 |
| Flow-GRPO K=24 | 15.37 | 15.31 | 15.24 | **.890** | .347 |
| TempFlow-GRPO | 15.51 | 15.52 | 15.47 | .885 | .350 |
| FMPI | **15.62** | **15.62** | **15.58** | .885 | **.351** |

达到 HPSv3=15.0 的 rollout 迭代：FMPI 80、TempFlow-GRPO 100、GRPO K24 200、K8 300。不是 GPU 小时等价对比。FMPI 额外需要 flow-map 计算、两个端点 decode/reward 和 critic 更新。未见同算力 ART 比较，亦非视频评测。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.48168v1/figure6.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.48168v1/figure6.png" width="1413" height="597" alt="在线 flow map 的1/2/4步生成与教师对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 6 · 在线 flow map 的1/2/4步生成与教师对照</strong><span>Hu et al. · 作者原图 · 原站直链 · <a href="https://arxiv.org/abs/2612.48168">论文</a> · 原站直链</span></figcaption></figure>
 
学生在线更新到200轮后，文中 HPSv3 一步由0.23→12.16，二步15.27、四步15.19；最终对齐教师15.66（该图的10步教师/训练轨迹，绝不可与 Table 1 的20步结果直接混合）。这提供的是**生成式 critic 自身成为少步模型**的证据，而非对原本四步或6/8步视频模型再训练的实测。

**最小实验卡**：以同一公开 velocity model 和固定噪声为起点，先取24个提示词×3个固定 timestep 位置×2个对称扰动 seed。对每对分别执行真实 ODE 后缀和1/2步 flow-map 后缀，记录 raw reward 差方向、可比较对/平局、符号一致率、差的绝对误差及每个调用开销。独立结构/语义/画质 guardrail。只有相对真实后缀的方向在各关键噪声段一致、置信区间与成本支持替换，再开展同预算训练比较。视频迁移应重新验证时空一致性和 critic 成本。

## 02 / T2I-OPSD：把反思吸收到参数，不让反思教师与学生共同漂移

**Learning from Reflection: On-Policy Self-Distillation for Text-to-Image Generation**

2026-12-30 · Jiayang Sun, Huaibo Huang, Pin Wang, Zhe Jing, Ran He · 中科院自动化所 / 国科大 / 中央民族大学 · [原文](https://arxiv.org/abs/2612.47972) · [全文](https://arxiv.org/html/2612.47972v1)（依赖已经具备反思编辑能力的 AlphaGRPO 初始化；新增代码和权重未核实发布）

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47972v1/pipeline.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47972v1/pipeline.png" width="1602" height="798" alt="生成图和文本反思只进入教师，学生始终只接收 prompt" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 生成图和文本反思只进入教师，学生始终只接收 prompt</strong><span>Sun et al. · 作者原图 · 原站直链 · <a href="https://arxiv.org/abs/2612.47972">论文</a> · 原站直链</span></figcaption></figure>

容易忽视的区别：学生先完整生成 endpoint，现对这张结果重新用独立噪声前向加噪，**不是缓存真实反向 rollout 中间状态**。教师收到生成图和文字反思，冻结 anchor 只看原 prompt，学生对共享 noisy latent 学速度。

<div class="rr-math">
\[
x_t=(1-t)\hat x_0+t\epsilon,\qquad
v_{\rm target}=v_{\rm anc}+\beta(v_{\rm tea}-v_{\rm anc}),\quad \beta=0.7
\]
\[
\mathcal L=\mathbb E\left[
\frac{\|x_\theta-x_{\rm target}\|_2^2}
     {\operatorname{sg}[\operatorname{mean}|x_\theta-x_{\rm target}|]}
\right],\qquad x_\theta=x_t-t v_\theta .
\]
</div>

目标 endpoint 及归一化分母 stop-grad。不是普通 velocity MSE，也不是对 teacher 修正后的图直接 SFT。论文形式的残差除以 detached mean absolute error，实际实现必须另核零残差稳定项。

<div class="rr-chart"><h3>GenEval 总分 ↑（同 BAGEL 家族，原文 Table 1）</h3><div class="rr-simplebars"><div><span>BAGEL</span><i style="--w:76.770%"></i><b>76.77</b></div><div><span>AlphaGRPO</span><i style="--w:77.170%"></i><b>77.17</b></div><div><span>AlphaGRPO + SRR</span><i style="--w:79.590%"></i><b>79.59</b></div><div><span>Self-SpectraReward</span><i style="--w:84.300%"></i><b>84.3</b></div><div><span>T2I-OPSD</span><i style="--w:85.040%"></i><b>85.04</b></div></div><p class="rr-note">50步部署配置；+SRR 为额外一轮反思修正 · 0–100 零基准</p></div>
 
| BAGEL 家族 | TIIF 短 ↑ | TIIF 长 ↑ | DPG ↑ | GenEval ↑ | WISE ↑ |
|---|---:|---:|---:|---:|---:|
| 初始 BAGEL | 74.66 | 75.42 | 84.93 | 76.77 | .38 |
| AlphaGRPO | 76.96 | 78.19 | 86.05 | 77.17 | .39 |
| Self-SpectraReward | 80.71 | 80.91 | 87.55 | 84.30 | .39 |
| T2I-OPSD | **83.35** | **83.28** | **88.77** | **85.04** | **.41** |

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.47972v1/visual.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.47972v1/visual.png" width="1546" height="808" alt="同一生成家族的计数、空间关系与属性绑定对照" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · 同一生成家族的计数、空间关系与属性绑定对照</strong><span>Sun et al. · 作者原图 · 原站直链 · <a href="https://arxiv.org/abs/2612.47972">论文</a> · 原站直链</span></figcaption></figure>

### 最有价值的消融：教师冻结并不等于目标冻结

- 0/0.999/1 三种 EMA（实时、慢、固定教师）训练趋势接近。即使教师参数固定，学生生成图、反思、待监督状态仍会改变，教师相对修正优势会消失。
- 固定初始学生生成图与第200步生成图，分别让各教师 checkpoint 进行修正，图7(b) 所示：早期输入通常得到正向修正；后期输入则出现负向平均 ImageReward 变化。故不是简单的教师参数退化。
- 只给生成图而不给反思的条件消融出现训练崩塌，梯度约高5倍；只给反思稳定但效果更低；随机打乱图或反思也退化。
- 论文 Appendix F.1 在8 H20上计时：OPSD 14.40 h vs Self-SpectraReward 58.27 h（115.20 vs466.16 GPU·h），原配置端到端训练时间减少75.3%；不是所有算法同更新/同采样预算。

主实验使用8 A100、LoRA r32/alpha64、200 updates，40步/512px rollout，每图24个重新加噪的训练时间点，部署50步/1024px。另有 SANA/Reflect-DiT 补充实验。既没有新世界知识注入，也没有证明对原生四步模型的适配。

**最小实验卡**：选择24条公开复杂组合指令×2固定种子，保留早期/后期学生图，以相同修正 seed 做完整配对。比较正确反思、打乱反思、图像-only、图+反思+冻结锚点四组。先记录实际修正的新增正确项/引入错误、独立偏好与梯度尺度（如训练得到授权）。需要有明确的反思能力先验；在候选四步模型上用真实服务 grid 再试，不直接复制40步的 t 采样。

## 03 / FlowMentor：一个生成式 Critic 同时给 reward 和去噪方向

**FlowMentor: A Generative Critic for RL and On-Policy Distillation in Text-to-Image Generation**

2026-12-30 · Zeeshan Khan, Xin Yu, Shizhe Chen, Cordelia Schmid · Inria / ENS / CNRS / PSL · [原文](https://arxiv.org/abs/2612.48368) · [项目](https://zeeshank95.github.io/flowmentor/) · [作者仓库](https://github.com/zeeshank95/FlowMentor)（当前只有 README，代码标记 coming soon，非已开源训练包）

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.48368v1/Fig_mentor_and_method.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.48368v1/Fig_mentor_and_method.png" width="860" height="267" alt="潜空间 Critic 的三项训练目标与 RL+OPD 流程" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 潜空间 Critic 的三项训练目标与 RL+OPD 流程</strong><span>Khan et al. · 作者原图 · CC BY 4.0 · <a href="https://arxiv.org/abs/2612.48368">论文</a> · 原站直链</span></figcaption></figure>
 
同一个生成 backbone 上加入 critic token 和评分头，BCE 回归软组合标签，RankNet 风格排序，flow matching 只拟合正确配对。使用 GPT-Image 1.5/2.5 高质量生成图，同一图构造数量、属性与空间关系不匹配的负文本。Qwen3-VL-32B 过滤约25–30%未达约束的初始生成；这并非人体结构或文字字形定向标签。

<div class="rr-chart"><h3>Mentor 训练集规模（按论文设置）</h3><div class="rr-simplebars"><div><span>GE-1 图像</span><i style="--w:47.500%"></i><b>7600</b></div><div><span>GE-2 图像（累计）</span><i style="--w:98.125%"></i><b>15700</b></div></div><p class="rr-note">§IV-A：GE-1 另含107K负 prompts；GE-2累计261K；柱图只画图像数量 · 0–16000 零基准</p></div>
 
<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.48368v1/Fig_two_signals.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.48368v1/Fig_two_signals.png" width="660" height="341" alt="逐步奖励和起始状态门控蒸馏" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 逐步奖励和起始状态门控蒸馏</strong><span>Khan et al. · 作者原图 · CC BY 4.0 · <a href="https://arxiv.org/abs/2612.48368">论文</a> · 原站直链</span></figcaption></figure>

rollout 使用10步、22候选、三个连续随机转移的窗口，策略不使用 CFG。早期状态先 ODE look-ahead 到可可靠评分的噪声段，之后直接评价 latent。每个目标状态在组内单独标准化；只有**起始状态**对齐分数≥0.95时，允许从带 CFG（4.5）的教师学习，避免错误组合被继续复制。RL/OPD 共享 rollout，不是无额外 forward。

<div class="rr-math">
\[
\hat A_{j+1}^{(i)}=\frac{\tilde r_{j+1}^{(i)}-\bar r_{j+1}}{s_{j+1}+\varepsilon},
\quad g_j=\mathbf 1[\tilde r_j\ge0.95],\quad
\mathcal L=\mathcal L_{\rm GRPO}+\beta\,\mathbb E\left[
g_j\,\frac{\|\mu_\theta-\mu_\phi^{\rm cfg}\|^2}{2\sigma_j^2}
\right].
\]
</div>

<div class="rr-chart"><h3>GenEval-2 组合对齐 ↑（GE-1 训练，SD3.5-M）</h3><div class="rr-simplebars"><div><span>Base</span><i style="--w:45.250%"></i><b>18.1</b></div><div><span>GRPO-Fast</span><i style="--w:56.750%"></i><b>22.7</b></div><div><span>DiffusionNFT 1R</span><i style="--w:41.500%"></i><b>16.6</b></div><div><span>Flow-OPD</span><i style="--w:57.750%"></i><b>23.1</b></div><div><span>DiffusionNFT 5R</span><i style="--w:69.500%"></i><b>27.8</b></div><div><span>FlowMentor</span><i style="--w:81.000%"></i><b>32.4</b></div></div><p class="rr-note">Table I；复杂组合零样本迁移，40步 eval（未使用 CFG 的策略）；非四步 · 0–40 零基准</p></div>
 
| GE-1 训练，SD3.5-M | GenEval-1 Comp ↑ | HPSv3 ↑ | GE-2 Comp ↑ | HPSv3 ↑ | policy GPU·h ↓ |
|---|---:|---:|---:|---:|---:|
| Base | 76.0 | 7.84 | 18.1 | 6.66 | — |
| Flow-GRPO-Fast | 94.1 | 6.34 | 22.7 | 4.45 | 100 |
| DiffusionNFT 1R | 94.0 | 6.31 | 16.6 | 3.90 | 100 |
| Flow-OPD 4 teachers | 92.7 | 10.74 | 23.1 | 8.69 | 4600 |
| DiffusionNFT 5R | 94.6 | 9.92 | 27.8 | 8.51 | 1050 |
| FlowMentor | **94.9** | **11.43** | **32.4** | **9.65** | 98 |

98 H100 GPU·h 是 policy（另需9 H100 GPU·h Mentor 训练，数据生成成本未列）；部分基线用作者发布 checkpoint，不等于所有数据、硬件、训练预算相同。GE-2 专门训练加入更复杂 prompts，FLUX.1-dev 到64.5，不能与上述仅 GE-1 训练的32.4混用。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.48368v1/Fig_qualitative.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.48368v1/Fig_qualitative.png" width="962" height="653" alt="GE-1训练后复杂组合的定性对比" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 4 · GE-1训练后复杂组合的定性对比</strong><span>Khan et al. · 作者原图 · CC BY 4.0 · <a href="https://arxiv.org/abs/2612.48368">论文</a> · 原站直链</span></figcaption></figure>
 
| Table VIII · 固定 RL，1000 updates | GenEval-1 Comp ↑ | HPSv3 ↑ |
|---|---:|---:|
| 仅 RL | 91.9 | 8.47 |
| 引导 Base teacher，无门控 | 87.9 | 10.10 |
| Mentor teacher，无 CFG / 无门控 | 93.9 | 7.87 |
| Mentor + CFG，无门控 | 93.4 | **10.82** |
| Mentor + CFG + 门控 | **94.8** | 10.75 |

门控主要提升组合对齐；质量分从10.82略降至10.75，最终11.43还包含后续80个 refinement steps。这个区分很重要，不能把质量提升全部归因于门控。Critic 在同一图、不同文本上的排名精度，也不等同于同一 prompt、不同生成图的选择能力。

**最小实验卡**：固定64个同 prompt 候选组，分成数量、属性、空间、组合等四类（每类16）；训练前仅检查各时间点 latent 评分能否预测独立最终图标签与同组排序。对比只用图像终点 reward、latent dense reward、dense+OPD、dense+门控 OPD；固定初始化、rollout steps、候选数、评测 grid，同步记录 critic 教师 forward、decode 和 GPU 时间。避免用 critic 本身为唯一 evaluator；门控失败/全拒绝组单独统计。仅在相同预算下提升联合语义正确和画质且保留多样性，才进入少步或视频实验。

## 今天的共同结论

| 关键问题 | FMPI | T2I-OPSD | FlowMentor |
|---|---|---|---|
| 教师/critic 的实际职责 | 预测当前策略端点以估计逐步信用 | 反思后给显式 velocity 修正 | latent 对齐评分及生成教师 |
| 状态来源 | 实际 SDE 转移及对称扰动 | 学生终点重新加噪 | 实际 rollout 状态/ODE look-ahead |
| 主要警惕 | 端点 proxy 差与真实后缀不一致 | 图/反思失效导致 co-drift | 可靠时间窗和 critic gate 偏差 |
| 少步证据 | 1/2/4 步 flow-map 学生 | 50步部署主实验 | 40步评测主实验 |

三项都可给少步训练设计带来启发，然而没有同骨干、同推理步数、同成本的 ART 对打，更不能据此断言优于6/8步视频 ART。先验证 credit / correction 的质量，再决定值得付出的新增训练计算量。