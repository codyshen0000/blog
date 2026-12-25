---
layout: research_classic
title: "生成模型研究 · 每日精选 12.25"
date: 2026-12-25 08:00:00 +0800
research_date: "2026-12-25"
categories: [每日论文精选]
tags: [FLUX.2, DiT, 图像编辑, 视频生成, VLM Judge]
description: "四步推理的真实加速余量、身份监督的尺度偏差，以及可定义的图像质量评估。"
cover_figure:
  url: "https://arxiv.org/html/2612.39266v1/teaser_v5.png"
  number: "Fig. 1"
  label: "延迟、编辑质量与保真度"
  author: "Aman Mussa et al."
  paper: "https://arxiv.org/abs/2612.39266"
  license: "remote"
---

今天精选三项工作。**最值得优先阅读的是 EditPace：它把四步蒸馏模型单独作为基线，而不是把 50 步模型的加速收益误认为四步模型仍可获得的收益。** CineRef 和 OASIS 则分别从生成器训练与评估器训练解释为什么单一分数不足以约束生成质量。

| 优先级 | 论文 | 值得借鉴 |
|---|---|---|
| P0 | EditPace | 同延迟对照、四步模型实际加速余量、缓存正确性 |
| P0 | CineRef | ID loss 的放大脸与复制捷径；GT 区域约束 |
| P1 | OASIS | Judge 的定义驱动监督、连续评分与未见维度泛化 |

## 01. EditPace：四步模型还有多少加速空间？

**Rethinking Inference Acceleration for Instruction-Based Image Editing: Disentangling Quality, Fidelity, and Computational Cost**

2026.12.23 · Aman Mussa, Yuan Gao, Jiawen Wu, Pengfei Zhang, Bo Xin, Madina Mansurova, Yanwei Fu · 复旦大学、武汉大学、C2Flow 等

