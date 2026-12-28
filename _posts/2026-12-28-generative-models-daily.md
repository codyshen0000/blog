---
layout: research_classic
title: "生成模型日报 12.28 · 四步免反传强化、短轨迹蒸馏与 ART 新验证"
date: 2026-12-28 08:00:00 +0800
categories: [每日论文精选]
tags: [DiT, 视频生成, 少步蒸馏, 强化学习, DMD2, ART, VLM Judge]
paper_keywords: ["FlowDice 2612.38514", "AXEL Short-Rollout Distillation SRD 2612.41284", "DiffusionART ART PR #1106 verl-omni"]
research_topics: [视频生成, 少步蒸馏, 强化学习, DiT, VLM Judge]
description: "四步 SD3.5 的前向参数搜索，AXEL 全局低秩补偿与短 rollout 蒸馏，ART 公开 PR 的 96 条新验证。"
research_date: "2026-12-28"
cover_figure:
  url: "https://arxiv.org/html/2612.38514v1/teaser_comparison.svg"
  number: "Fig. 1"
  label: "参数扰动、终点奖励与免反传更新"
  author: "Ruoyu Wang et al."
  paper: "https://arxiv.org/abs/2612.38514"
  license: "CC BY 4.0"
---

> **本期判断**：FlowDice 最值得精读，特别是四步模型上显存、Reward 调用和外部质量的三项权衡。AXEL 的短轨迹 teacher supervision 与注意力加速同样值得借鉴。ART 新公开验证有价值，但不能以奖励改善代替独立质量评估。

| 优先级 | 工作 | 最强证据 | 判断 |
|---|---|---|---|
| A | FlowDice | 四步 SD3.5：98.7 vs 224 H200 GPU·h；训练奖励接近 | 先测 Reward 调用成本与独立指标 |
| A | AXEL + SRD | 同为 3 NFE，1.3B 2.01→0.72 s；中间蒸馏阶段总分 81.77→82.98 | 短 rollout 状态对齐优先于直接更换结构 |
| 更新 | ART PR #1106 | 96 条未见训练行，93 条 combined 上升 | 收益主要来自 HPSv3；非新分布或新训练 |

## 01 / FlowDice：不用生成器反传，能否做四步 RL 对齐？

**Rolling the Dice in Parameter Space: Backpropagation-Free Alignment of Flow Models**

