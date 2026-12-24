---
layout: research_editorial
title: "生成模型研究精选 · 2026-12-24"
date: 2026-12-24 15:40:00 +0800
categories: [每日论文精选]
tags: [DiT, 图像编辑, 少步蒸馏, 视频生成, 强化学习]
description: "显式空间对应、参考强度、少步蒸馏、视频主体重现及 ART 工程观察。"
highlights: [{"label":"点对应 PCK@1%","value":"52.16 → 23.74%","detail":"PointEdit：只打乱配对编号，坐标保持不变。"},{"label":"DiT 延迟","value":"1.971 → 1.609 s","detail":"CacheFlow：同框架，无缓存 vs 加缓存。"},{"label":"多人 Multi-ID","value":"27.9 → 34.3","detail":"FaceRoute，无序匹配，不证明槽位正确。"}]
hero_chart: {"title":"CacheFlow · DiT 延迟 / 秒","max":2,"bars":[{"label":"无缓存","value":1.971,"display":"1.971 s"},{"label":"CacheFlow-Fast","value":1.609,"display":"1.609 s"}],"note":"相同 Qwen-Image-Edit 框架，越低越好；不是端到端时延。","source":"https://arxiv.org/abs/2612.38695"}
---

本期合并当天上午与下午的精选，关注明确的空间对应、少步模型的质量与推理成本，以及视频中主体离开画面后的连续性。以下实验数字均来自论文作者报告，尚未独立复现；不把未发布的代码或权重视为可运行资源。

## 01 · PointEdit：用显式点对应代替模糊的空间描述

