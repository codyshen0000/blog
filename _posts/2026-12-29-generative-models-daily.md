---
layout: research_classic
title: "生成模型日报 12.29 · 成对风格迁移与视频主体完整性评测"
date: 2026-12-29 08:00:00 +0800
categories: [每日论文精选]
tags: [图像编辑, DiT, 视频生成, VLM Judge, 多参考条件, 评测]
paper_keywords: ["PairStyle 2612.35264", "RetakeBench 2612.41441"]
research_topics: [图像编辑, 视频生成, DiT, VLM Judge]
description: "从 before/after 学习变化而不是复制参考图；固定视频评测分母，避免只评价未损坏主体。"
research_date: "2026-12-29"
archive_takeaways:
  - paper: "PairStyle"
    note: "用成对妆容示例分离变化和身份；200例妆容评测较 FRAM 的 ArcFace ID 0.9348→0.9526，非四步结果。"
  - paper: "RetakeBench"
    note: "83个视频重拍评测中，TrajectoryCrafter 条件掩码重叠更高，却因识别覆盖率低，全帧主体分数低于 ReCamMaster。"
cover_figure:
  url: "https://arxiv.org/html/2612.35264v1/Figures/method.png"
  number: "Fig. 1"
  label: "局部交叉注意力与全局风格调制"
  author: "Bingjie Gao et al."
  paper: "https://arxiv.org/abs/2612.35264"
  license: remote
---

> **本期判断**：没有为日更凑新稿。两篇来自过去一周、此前未精选的公开工作，分别提供条件解耦与评测设计的实证。优先看 PairStyle 的配对数据设计，再看 RetakeBench 如何防止“幸存样本”掩盖结构错误。

| 优先级 | 工作 | 核心证据 | 建议 |
|---|---|---|---|
| A | PairStyle | 妆容迁移 ArcFace ID 0.9348→0.9526（vs FRAM）；方向一致性 0.3897→0.4215（vs Stable-Makeup） | 先验证相对变化监督，不急着换骨干 |
| A− | RetakeBench | 30 个案例中首选视频人工判正确 10→26 个 | 同一批样本上分别评估任务达成与主体保持 |

## 01 / PairStyle：让模型学会“变化”，而非复制另一张人脸

**Pairwise-Guided Image Stylization with Dual-Path Pairwise Guidance**