[论文原文](https://arxiv.org/abs/2612.39266) · [全文与实验](https://arxiv.org/html/2612.39266v1) · [EditPace 代码](https://github.com/aman-mussa/EditPace)

推荐指数：★★★★★

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.39266v1/teaser_v5.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.39266v1/teaser_v5.png" alt="Fig. 1 · 同速度对照及保真度" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 同速度对照及保真度</strong><span>Aman Mussa 等 · 作者原图 · <a href="https://arxiv.org/abs/2612.39266">论文</a> · 原站直链</span></figcaption></figure>

### 核心评估协议

<div class="rr-math">\[
T\approx \frac{N_{\text{steps}}N_{\text{branches}}C_{\text{forward}}}{H}+T_{\text{other}}
\]</div>

<figure class="rr-flow"><div class="rr-flow-row"><div>原始模型<br>固定权重、种子</div><span class="rr-flow-arrow" aria-hidden="true">→</span><div>候选加速<br>测实际时延</div><span class="rr-flow-arrow" aria-hidden="true">→</span><div>匹配步数基线<br>再测时延</div><span class="rr-flow-arrow" aria-hidden="true">→</span><div>同图配对比较<br>质量 / 保真 / 时间</div></div><figcaption>评估流程示意，根据原文 §3.6；H 为硬件吞吐。</figcaption></figure>

**关键区别：**降步数、cache、减少 CFG 分支及 token 都应与实际耗时相近的普通采样比较。编译、量化改变执行成本，蒸馏更换权重。不能将这些因素的收益混为一谈。

### 真实四步 FLUX.2 Klein 9B 数据

<figure class="rr-chart"><figcaption>4-step distilled Klein 9B · 相对原四步模型速度（×）</figcaption><div class="rr-simplebars"><div><span>去掉一步</span><i style="--w:94.67%;"></i><b>1.42×</b></div><div><span>文本限制 128</span><i style="--w:80.67%;background:#d98245;"></i><b>1.21×</b></div><div><span>文本限制 256</span><i style="--w:78.67%;background:#d98245;"></i><b>1.18×</b></div><div><span>编译</span><i style="--w:78.67%;"></i><b>1.18×</b></div><div><span>FlashAttention</span><i style="--w:74.00%;"></i><b>1.11×</b></div><div><span>FP8</span><i style="--w:60.00%;background:#d98245;"></i><b>0.90×</b></div></div><p class="rr-note">原文 Table 30。A800，44 张开发集图像，四步无额外 guidance 分支，基准 2.36 s/张；橙色为质量风险或反向加速。零基准，非端到端生产测速。</p></figure>

| 配置 | 加速 | Δ EditScore，90% CI | 原文判定 |
|---|---:|---|---|
| 3 步 | 1.42× | −0.02 [−0.11, +0.09] | 等效 |
| 编译 | 1.18× | 0.00 [−0.12, +0.12] | 等效 |
| 文本长度 128 | 1.21× | −0.14 [−0.26, −0.04] | 退化 |
| 文本长度 256 | 1.18× | −0.08 [−0.22, +0.04] | 不确定 |
| TeaCache / cache-dit | 无跳步 | — | 未真正节省步数 |

同论文中，50 步 Base 到 4 步蒸馏版的 22.48× 不是再加一项缓存即可取得的速度；权重、CFG 和步数都变了。对两个未蒸馏主模型的 220 张确认集比较，Qwen-Image-Edit-2511 有 13/17 个配置与同速度降步基线无明确质量差异，Klein Base 有 13/20 个。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.39266v1/fig_giraffe.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.39266v1/fig_giraffe.png" alt="Fig. 2 · 自动评分遗漏显著结构错误" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 自动评分遗漏显著结构错误</strong><span>Aman Mussa 等 · 作者原图 · <a href="https://arxiv.org/abs/2612.39266">论文</a> · 原站直链</span></figcaption></figure>

### 为什么这是 P0

把 cache 的输入输出一致性检查拆成两种：关闭加速时是否逐像素复现、启用时缓存是否真正按分支和步数工作。作者发现某些启用后的 CFG 缓存共享状态问题可通过第一种检查，必须补第二种。

**判断：**对少步模型，先做 3/4 步和编译的定点比较，往往比直接叠加针对长轨迹设计的 cache 更有信息量。PSNR 对象是原始模型输出，不是输入照片；高 PSNR 不等于成功执行编辑。原文没有对这些输出做独立人评，等效仅指预设评分容差内。44 图开发集上的三步结果不是生产质量保证。

| 最小复现实验（建议，未执行） | 设置 |
|---|---|
| 测试集 | 32 个公开许可的编辑任务，分别 8 个局部改字 / 人像位置保留 / 局部外观 / 复杂背景 |
| 对照 | 同一四步权重：4 步原始、3 步、4 步编译、4 步 cache |
| 固定 | 初始 latent、分辨率、文本与参考、硬件和精度；冷/热启动各测 |
| 判据 | 每张记录实际 forward 数与耗时；双人盲审文字、结构、编辑成功、非编辑区域；加速且各失败类型无明显恶化才扩大测试 |
| 代码状态 | GitHub 可见 src、tests、plugins 和运行文档；未在此运行，根目录许可证未核实 |

## 02. CineRef：ID 分数很高，但人脸为什么变大？

**CineRef: Cinematic Reference-Guided Video Generation**

2026.12.23 · Qihang Zhou, Chuming Lin, Bin-Bin Gao, Feifan Xu, Xu Chen, Junwei Zhu, Chengjie Wang · Tencent

[论文原文](https://arxiv.org/abs/2612.39190) · [全文与实验](https://arxiv.org/html/2612.39190v1)

推荐指数：★★★★★（身份保持训练思路；尚非可直接部署的图像编辑方案）

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.39190v1/figure-overview_new.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.39190v1/figure-overview_new.png" alt="Fig. 2 · Dual-Anchor 与跨帧身份约束" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · Dual-Anchor 与跨帧身份约束</strong><span>Qihang Zhou 等 · 作者原图 · <a href="https://arxiv.org/abs/2612.39190">论文</a> · 原站直链</span></figcaption></figure>

### 核心思想

ArcFace 对齐裁剪后，身份相似度本身没有约束脸在整张图里的尺寸及空间位置。仅优化 ID，生成模型可能把脸放大，或者过度复制参考外观。作者增加 GT 人脸 mask 作用于 flow-matching 速度误差，而不是进一步提高 ID 权重。

<div class="rr-math">\[
\mathcal L_{\mathrm{content}}=\|M_{\mathrm{GT}}\odot(\hat v_t-u_t)\|_2^2
\]</div>

<div class="rr-math">\[
\mathcal L=\mathcal L_{\mathrm{fm}}+\lambda_{\mathrm{id}}\mathcal L_{\mathrm{id}}+\lambda_{\mathrm{content}}\mathcal L_{\mathrm{content}}+\lambda_{\mathrm{traj}}\mathcal L_{\mathrm{traj}}
\]</div>

身份项使用 ArcFace 余弦距离；轨迹项强调脸面积变化超过 20% 的跨帧观察。训练为 LTX-2.3 双分支 LoRA（rank 384），推理迁移到对应蒸馏版 8 步。不是四步静态图像实验。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.39190v1/CineRef_figure_page7_annotated-page12.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.39190v1/CineRef_figure_page7_annotated-page12.png" alt="Fig. 5 · 单一 ID 约束与多约束定性消融" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 5 · 单一 ID 约束与多约束定性消融</strong><span>Qihang Zhou 等 · 作者原图 · <a href="https://arxiv.org/abs/2612.39190">论文</a> · 原站直链</span></figcaption></figure>

### 模块消融：多主体、多镜头

<figure class="rr-chart"><figcaption>CineSet-multi · FaceSim-Cur（Multi-shot）↑</figcaption><div class="rr-simplebars"><div><span>基础</span><i style="--w:17.08%;background:#8796a2;"></i><b>0.1708</b></div><div><span>+ ID</span><i style="--w:57.18%;"></i><b>0.5718</b></div><div><span>+ Content</span><i style="--w:61.43%;"></i><b>0.6143</b></div><div><span>+ Trajectory</span><i style="--w:68.97%;"></i><b>0.6897</b></div><div><span>+ A/V</span><i style="--w:72.25%;"></i><b>0.7225</b></div></div><p class="rr-note">原文 Table 4。纵向为累积模块，非独立贡献；40 个双主体样本，每个多镜头变体 3×5 s。FaceSim 是相似度，不是成功率。</p></figure>

| 模块配置 | 单镜头 FaceSim-Cur | 多镜头 FaceSim-Cur |
|---|---:|---:|
| 基础 | .1684 | .1708 |
| ID | .6447 | .5718 |
| ID + Content | .6876 | .6143 |
| ID + Content + Traj | .7162 | .6897 |
| 完整 | .7301 | .7225 |

OpenS2V 上 FaceSim-Cur 74.13%，RefAlign-14B 为 55.23%；但 CineRef 的运动幅度和 NaturalScore 分别为 14.77% / 68.32%，RefAlign 为 22.48% / 73.63%。不能用 ID 相似度宣称全维度领先。

### 给人像生成的启示

**ID 与“脸有多大、如何摆放”的约束应该独立。** 对配对训练可先尝试 GT mask 监督；对无 GT 的 on-policy RL，不能直接照搬此 loss，应独立测量目标构图、脸面积与编辑指令完成度。

| 最小复现实验（建议，未执行） | 设置 |
|---|---|
| 测试分布 | 24 例：近景 / 中景 / 全身各 8 例，含尺度应保持及应改变的配对条件 |
| 对照 | 原 loss，+ID，+ID 与 GT face-region FM；相同训练数据、初始权重、更新数 |
| 测试 | 未见参考照身份相似度、脸面积率相对目标、独立视角/表情变化、构图与背景保持 |
| 判据 | ID 改善而非靠脸变大，分尺度报告；明确检测失败或遮挡样本 |
| 开源 | 公开 LTX-2.3 基座；CineRef 训练代码与权重本次未核实公开 |

## 03. OASIS：一个 Judge，如何接受新的质量评估定义？

**OASIS: An Open-dimension Assessment System for Image Scoring via Definition-Driven Visual Evidence Learning**

2026.12.23 · Chenghao Li, Liangjiang Chen, Yasong Wang, Xiwei Zhang, Kunming Luo, Fanman Meng, Lei Xie · 电子科技大学、东南大学、香港科技大学等；作者标注 ICLR 2027

[论文原文](https://arxiv.org/abs/2612.38465) · [全文与实验](https://arxiv.org/html/2612.38465v1) · [作者项目页（发布状态尚待核实）](https://github.com/auince/OASIS)

推荐指数：★★★★☆（训练范式；不是已验证的生成图结构 Judge）

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.38465v1/image3.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.38465v1/image3.png" alt="Fig. 3 · 两阶段训练" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 两阶段训练</strong><span>Chenghao Li 等 · 作者原图 · <a href="https://arxiv.org/abs/2612.38465">论文</a> · CC BY 4.0</span></figcaption></figure>

### 打破固定打分头

训练分两阶段：先用视觉证据描述训练，再用定义改写、名称替换和有序分数分布训练。Qwen3-VL-8B 视觉编码器与语言 LoRA 均参与调整，避免只有一个固定标签到分数的映射。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.38465v1/image2.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.38465v1/image2.png" alt="Fig. 2 · 分数候选与盲排校验" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 分数候选与盲排校验</strong><span>Chenghao Li 等 · 作者原图 · <a href="https://arxiv.org/abs/2612.38465">论文</a> · CC BY 4.0</span></figcaption></figure>

分数用 11 个有序 token 表示，等级 0、10、…、100。把概率限制到分数词表并归一化，然后计算期望；使用一阶 Wasserstein 损失比较累积概率差。

<div class="rr-math">\[
\hat y=\sum_{k=0}^{10}(10k)\bar p_k,\qquad \mathcal L_W=\frac{1}{10}\sum_{k=0}^{9}\left|\sum_{h=0}^{k}(\bar p_h-\pi_h)\right|
\]</div>

例如 73 分在目标分布中给 70 档 0.7、80 档 0.3，而不是将 73 当成任意分类 token。**这是有序目标的算术示意，不是模型实际预测概率。**

<figure class="rr-chart"><figcaption>MD61-Open · 21 个未见维度的宏平均 SRCC ↑</figcaption><div class="rr-simplebars"><div><span>Image only</span><i style="--w:48.70%;background:#8796a2;"></i><b>0.487</b></div><div><span>名称</span><i style="--w:76.30%;"></i><b>0.763</b></div><div><span>定义</span><i style="--w:81.40%;"></i><b>0.814</b></div><div><span>完整定义提示</span><i style="--w:82.30%;"></i><b>0.823</b></div></div><p class="rr-note">原文 Table 4，同一 OASIS 模型的输入设置比较；21 个维度覆盖深度/医疗影像/遥感/驾驶，非生成图特定任务。</p></figure>

| 消融（Table 7） | PLCC | SRCC |
|---|---:|---:|
| 仅打分基线 | .812 | .802 |
| 完整但无描述预训练 | .813 | .803 |
| 完整 | .829 | .823 |

数据规模：MD61-Base 40 维，58,616 图像条目和 358,221 条有效分数；MD61-Open 21 维、6,492 图像条目、33,670 条分数。后者由 1,082 张源图与五级退化构成，不能把所有派生图当作独立图源。

### 借鉴与边界

最高价值是同图换定义时要求模型找到不同证据，区分“可辨识、几何结构、文本准确、美学”等概念，而非训练一个万能好坏分。该论文主要衡量图像质量与任务适用性；未证明多手、反常肢体、身份错配或中文错字的判别可靠性。作者项目地址目前返回不可访问，未核实代码、权重和数据已发布。

| 最小复现实验（建议，未执行） | 设置 |
|---|---|
| 测试集 | 公开许可的 30 对生成/编辑例子；10 对结构错误、10 对文字错误、10 对无错但画质变化 |
| 对照 | 同一 VLM 的直接分数 vs 证据描述训练后评分；再加 ordinal loss |
| 控制 | 同一图在不同维度评分；等义改写、名称置换、图像左右对调 |
| 指标 | 结构漏判、错字漏判、误拒正确样本、维度内排序、人评一致性；单独报告不可见证据 |
| 判据 | 固定成功样本上的过拒率，降低每类漏判；核对 best-of-N 不出现隐藏问题区域的捷径 |

## 今日结论

| 方向 | 推荐优先级 | 第一项验证 |
|---|---|---|
| 少步加速 | 高 | 用实际四步延迟作为基线，不从长轨迹速度外推 |
| ID 对齐 | 高 | 分开统计身份正确、空间构图正确与合理脸尺度 |
| VLM Judge | 中高 | 同图异维度、等义改写与困难负例；先做固定样本盲测 |

以上数据均来自所列论文的原始实验；所有复现实验卡是研究建议，不是已执行结果。
