---
layout: post
title: "生成模型研究精选 · 2026-12-24"
date: 2026-12-24 15:40:00 +0800
categories: [每日论文精选]
tags: [DiT, 图像编辑, 少步蒸馏, 视频生成]
description: "显式空间对应、频域轨迹蒸馏与视频主体重现：三项值得细读的生成模型研究。"
---

本期精选三项工作，关注明确的空间对应、少步模型的质量与推理成本，以及视频中主体离开画面后的连续性。以下实验数字均来自论文作者报告，尚未独立复现；不把未发布的代码或权重视为可运行资源。

## 01 · PointEdit：用显式点对应代替模糊的空间描述

**PointEdit: Precise and Intuitive Image Editing with Sparse Control Points**  
Adobe Research / UC Santa Cruz · [论文](https://arxiv.org/abs/2612.35856) · [项目页](https://wyhlovecpp.github.io/PointEdit-Project-Page/)

### 核心机制

在已有 FLUX.2 Klein DiT 的条件序列中加入稀疏点 Token。源点和目标点各自携带实际图像空间位置，并共享对应编号。文本决定编辑类型，掩码可以限定作用范围，点对负责几何约束。与将坐标直接写进自然语言相比，这种表示把对应关系明确传递给模型。

### 关键证据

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

延迟降低约 18.4%，吞吐对应约 1.225 倍。论文的 3.27 effective NFE 表示相对于完整网络的 block 计算量，而不是 3.27 次实际网络调用。计时仅为 DiT 路径，不能视为端到端加速。作者尚未公开代码。

**值得借鉴：** 对正交 Haar 变换，等权频带 MSE 的和等于空间 MSE。真正需要验证的是参数化及区间建模，而非简单换一种损失表示。从相同的少步 checkpoint 出发，对比空间线性速度头、频带速度头及频带+缓存三种设置，固定采样条件与训练预算，分别查看细节、文字正确率、结构与成本。

## 03 · ReentryMem：主体重现与事件顺序

**Out of View, Still in Motion / ReentryMem**  
[论文](https://arxiv.org/abs/2612.37707) · [推理代码](https://github.com/LynnReal-AI/ReentryMem) · [模型卡](https://huggingface.co/larry077/ReentryMem)

最有参考价值的是同一个 Wan2.2 checkpoint 的采样对照（论文第 5.1 节）：localized sampling 将时间一致性指标 TCM 从 .9231 提升至 .9318，主体一致性 .8380 到 .8378，但主体至少重现五帧的比例从 99.2% 降至 97.2%。推理代码已经公开，模型卡记录单主体 checkpoint；未独立下载验证权重或运行。原实验使用 50 步，不能外推到四步视频模型。

**值得借鉴：** 主体出现、主体是谁、动作是否按顺序发生，必须独立评价。对称时滞相似度即使保持不变，也不能证明动作方向正确。用同一场景、同一主体构造正常返回、静止、动作倒序以及主体未返回的测试，比单一连续性分数更能定位失败原因。

---

本期优先建议阅读 PointEdit 的对应编号消融与 CacheFlow 的同框架缓存对照。前者适合定位多参考空间绑定问题，后者适合在独立少步蒸馏实验中验证计算与质量权衡。ReentryMem 的评价设计则值得作为长视频一致性实验的补充。