2026-12-21 · Bingjie Gao, Shuochen Chang et al. · Shanghai Jiao Tong University / INTSIG · [论文](https://arxiv.org/abs/2612.35264) · [官方代码（Apache-2.0）](https://github.com/bcmi/Style-Transfer-PairStyle) · [权重链接](https://huggingface.co/bingjie/PairStyle) · [数据链接](https://huggingface.co/datasets/bingjie/pairstyle_dataset)

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.35264v1/Figures/method.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35264v1/Figures/method.png" alt="有序示例对、查询图与双路径条件注入" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 1 · 有序示例对、查询图与双路径条件注入</strong><span>Gao et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.35264">论文</a> · 原站直链</span></figcaption></figure>

### 方法：三个输入角色，两个条件分支

不直接将风格图当作目标外观。输入是示例的修改前、修改后及新的待编辑图，顺序具有含义。骨干保留原生多图 VAE latent concat；额外使用冻结 MegaStyle/SigLIP 的 token 和全局特征。示例前后顺序与角色 embedding 编码变化方向。

<div class="rr-flow"><div class="rr-flow-row"><div>示例 before / after<br>独立角色</div><span class="rr-flow-arrow">+</span><div>Query<br>待编辑主体</div><span class="rr-flow-arrow">→</span><div>局部 cross-attention<br>全局 affine 调制</div><span class="rr-flow-arrow">→</span><div>LoRA DiT<br>输出目标图</div></div><p class="rr-note">依据原文 Fig. 1 重绘，三输入不是普通的单参考风格迁移。</p></div>

每四个 DiT block 插入一个交叉注意力分支，零初始化门控；各层另由全局描述符生成逐通道缩放与偏移。

<div class="rr-math">
\[
h'=h+\tanh(\alpha)\operatorname{CrossAttn}(h,[S_{\rm token};C_{\rm token}]),
\qquad
h_l\gets (1+\gamma_l)\odot h_l+\beta_l .
\]
</div>

训练仍是 flow matching，不是 RL 或蒸馏；示例与 query 在干净条件上固定，仅目标 latent 加噪。训练使用 rank 64 LoRA 与额外调制模块（作者称约 3% 参数），10 epochs，16 H20，effective batch 64。训练未证明适合四步学生。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.35264v1/Figures/dataset.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35264v1/Figures/dataset.png" alt="跨视频视角风格对与跨身份妆容对的数据构造" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 跨视频视角风格对与跨身份妆容对的数据构造</strong><span>Gao et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.35264">论文</a> · 原站直链</span></figcaption></figure>

<figure class="rr-chart"><figcaption>数据构成：68K 四元组（约数）</figcaption><div class="rr-simplebars"><div><span>风格变化</span><i style="--w:73.529%"></i><b>50K</b></div><div><span>妆容迁移</span><i style="--w:26.471%"></i><b>18K</b></div></div><p class="rr-note">原文 Fig. 2；每条包含 before、after、query、target；这是四元组类型分布，不是训练/测试划分。</p></figure>

### 结果：身份保持和风格变化需同时看

| 200 个妆容测试四元组 | ArcFace ID ↑ | Visual CLIP 方向 ↑ | LPIPS ↓ | DINO ↑ |
|---|---:|---:|---:|---:|
| FLUX-Makeup | 0.9183 | 0.3556 | 0.2127 | 0.9106 |
| Stable-Makeup | 0.9271 | 0.3897 | 0.1949 | 0.9178 |
| FRAM | 0.9348 | 0.3742 | 0.2015 | 0.9142 |
| InstaManip | 0.9054 | 0.3015 | 0.3518 | 0.8327 |
| PairStyle | 0.9526 | 0.4215 | 0.1784 | 0.9291 |

原文 Table 2。三元组基线只接受 after，四元组对照可见 before–after；因此对外部基线的收益包含输入信息量差异。不是纯架构或者等推理成本对照，更不是身份通过率。

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.35264v1/Figures/style_comp_new.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.35264v1/Figures/style_comp_new.png" alt="风格变化的视觉对比（不是妆容专项结果图）" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 风格变化的视觉对比（不是妆容专项结果图）</strong><span>Gao et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.35264">论文</a> · 原站直链</span></figcaption></figure>

<figure class="rr-chart"><figcaption>消融：200 个风格变化测试四元组，CSD ↑</figcaption><div class="rr-simplebars"><div><span>匹配三元组＋LoRA</span><i style="--w:64.73%"></i><b>0.6473</b></div><div><span>原生四元组＋LoRA</span><i style="--w:67.52%"></i><b>0.6752</b></div><div><span>完整双路径</span><i style="--w:75.12%"></i><b>0.7512</b></div></div><p class="rr-note">Table 5 Ab2 / Ab6 / Full。Depth-PSNR 分别为 19.2873 / 19.5820 / 20.5063 dB；消融是风格变化集，并非妆容集。</p></figure>

**一个值得保留的评测警告**：方向一致性比较的是 CLIP 特征差的夹角，并不直接测量变化幅度。

<div class="rr-math">
\[
S_{\rm visual}=\cos(F(I_{\rm after})-F(I_{\rm before}),\ F(\hat I_{\rm out})-F(I_{\rm input})) .
\]
</div>

例如把同一方向的非零变化缩小 100 倍，理论上的 cosine 仍为 1（向量示意，并非真实模型输出）。因此需补充局部妆容达成率、变化幅度和区域外泄漏，避免几乎不编辑的图获高分；身体几何和不可见部位不能由面部 ID 代替。

### 最小验证设计：先证明角色解耦

| 对照 | 输入及固定变量 | 验收 |
|---|---|---|
| A | after＋query；固定待编辑图、同 checkpoint、尺寸、初始噪声 | 目标局部变化、主体保持 |
| B | before＋after＋query；固定 A 的全部可共用条件 | 检查新增信息是否改善目标变化 |
| C | B 中交换 before 与 after；其余不变 | 方向应改变，身份角色不变 |
| D | before = after；其余不变 | 不应无故改变主体或妆容 |
| E | 同一变化、不同示例身份；保持 query | 变化保留，不能复制示例身份 |

建议构建独立的小型妆容测试集，按浅/深妆、相近/不同示例脸、遮挡及光照分层，保留逐样本输入和输出；A 与 B 若不是同一训练界面，应标明接口差异。另固定可见面部/全身区域的校准测试。**未运行实验**。公开仓库已核验训练和推理入口；官方链接包含权重和数据，但本次未确认文件可下载及许可细节，未加载模型或测时。公开推理入口的 50-step 配置不能直接解释四步 FLUX.2 的表现。

## 02 / RetakeBench：不能只给没坏掉的主体打高分

**Can Video Models Retake Dynamic Scenes from Extreme Viewpoints?**

2026-12-24（Dec 25 arXiv 列表） · Wei Cao et al. · UIUC / Technical University of Munich 等 · [论文](https://arxiv.org/abs/2612.41441) · [官方项目](https://retakebench.cvmlgroup.web.illinois.edu/) · [评测代码](https://github.com/VVeiCao/RetakeBench)

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41441v1/pipeline_v4.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41441v1/pipeline_v4.png" alt="动态主体补全、背景重建与目标机位的伪参考构造" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 3 · 动态主体补全、背景重建与目标机位的伪参考构造</strong><span>Cao et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41441">论文</a> · CC BY 4.0</span></figcaption></figure>

这是一套评测，不是新生成模型。83 个重拍案例来自 62 个真实视频，每例 45 frames、832×480；78/83 转角至少 90°。ViPE 恢复相对相机位姿；动态场景构造及 SAM 3 掩码提供目标视角的伪参考。生成的 RGB 不是实拍真值。

<figure class="rr-chart"><figcaption>83 个案例：主体类型分布</figcaption><div class="rr-simplebars"><div><span>人</span><i style="--w:46.98795%"></i><b>39</b></div><div><span>机器人</span><i style="--w:30.12048%"></i><b>25</b></div><div><span>动物</span><i style="--w:20.48193%"></i><b>17</b></div><div><span>其他</span><i style="--w:2.40964%"></i><b>2</b></div></div><p class="rr-note">原文 Table S1 及全部 83 例；按案例计数，不是独立源视频数。</p></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41441v1/metrics_v4.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41441v1/metrics_v4.png" alt="相机轨迹与主体可识别性、空间对齐的联合评测" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 5 · 相机轨迹与主体可识别性、空间对齐的联合评测</strong><span>Cao et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41441">论文</a> · CC BY 4.0</span></figcaption></figure>

### 结果：条件均值可能把模型排名反过来

识别通过后才计算条件 IoU，但全帧主体分数给未识别帧计零。识别由 SAM 3 检测与 Qwen3-VL-32B 的严重变形判断构成，不是人脸 ID 判定。

<div class="rr-math">
\[
R=\frac{\sum_t\gamma_t}{T},\quad
\mathrm{cIoU}=\frac{\sum_t\gamma_t\mathrm{IoU}_t}{\sum_t\gamma_t},\quad
F_{\rm obj}=\frac{\sum_t\gamma_t\mathrm{IoU}_t}{T}.
\]
</div>

| 83 案例宏平均 | 旋转误差 ° ↓ | 识别率 R ↑ | 条件 IoU ↑ | 全帧主体分数 ↑ |
|---|---:|---:|---:|---:|
| ReDirector | 12.09 | .890 | .230 | .215 |
| TrajectoryCrafter | 5.26 | .530 | .495 | .253 |
| ReCamMaster | 16.96 | .928 | .292 | .269 |
| Gen3C | 5.22 | .596 | .486 | .289 |
| WorldForge | 25.90 | .879 | .428 | .374 |
| Manifold4D | 3.49 | .964 | .474 | .459 |
| NeoVerse | 4.61 | .964 | .480 | .462 |

<figure class="rr-chart"><figcaption>同一 83 案例：条件 IoU / 全帧主体分数</figcaption><div class="rr-simplebars"><div><span>TrajectoryCrafter · 条件</span><i style="--w:49.5%"></i><b>.495</b></div><div><span>ReCamMaster · 条件</span><i style="--w:29.2%"></i><b>.292</b></div><div><span>TrajectoryCrafter · 全帧</span><i style="--w:25.3%"></i><b>.253</b></div><div><span>ReCamMaster · 全帧</span><i style="--w:26.9%"></i><b>.269</b></div></div><p class="rr-note">Table 1；两类指标分别都在 0–1 范围内。识别覆盖 .530 vs .928。论文先按案例算乘积再宏平均，不可直接乘表中两列全局均值。</p></figure>

<figure class="paper-figure remote-paper-figure"><a href="https://arxiv.org/html/2612.41441v1/intro_robot_iabd.png" target="_blank" rel="noopener"><img src="https://arxiv.org/html/2612.41441v1/intro_robot_iabd.png" alt="传统语义与视觉质量指标高，不代表重拍正确" loading="eager" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>暂时无法加载原图 · 点击查看</span></a><figcaption><strong>Fig. 2 · 传统语义与视觉质量指标高，不代表重拍正确</strong><span>Cao et al. · 作者原图 · <a href="https://arxiv.org/abs/2612.41441">论文</a> · CC BY 4.0</span></figcaption></figure>

| 30 案例人工评审，首选视频 | 正确 | 部分正确 | 错误 | 七模型平均排名 SRCC |
|---|---:|---:|---:|---:|
| 传统 CLIP/VBench 排名 | 10 | 12 | 8 | −0.11 |
| RetakeBench 排名 | 26 | 4 | 0 | 0.86 |

Table 2，部分正确由总数减去正误推得。四匹马的另一组真实多机位验证中，50 案例的七模型均值排序相同，但逐案例未并列的比较只有 773/916 同序。不能把七模型总体相关性直接当单个样本的分类精度。两路径共用部分估计器，伪参考与候选评测并非完全独立。

### 评测工程：固定分母、检查缓存，不把缺失当成功

<div class="rr-flow"><div class="rr-flow-row"><div>冻结样本 ID<br>轨迹与必见时段</div><span class="rr-flow-arrow">→</span><div>独立 Camera gate<br>Subject gate</div><span class="rr-flow-arrow">→</span><div>同一组联合通过率<br>失败与 review 分开</div></div><p class="rr-note">建议评测流程；不是本文另做的实验。</p></div>

| 控制样本 | 相机门 | 主体门 | 预期判断 |
|---|---|---|---|
| 原视频直接复制（要求新机位） | 失败 | 可能通过 | 不可计任务成功 |
| 正确新机位、主体损坏 | 通过 | 失败 | 拒绝 |
| 正确机位、可见主体完好 | 通过 | 通过 | 可通过 |
| 合理遮挡、评估器故障 | 单独判断 | 不可测 | review，不能静默丢弃 |

作者代码已公开（Apache-2.0），数据说明为 CC BY-NC 4.0 且源视频片段不在该授权范围内；发布数据体积与示例见 README，本文未下载。值得注意：公开 runner 在同一输出根目录通过已有 score 文件判断 resume，汇总按每列存在的值计算均值，不能仅凭总行数推断两项指标皆可用。参见固定提交的 [evaluate.py](https://github.com/VVeiCao/RetakeBench/blob/e8fd37693584360f9ab1269790e9864041af9c1f/scripts/evaluate.py#L232-L309) 和 [summarize_results.py](https://github.com/VVeiCao/RetakeBench/blob/e8fd37693584360f9ab1269790e9864041af9c1f/scripts/summarize_results.py#L38-L72)。建议每个输入 manifest/checkpoint/评估配置独立输出根目录，逐案例核对两类分数与实际共同有效数。这个现象是源码行为，不表明论文作者已受缓存问题影响。

**结论**：先用固定测试集证明编辑真的发生、主体确实保持、评价没有选择性漏掉困难样本，再讨论更复杂的条件注入、Reward 或四步蒸馏。两篇工作给出可检验的方法论，不构成对其他模型的性能承诺。