**PointEdit: Precise and Intuitive Image Editing with Sparse Control Points**  
Adobe Research / UC Santa Cruz · [论文](https://arxiv.org/abs/2612.35856) · [项目页](https://wyhlovecpp.github.io/PointEdit-Project-Page/)

### 核心机制

在已有 FLUX.2 Klein DiT 的条件序列中加入稀疏点 Token。源点和目标点各自携带实际图像空间位置，并共享对应编号。文本决定编辑类型，掩码可以限定作用范围，点对负责几何约束。与将坐标直接写进自然语言相比，这种表示把对应关系明确传递给模型。

<div class="research-flow" aria-label="PointEdit 方法流程"><div><strong>源点 / 目标点</strong><small>坐标和配对 ID</small></div><span aria-hidden="true">→</span><div><strong>Point Token</strong><small>RoPE 位置编码</small></div><span aria-hidden="true">→</span><div><strong>DiT</strong><small>联合条件去噪</small></div><span aria-hidden="true">→</span><div><strong>评估</strong><small>目标对应与背景保护</small></div></div>

### 关键证据

<figure class="research-figure"><figcaption><strong>仅交换目标点编号的 PCK@1%（%，越高越好）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>正确配对</span><i style="--bar:52.16%"></i><b>52.16</b></div>
<div class="research-bar"><span>打乱编号</span><i style="--bar:23.74%"></i><b>23.74</b></div>
</div><p class="research-note">同一批 709 个带目标点的案例，只改变配对编号。</p></figure>

- 固定全部点坐标，仅循环打乱目标点编号，在 709 个带目标点的案例中，PCK@1% 从 52.16% 降至 23.74%。这是比单纯比较总体画质更直接的对应关系检验。
- 同一 FLUX.2 Klein 4B 模型，28 步至四步 Euler 的 PointEdit-Real PCK@1% 从 61.0% 到 63.7%，视觉质量评分从 8.53 到 8.48。几何指标持平或改善不代表全部画质指标也改善。
- 作者报告约 560 万训练样本、45K 更新；项目页仍将代码、权重和基准标为即将发布，训练数据计划保持私有。

**值得借鉴：** 对多参考编辑，先用固定种子构造三个对照：当前条件、显式人物槽位与参考角色对应、故意交换对应编号。记录每个槽位的正确性、全员正确率、背景保留和视觉质量，避免无序身份匹配掩盖错位。只有当显式条件的对照证明有价值后，再考虑学习额外控制 Token。

## 02 · CacheFlow：区间速度蒸馏与学习式特征缓存

**CacheFlow: Unifying Step Distillation and Feature Caching for Few-Step Generation**  
西安交通大学 / 京东 / 上海交通大学等 · [论文](https://arxiv.org/abs/2612.38695)

### 核心机制

Student 在区间起点一次网络预测，使用 Haar DWT 频带的基准速度及变化率表示区间内部的连续速度。在训练阶段逐步将中间状态从 Teacher 路径切换到 Student 路径。另训练轻量残差预测器，在部分步骤跳过 Transformer blocks；两者共同优化以适应缓存误差。

### 关键证据

Qwen-Image-Edit 的同框架对照（论文表 3）：

| 配置 | DiT 延迟 | GEdit-CN Overall |
|---|---:|---:|
| CacheFlow，不使用缓存 | 1.971 s | 6.73 |
| CacheFlow-Fast | 1.609 s | 6.72 |

<figure class="research-figure"><figcaption><strong>Qwen-Image-Edit · DiT 延迟（s）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>无缓存</span><i style="--bar:98.55%"></i><b>1.971</b></div>
<div class="research-bar"><span>CacheFlow-Fast</span><i style="--bar:80.45%"></i><b>1.609</b></div>
</div><p class="research-note">作者同框架对照，越低越好；不包含完整端到端延迟。</p></figure>

延迟降低约 18.4%，吞吐对应约 1.225 倍。论文的 3.27 effective NFE 表示相对于完整网络的 block 计算量，而不是 3.27 次实际网络调用。计时仅为 DiT 路径，不能视为端到端加速。作者尚未公开代码。

**值得借鉴：** 对正交 Haar 变换，等权频带 MSE 的和等于空间 MSE。真正需要验证的是参数化及区间建模，而非简单换一种损失表示。从相同的少步 checkpoint 出发，对比空间线性速度头、频带速度头及频带+缓存三种设置，固定采样条件与训练预算，分别查看细节、文字正确率、结构与成本。

## 03 · ReentryMem：主体重现与事件顺序

**Out of View, Still in Motion / ReentryMem**  
[论文](https://arxiv.org/abs/2612.37707) · [推理代码](https://github.com/LynnReal-AI/ReentryMem) · [模型卡](https://huggingface.co/larry077/ReentryMem)

最有参考价值的是同一个 Wan2.2 checkpoint 的采样对照（论文第 5.1 节）：localized sampling 将时间一致性指标 TCM 从 .9231 提升至 .9318，主体一致性 .8380 到 .8378，但主体至少重现五帧的比例从 99.2% 降至 97.2%。推理代码已经公开，模型卡记录单主体 checkpoint；未独立下载验证权重或运行。原实验使用 50 步，不能外推到四步视频模型。

**值得借鉴：** 主体出现、主体是谁、动作是否按顺序发生，必须独立评价。对称时滞相似度即使保持不变，也不能证明动作方向正确。用同一场景、同一主体构造正常返回、静止、动作倒序以及主体未返回的测试，比单一连续性分数更能定位失败原因。

## 04 · FaceRoute：参考强度与身份泛化的权衡

Meitu MT Lab · [论文](https://arxiv.org/abs/2612.30379)

通过修改输出 token 对参考图 token 的 attention logits 来比较整图或人脸区域的参考强度，模型无需额外训练。40 步 Klein Base 9B 的双人实验：

| 配置 | 未见照片 ID ↑ | 参考图 ID ↑ | 参考偏好指标 ↓ |
|---|---:|---:|---:|
| Base | .3465 | .4388 | .1044 |
| 整图 α=1.5 | .3766 | .4866 | .1236 |
| 整图 α=2.5 | .3979 | .5376 | .1658 |
| 人脸 α=1.5 | .3684 | .4789 | .1204 |
| 人脸 α=2.5 | .3907 | .5271 | .1608 |

<figure class="research-figure"><figcaption><strong>三至五人 · 无序 Multi-ID（作者评分）</strong></figcaption><div class="research-bars">
<div class="research-bar"><span>Base</span><i style="--bar:69.75%"></i><b>27.9</b></div>
<div class="research-bar"><span>增强整图参考</span><i style="--bar:85.75%"></i><b>34.3</b></div>
</div><p class="research-note">1,125 个案例，人数准确率 85.0% / 84.9%；无序匹配不证明正确槽位。</p></figure>

在参考图相似度匹配的比较范围内，没有复杂路由可靠地超过简单强度扫描（多重比较校正后）。这不等价于复杂方法一定无效，也不能把 embedding 偏好视为像素照抄证明。代码未公开，四步实验使用 Qwen LoRA 而非 Klein。

**启示：** 同时评估未输入的同身份照片、明确的身份槽位、姿态变化、人数及场景，测量强度–表现曲线，避免只用参考相似度奖励。

## 05 · 工程观察：DiffusionART 新训练记录

[verl-omni PR #1106](https://github.com/verl-project/verl-omni/pull/1106)

<figure class="research-figure"><figcaption><strong>PR #1106 · 公开前九次训练 Mean Reward</strong></figcaption><svg viewBox="0 0 600 300" role="img" aria-label="前九步训练Reward 2.50 3.97 3.14 2.61 4.57 4.99 5.54 6.56 5.10" xmlns="http://www.w3.org/2000/svg"><title>公开训练奖励记录</title><desc>不同 prompt，每个点为一次训练记录，不是固定验证集。</desc><line x1="52" x2="556" y1="250" y2="250" stroke="currentColor" opacity=".2"/><text x="42" y="254" text-anchor="end" fill="currentColor" font-size="12">0</text><line x1="52" x2="556" y1="198" y2="198" stroke="currentColor" opacity=".2"/><text x="42" y="202" text-anchor="end" fill="currentColor" font-size="12">2</text><line x1="52" x2="556" y1="146" y2="146" stroke="currentColor" opacity=".2"/><text x="42" y="150" text-anchor="end" fill="currentColor" font-size="12">4</text><line x1="52" x2="556" y1="94" y2="94" stroke="currentColor" opacity=".2"/><text x="42" y="98" text-anchor="end" fill="currentColor" font-size="12">6</text><line x1="52" x2="556" y1="42" y2="42" stroke="currentColor" opacity=".2"/><text x="42" y="46" text-anchor="end" fill="currentColor" font-size="12">8</text><polyline fill="none" stroke="#0071e3" stroke-width="3" points="52,185 115,146.78 178,168.36 241,182.14 304,131.18 367,120.25999999999999 430,105.96000000000001 493,79.44 556,117.4"/><circle cx="52" cy="185" r="4" fill="#0071e3"/><text x="52" y="167" font-size="12" fill="currentColor" text-anchor="middle">2.5</text><text x="52" y="273" font-size="12" fill="currentColor" text-anchor="middle">1</text><circle cx="115" cy="146.78" r="4" fill="#0071e3"/><text x="115" y="128.78" font-size="12" fill="currentColor" text-anchor="middle">3.97</text><text x="115" y="273" font-size="12" fill="currentColor" text-anchor="middle">2</text><circle cx="178" cy="168.36" r="4" fill="#0071e3"/><text x="178" y="150.36" font-size="12" fill="currentColor" text-anchor="middle">3.14</text><text x="178" y="273" font-size="12" fill="currentColor" text-anchor="middle">3</text><circle cx="241" cy="182.14" r="4" fill="#0071e3"/><text x="241" y="164.14" font-size="12" fill="currentColor" text-anchor="middle">2.61</text><text x="241" y="273" font-size="12" fill="currentColor" text-anchor="middle">4</text><circle cx="304" cy="131.18" r="4" fill="#0071e3"/><text x="304" y="113.17999999999999" font-size="12" fill="currentColor" text-anchor="middle">4.57</text><text x="304" y="273" font-size="12" fill="currentColor" text-anchor="middle">5</text><circle cx="367" cy="120.25999999999999" r="4" fill="#0071e3"/><text x="367" y="102.25999999999999" font-size="12" fill="currentColor" text-anchor="middle">4.99</text><text x="367" y="273" font-size="12" fill="currentColor" text-anchor="middle">6</text><circle cx="430" cy="105.96000000000001" r="4" fill="#0071e3"/><text x="430" y="87.96000000000001" font-size="12" fill="currentColor" text-anchor="middle">5.54</text><text x="430" y="273" font-size="12" fill="currentColor" text-anchor="middle">7</text><circle cx="493" cy="79.44" r="4" fill="#0071e3"/><text x="493" y="61.44" font-size="12" fill="currentColor" text-anchor="middle">6.56</text><text x="493" y="273" font-size="12" fill="currentColor" text-anchor="middle">8</text><circle cx="556" cy="117.4" r="4" fill="#0071e3"/><text x="556" y="99.4" font-size="12" fill="currentColor" text-anchor="middle">5.1</text><text x="556" y="273" font-size="12" fill="currentColor" text-anchor="middle">9</text></svg><p class="research-note">作者 12 月 23 日在公开 PR 中记录的不同 prompt 训练奖励；节点第9步被回收，不能据此声称稳定收敛或验证集提升。</p></figure>

新增 8 张 H200 的计划 30 步训练仅公开前 9 步。Commit cb3785c 修正 CFG scale 在浮点精度边界产生分支判定不一致的问题；PR 尚未合并，结果不能证明稳定收敛，也不是其他模型的 bug 证据。

**启示：** 固定评测集要与当前 rollout 的平均奖励分离；记录真实采样轨迹、guidance、mask 与恢复项的变化，避免仅凭训练奖励选择 checkpoint。

---

本期优先建议阅读 PointEdit 的对应编号消融与 CacheFlow 的同框架缓存对照。前者适合定位多参考空间绑定问题，后者适合在独立少步蒸馏实验中验证计算与质量权衡。ReentryMem 的评价设计则值得作为长视频一致性实验的补充。