2026-12-23 · Ruoyu Wang, Hao Zhong et al. · Westlake University / Zhejiang University · [原文](https://arxiv.org/abs/2612.38514) · [代码（Apache-2.0）](https://github.com/Westlake-AGI-Lab/FlowDice)

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.38514v1/teaser_comparison.svg" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.38514v1/teaser_comparison.svg" alt="参数扰动与基于轨迹梯度、速度回归的方法对比" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 参数扰动与基于轨迹梯度、速度回归的方法对比</strong><span>Wang et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.38514">论文</a> · CC BY 4.0</span></figcaption></figure>

### 核心：不是在随机种子间选图，而是在权重空间试探

冻结预训练权重的主奇异子空间，用低维参数调整原有模态强度和混合关系。固定 prompt 与初始噪声，对正反两个方向各跑完整四步；终点 Reward 的差决定权重更新方向。两个候选的轨迹仍可不同，无需保存生成器的完整反传图。

<div class="rr-math">
\[
\theta_k^\pm=\theta\pm\sigma S\epsilon_k,\qquad
q=\sum_k\omega_k\epsilon_k,\qquad
\Delta\theta^{(0)}=\rho S\,q/\operatorname{RMS}(q).
\]
</div>

其中正交探针产生配对 fitness 差（不是直接把单一原始 Reward 相减）；S 按各张量对速度的敏感度做校准。局部更新检查固定状态上的 velocity drift，跨 worker 同步后再在新 prompt 上做线搜索，可拒绝所有更新。详见 Eq. 6–12。

<div class="rr-flow"><div class="rr-flow-row"><div>冻结 SVD 基底<br>按张量校准</div><span class="rr-flow-arrow">→</span><div>±32 探针<br>共享噪声</div><span class="rr-flow-arrow">→</span><div>完整 rollout<br>配对 Reward</div><span class="rr-flow-arrow">→</span><div>Drift gate<br>同步 / line search</div></div><p class="rr-note">据原文 Algorithm 1 重绘；示意流程，不是新增实验。</p></div>

### 四步模型：GPU 时间下降，但评分图片反而增加

<figure class="rr-chart"><figcaption>四步 SD3.5-Medium 训练成本（H200 GPU·h，低为好）</figcaption><div class="rr-simplebars"><div><span>RTDMD</span><i style="--w:93.33%"></i><b>224.0</b></div><div><span>MeanFlowNFT</span><i style="--w:62.63%"></i><b>150.3</b></div><div><span>FlowDice</span><i style="--w:41.13%"></i><b>98.7</b></div></div><p class="rr-note">Table 1(b)，不含评估时间；MeanFlowNFT 采用不同冷启动。Combined 由三个训练 Reward 构成。</p></figure>

| 4-step / DrawBench | H200 GPU·h ↓ | Combined ↑ | HPSv3++ ↑ | ImageReward ↑ |
|---|---:|---:|---:|---:|
| AC-DMD cold start | 0 | 1.4431 | 9.106 | 0.992 |
| RTDMD | 224 | 1.5034 | 10.769 | 1.302 |
| MeanFlowNFT | 150.3 | 1.5054 | 10.968 | 1.374 |
| FlowDice | 98.7 | 1.5074 | 11.108 | 1.301 |

Table 1(b)，200 prompts × 4 seeds，512²，四步 Euler。Combined = HPSv2.1 + PickScore/26 + CLIP/100。HPSv3++、ImageReward 是未用于训练/线搜索的指标；FlowDice 并非每项最好，且未给出跨重复训练的置信区间。

<figure class="rr-chart"><figcaption>DiT 峰值显存（32 images/GPU，GiB）</figcaption><div class="rr-simplebars"><div><span>RTDMD（三 DiT）</span><i style="--w:89.96%"></i><b>21.59</b></div><div><span>Checkpoint LoRA</span><i style="--w:49.79%"></i><b>11.95</b></div><div><span>FlowDice</span><i style="--w:28.33%"></i><b>6.80</b></div></div><p class="rr-note">原文 Fig. 5(c) 数据重绘，512² BF16，含 FlowDice 的 286 个常驻 SVD buffer；仅 DiT，不是全训练系统显存。</p></figure>

[原文 Fig. 5（计算与收敛曲线）](https://arxiv.org/html/2612.38514v1#S5.F5) · [原文 Fig. 6（四步匹配种子样例）](https://arxiv.org/html/2612.38514v1#S5.F6)

| 成本项 | RTDMD | FlowDice |
|---|---:|---:|
| 已评分图片 | 1.15M | 6.30M |
| GPU·h | 224 | 98.7 |

每个 worker 每轮 32 方向 × 64 prompts × 2 = 4,096 张待评分图，另有同步线搜索。若在已计入原论文的训练成本**之外**，每张额外评分图还要增加相同独立 GPU 成本，则仅在假定无重叠、同价、吞吐不变时：

<div class="rr-math">
\[
c_{\mathrm{break-even}}=
\frac{(224-98.7)\times3600}{6.30\mathrm{M}-1.15\mathrm{M}}
=0.0876\ \mathrm{GPU\!\cdot s/image}.
\]
</div>

约 87.6 GPU·ms/image。这是成本敏感性推算，不是论文测得的 judge 时延，也不是实际端到端成本。

### Reward hacking：搜索空间就是重要变量

| Table 2(c)，约 150 GPU·h 对照 | 训练 Combined ↑ | 未参与训练 HPSv3++ ↑ | DeQA ↑ |
|---|---:|---:|---:|
| AC-DMD 原始（0 h） | 1.4431 | 9.106 | 4.158 |
| Calibrated bias-only | **1.5206** | 8.208 | 3.511 |
| Full spectral FlowDice | 1.5096 | **11.051** | **4.263** |

最高训练奖励的 bias-only 反而损害两个外部指标；多个配置差异并存，不能将结果全部归因于单一正则。论文单次训练的 prompt 半批 vote cosine 也从 0.1741 降到约 0.01–0.02，说明探针方向容易受数据影响。

### 最小可复现实验卡

| 项目 | 设计 |
|---|---|
| 测试集 | 独立 64 prompts，分文字 / 属性绑定 / 多主体 / 一般质量各 16；每条固定 4 seeds |
| 对照 | 共同 cold start；常规 RL 更新 vs bias-only 探针 vs spectral 探针；先做一次小规模更新再决定训练 |
| 固定 | 同初始噪声、4-step scheduler、分辨率、Reward、评估预算；单独记录训练时长、图像评分数、显存 |
| 验收 | 独立测试的逐项指标与配对差；无明确退化且算力优势仍成立；若图像评分瓶颈抹平收益则不继续 |
| 开源边界 | SD3.5 trainer/eval 有公开代码；README 明确未附模型权重、训练后 adapter 或训练 prompts；FLUX.3 实验仅见论文 |

四步该结果来自蒸馏 SD3.5；论文 FLUX.3 20-step/16-step 是另一组实验，不可当成四步 FLUX.2 或 ART 已验证。

## 02 / AXEL：轴向传播 + 全局补偿，少步蒸馏前先修轨迹

**AXEL: Axial Attention with Centered Linear Compensation for Efficient Video Diffusion**

2026-12-24 · Junbo Niu et al. · PKU / HKUST / Tencent Hunyuan · [原文](https://arxiv.org/abs/2612.41284)

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41284v1/axial-softmax.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41284v1/axial-softmax.png" alt="WHT 三轴 softmax 与 centered linear 补偿" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · WHT 三轴 softmax 与 centered linear 补偿</strong><span>Niu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41284">论文</a> · CC BY 4.0</span></figcaption></figure>

### 为什么仅做轴向 attention 还不够？

三轴共享原 Q、K，依次传递 V，让全空间 token 经三条轴相互通信；但单对 token 的有效系数仍是三轴系数的乘积。全局分支以 K 中心化构造低秩校正，利用 dense 与轴向 attention 均行归一化的性质。

<div class="rr-math">
\[
K_c=K-\bar k,\quad L=Q(K_c^\top V_0),\quad
QK_c^\top\mathbf1=0,\quad O=V_T+r\odot\operatorname{RMSNorm}_{head}(L).
\]
</div>

低秩矩阵在 RMSNorm 前 rank ≤ head dimension；常量 V 的补偿为零。复杂度 O(Nd(W+H+T+d))，N=THW；各轴同时变长时不是严格线性。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41284v1/fig1-qualitative-latency.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41284v1/fig1-qualitative-latency.png" alt="分辨率外推的帧对照与三步 denoising 延时" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 分辨率外推的帧对照与三步 denoising 延时</strong><span>Niu et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41284">论文</a> · CC BY 4.0</span></figcaption></figure>

| 同 3 NFE、CFG-free | Dense DMD (s) | AXEL (s) | 加速 | VBench Total：DMD → AXEL |
|---|---:|---:|---:|---:|
| Wan 2.1 1.3B | 2.01 | 0.72 | 2.79× | 82.59 → 82.98 |
| Wan 2.2 5B | 3.78 | 1.70 | 2.22× | 83.20 → 83.63 |
| Wan 2.1 14B | 11.9 | 4.98 | 2.39× | 82.54 → 83.26 |

Table 1：单 H800 denoising 时间（不是完整视频输出时间）。5B spatial relationship 76.80→74.50，平均总分不能覆盖该退化。标题 92× 比较原 50-step、100 NFE 与 3 NFE，并非同 NFE 的提升。

### SRD：低成本的局部 on-policy velocity 对齐

<div class="rr-flow"><div class="rr-flow-row"><div>GT latent + noise<br>随机 t</div><span class="rr-flow-arrow">→</span><div>student<br>1–3 步 no-grad</div><span class="rr-flow-arrow">→</span><div>teacher velocity<br>随机前驱 + 终点</div><span class="rr-flow-arrow">→</span><div>局部 MSE<br>再 DMD2</div></div><p class="rr-note">原文 Fig. 3 / Algorithm 2 机制重绘。使用原 50-step 网格，首步移到去噪方向最近网格；不反传整个 rollout。</p></div>

<div class="rr-math">
\[
\mathcal L_{\mathrm{SRD}}=\tfrac12\mathbb E
\sum_{j\in\{p,i+K\}}\left\|v_\theta(z_j^s,t_j,c)-
\operatorname{sg}\left[v_{\mathrm{teacher}}(z_j^s,t_j,c)\right]\right\|_2^2 .
\]
</div>

教师在短 rollout 的随机前驱和终点分别给速度监督。开始状态来自 data-noise 而非纯噪声的完整四步；既非最终 clean latent MSE，也不是贯穿轨迹反传。论文先用 48 samples 拟合 gate，SFT 4096 steps / SRD 2048 / DMD2 4096，32 H800；DMD2 另有 fake-score 更新。

<figure class="rr-chart"><figcaption>中间训练阶段消融：最终三步模型 VBench Semantic（%）</figcaption><div class="rr-simplebars"><div><span>无中间阶段</span><i style="--w:69.75%"></i><b>69.75</b></div><div><span>继续 SFT</span><i style="--w:70.67%"></i><b>70.67</b></div><div><span>ODE 蒸馏</span><i style="--w:71.62%"></i><b>71.62</b></div><div><span>Consistency</span><i style="--w:69.13%"></i><b>69.13</b></div><div><span>SRD</span><i style="--w:72.61%"></i><b>72.61</b></div></div><p class="rr-note">Fig. 8，Wan 2.1 1.3B；上述引入中间阶段的实验为 2K steps，0-step 对照除外，未对齐总 FLOPs。</p></figure>

| 中间阶段 | Total ↑ | Quality ↑ | Semantic ↑ |
|---|---:|---:|---:|
| 无 | 81.77 | 84.77 | 69.75 |
| 继续 SFT | 81.78 | 84.56 | 70.67 |
| ODE | 82.08 | 84.70 | 71.62 |
| Consistency | 81.02 | 83.99 | 69.13 |
| SRD | **82.98** | **85.58** | **72.61** |

### 最小实验卡：先区分结构改动与训练初始化

| 项目 | 实验 |
|---|---|
| CPU 数值检查 | 固定 Q/K/V，小尺寸矩阵检查 Kc 列均值、隐式补偿行和、常量 V 不变量；FP32 与部署精度分别测 |
| 训练对照 | 固定初始化和最终 DMD2 pipeline；持续 SFT / 局部 rollout velocity / 全轨迹 OPD；同时以 teacher forward 数量与总 GPU·h 对齐 |
| 测试集 | 60 条固定 prompt/seed，短/长序列 × 单/多主体与位置关系；同分辨率及外推各自报告 |
| 验收 | 逐步 velocity error、独立语义/身份/空间指标和实测完整推理耗时；不能仅以 VBench Total 或 denoising 延时判定 |
| 开源边界 | 论文提供伪代码、训练设置与 kernel 描述；可运行模型权重和仓库尚未核实 |

## 03 / ART 公开进展：96 条样本，提升仍集中在视频奖励

[verl-omni PR #1106](https://github.com/verl-project/verl-omni/pull/1106) · [12-26 作者新增结果](https://github.com/verl-project/verl-omni/pull/1106#issuecomment-8089169585) · [原始逐样本 CSV](https://github.com/KeWang0622/verl-omni/blob/96d347d360cacacc8d3ca1f33bfd3597fbc5676e/heldout96_scores.csv)

不是新训练：同一个 step-30 LTX-2.3 checkpoint 与 base 比较，另测作者重建训练采样顺序后挑选的 96 条未见行。每 prompt 单次采样，来自同一 VGGSound 文件；不代表新的数据分布。

<figure class="rr-chart"><figcaption>96 条配对样本中分数上升的数量（个）</figcaption><div class="rr-simplebars"><div><span>Combined</span><i style="--w:96.88%"></i><b>93</b></div><div><span>VideoAlign</span><i style="--w:77.08%"></i><b>74</b></div><div><span>HPSv3</span><i style="--w:95.83%"></i><b>92</b></div><div><span>AudioBox</span><i style="--w:62.50%"></i><b>60</b></div><div><span>CLAP</span><i style="--w:67.71%"></i><b>65</b></div><div><span>desync score</span><i style="--w:36.46%"></i><b>35</b></div></div><p class="rr-note">逐样本 CSV 复算，分母统一为 96。分数上升不等于人类偏好；完整互斥分布见下表。</p></figure>

| 指标 | base | step 30 | 上升 | 相同 | 下降 |
|---|---:|---:|---:|---:|---:|
| Combined | 10.328 | 13.547 | 93 | 0 | 3 |
| VideoAlign | 1.289 | 1.570 | 74 | 0 | 22 |
| HPSv3 | 7.210 | 10.094 | 92 | 0 | 4 |
| AudioBox | .355 | .365 | 60 | 0 | 36 |
| CLAP | .712 | .742 | 65 | 0 | 31 |
| desync score | .762 | .776 | 35 | 27 | 34 |

HPSv3 +2.884 占 combined 平均增量 +3.219 的约 89.6%；在 93 个 combined 改善的样本里，67 个至少一项音频相关分数下降。作者报告 paired bootstrap：combined +2.810…+3.634；desync −.031…+.060。不能从分数断定听觉质量；也没有同 recipe 的 OmniNFT 重复训练基线。12-28 核查暂无 step-150 公开结果。

### 四步迁移前的一个配置检查

公开参考实现 [trainer](https://github.com/verl-project/verl-omni/blob/785d9a1c799a9555d7eaf5aa2c8f53aa344b3d0a/verl_omni/trainer/diffusion/diffusion_algos.py#L2738-L2759) 与 [CPU test](https://github.com/verl-project/verl-omni/blob/785d9a1c799a9555d7eaf5aa2c8f53aa344b3d0a/tests/trainer/diffusion/test_diffusionart_on_cpu.py#L644-L666) 明确限制 ART-Flash 的 high_noise 模式。以下为代码规则推导，不是实验：

| 四步 ODE actor 配置 | eligible | 更新位置 |
|---|---:|---|
| 默认排除最后，configured 100% | 3 | 3 |
| 默认排除最后，configured 50% | 3 | 1 |
| 默认排除最后，Flash | 3 | 拒绝 |
| 不排除，configured 50% | 4 | 每行 2 |
| 不排除，Flash | 4 | 共享 2 |

各模式仍完整 rollout，Flash 只改变 actor 更新位置；关闭排除后最后位置也可能被选中。复现先打印真实位置、sigma/next-sigma、有效样本数；空 bucket 的 mask rate = 0 只是未观察，不是无违规。若比较共享采样与逐行采样，应统一 eligible grid、采样数及固定 checkpoint；再做独立质量/成本评估。不能直接由视频训练推断四步静态图像收益。

---

**阅读顺序**：FlowDice Table 1/2 → AXEL Eq. 6–11 / Fig. 8 → ART 96 行 CSV。本期图表为原论文数据重绘或明确标注的原作者图片，实验卡是待验证方案。
