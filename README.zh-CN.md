<div align="center">

<img src="assets/banner.svg" width="100%" alt="Qwen4 Reasoning Lab：用可验证奖励微调 Qwen4-35B-A3B，以配对统计和经过审计的判分程序衡量效果">

[![grader audit](https://img.shields.io/badge/grader%20audit-44%2C986%20of%2044%2C986-2ea44f)](results/verifier-audit/RESULTS.md)
[![test-set overlap](https://img.shields.io/badge/test--set%20overlap-206%20rows%20removed-2ea44f)](results/data-audit/summary.json)
[![GRPO round 1](https://img.shields.io/badge/GRPO%20round%201-%2B3.3%20pp%2C%20%E2%88%9237%25%20tokens-e85a17)](results/trained-gpu/RESULTS.md)
[![model](https://img.shields.io/badge/model-Qwen4--35B--A3B-7c3aed)](https://huggingface.co/Qwen/Qwen4-35B-A3B)
[![license](https://img.shields.io/badge/license-Apache--2.0-0969da)](LICENSE)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-model%20%26%20evals-ffcc4d)](https://huggingface.co/collections/fuchang33/qwen4-reasoning-lab-6b2ce522b6c4721f06d46955)

**[快速开始](#快速开始)** &nbsp;·&nbsp; **[产物与状态](#产物与状态)** &nbsp;·&nbsp; **[实验设计](#实验设计)** &nbsp;·&nbsp; **[训练前审计](#训练前审计)** &nbsp;·&nbsp; **[评测](#评测)** &nbsp;·&nbsp; **[算力记录](#算力运行记录)** &nbsp;·&nbsp; **[训练配方](#训练配方)** &nbsp;·&nbsp; **[计划与预算](#计划与预算)** &nbsp;·&nbsp; **[局限](#局限与已知问题)**

[English](README.md) · 简体中文

</div>

<!-- status:start -->
> [!NOTE]
> **状态。** 未经训练的原版模型已在一块 NVIDIA H200 上完成全部 3,642 题的评分，思考和直接回答各一遍（2026-12-28）。GRPO 训练出的适配器已在一块 NVIDIA H200 上以直接回答模式评完测量套件全部 100,000 题（2026-12-27）。训练带来 +3.3 个百分点的准确率提升（四套官方测试集），回答缩短 37%。下一阶段需要更多算力。
<!-- status:end -->

[Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) 可以先思考再回答，也可以直接回答。

**思考能让准确率提高多少？能不能用程序可以自动核对的奖励，把这部分能力训练进直接回答里？**

**这是什么。** 围绕这一个问题搭起来的测量与训练实验室。两种模式的差距在四套官方基准和一套去污染后的 100,000 题套件上测量；训练两个 LoRA 适配器来缩小它——SFT 学模型自己已验证的回答，异步 GRPO 学"对或错"的奖励——所有结果都用配对统计和未经训练的原版模型比较。GRPO 适配器已训练完成并发布：在一块 H200 上跑一轮异步 GRPO，在套件全部 100,000 题上完成评分。

**为什么值得研究。** 思考值 +6.0 个百分点的准确率——代价是每题 556 个 token 而不是 427 个。训练后的适配器把这部分准确率还给了直接回答：同样的题多对 +3.3 个百分点，回答比未训练的直接回答短 37%（平均 268 个 token）。大多数部署 serving 的是直接回答——不需要推理解析器，不用管理思考预算——所以训练过的直接回答模型更便宜、更快，下游每个调用方都受益。

**将来有什么用。** 三样东西互相叠加。模型：一个保留住思考大部分准确率的直接回答模型。配方：可验证奖励、去污染的 100,000 题套件、配对检验——一套可以迁移到任何两种模式有差距的模型上的微调流程。证据：每个数字都能从公开回答重新算出来，下一轮训练可以用同样的方法核对。下一阶段——SFT 支线、第二轮 GRPO、最终三模型比较——需要[计划与预算](#计划与预算)里的算力。

微调结果很容易出错：测试题混进训练数据、判分程序判错，或者所谓的提升只是随机波动。这三点在这里都先测量清楚。

| 100,000 | 44,986 | 206 | +6.0 个百分点 | +3.3 个百分点 | −37% |
|:-:|:-:|:-:|:-:|:-:|:-:|
| <sub>十一套评测套件覆盖的题目</sub> | <sub>已知正确判定的答案，全部判对</sub> | <sub>与测试集重复、已删除的训练数据</sub> | <sub>全部 3,642 道测试题上测得的思考提升</sub>[^flips] | <sub>同样这些题上训练后模型的提升</sub>[^trained] | <sub>更短的回答，同样的准确率</sub>[^trained] |

### 结果一览

| 回答模式 | 准确率 | 平均 token | 回答速度 |
|:--|--:|--:|--:|
| 先思考再回答 | **94.6%** | 556 | 基准 |
| 直接回答，未训练模型 | 88.6% | 427 | — |
| **直接回答，GRPO 训练后模型** | **91.9%**[^glance] | **268** | **比未训练的直接回答约快 37%** |

训练后模型把思考准确率的一半以上还了回来，回答却短了三分之一。不需要推理解析器，不用管理思考预算——下游每个调用方 serving 的就是这个模式。

## 快速开始

**自己核对已公开的数字**：几分钟即可完成。下面的命令会下载官方测试集，给每个公开的回答重新判分，并重算每个数字：

```bash
git clone <本仓库地址> && cd qwen4-reasoning-lab
pip install -e ".[test]"
python scripts/fetch_eval_sets.py
python scripts/verify_run.py results/baseline-gpu --data-dir data/processed
```

**其余命令，同样很快**：测试、下载测试集、审计判分程序，每项几分钟。

```bash
pip install -e ".[test]" && pytest
```

```bash
python scripts/fetch_eval_sets.py && python scripts/audit_verifier.py
```

**在 Lium 上一键运行基线。** 在 [lium.io/api-keys](https://lium.io/api-keys) 创建 API key，存为仓库 secret `LIUM_API_KEY`，然后点 **Actions → GPU baseline on Lium → Run workflow**。它会租一块 H100，最多花 \$10，提交结果，并且一定会删除机器。

**在任意 80 GB 显存的 GPU 上运行基线：**

```bash
bash scripts/gpu_baseline.sh
```

**在 Modal 上运行基线**（启动它的机器断开后仍会继续运行；用 `status` 和 `fetch` 取回结果）：

```bash
pip install modal==1.7.1 && modal deploy scripts/modal_baseline.py && python scripts/modal_baseline.py start
```

**通过托管 API 运行基线：** [docs/baseline_api.md](docs/baseline_api.md)

### 产物与状态

| 产物 | 内容 | 状态 |
|:--|:--|:--|
| [判分程序审计](results/verifier-audit/RESULTS.md) | 44,986 个已知对错的答案 | 已公开 |
| [训练数据审计](results/data-audit/summary.json) | 23,468 条训练数据与测试集逐条比对 | 已公开 |
| A100 运行：[思考](results/gpu-a100-limit50/RESULTS.md)、[直接回答](results/gpu-a100-limit50-nothink/RESULTS.md) | 每个回答及其得分 | 已公开 |
| [评测数据集](https://huggingface.co/datasets/fuchang33/qwen4-reasoning-lab-evals) | 同样的回答，可在 Hugging Face 上浏览 | 已公开 |
| [GRPO 循环检查](results/grpo-loop/README.md) | Qwen3-0.6B 学两位数加法 | 已公开 |
| 加法适配器：[0.6B](https://huggingface.co/fuchang33/Qwen3-0.6B-GRPO-Addition-LoRA)、[1.7B](https://huggingface.co/fuchang33/Qwen3-1.7B-GRPO-Addition-LoRA)、[4B](https://huggingface.co/fuchang33/Qwen3-4B-GRPO-Addition-LoRA) | 循环检查在三个 Qwen3 尺寸上得到的 LoRA，发布在 Hugging Face | 已公开 |
| [基线，思考](results/baseline-gpu/RESULTS.md) 与 [直答](results/baseline-gpu-nothink/RESULTS.md) | 全部 3,642 题，每条回答附带得分 | 已发布 |
| [100,000 题评测套件](data/processed/manifest_eval_100k.json) | 十一套，已去污染，由 `scripts/build_eval_100k.py` 构建 | 已发布 |
| [GRPO 适配器](https://huggingface.co/fuchang33/qwen4-reasoning-lab-grpo-lora-r16) | Qwen4-35B-A3B 的 LoRA r16，异步 GRPO 训练，checkpoint-280 | 已发布 |
| [训练后模型，全部 100,000 题](results/trained-gpu/RESULTS.md) | 每条回答及其得分，直接回答模式，一块 H200 | 已发布 |
| SFT 适配器 | Qwen4-35B-A3B 的 LoRA，发布在 [Hugging Face](https://huggingface.co/fuchang33/qwen4-reasoning-lab) | 计划中（Gate 2） |
| 异步 GRPO 适配器（第 2 轮） | Qwen4-35B-A3B 的 LoRA，发布在 [Hugging Face](https://huggingface.co/fuchang33/qwen4-reasoning-lab) | 计划中（Gate 3） |

## 实验设计

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/method-dark.svg">
  <img src="assets/figures/method-light.svg" width="100%" alt="四个步骤。1，清理：官方训练集去掉与测试集重复的题，9,000 道用于训练，1,000 道用于验证。2，采样：原版模型把每道题答 4 次，由程序检查每个答案。3，两个适配器：SFT 学习答对的回答；异步 GRPO 答对得 1 分、答错得 0 分，每题 8 个回答。4，比较：在验证集上选出检查点，然后在 3,642 道测试题上逐题与原版模型比较。">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/decision-dark.svg">
  <img src="assets/figures/decision-light.svg" width="100%" alt="决策规则。基线中思考比直接回答高至少 3 个百分点，就训练直接回答；差距更小且思考仍有提升空间，就训练思考模式；准确率已无提升空间，就把目标改为用更少 token 答对同样多的题。">
</picture>
</p>

* **基线决定训练什么。** 如果思考模式至少高 3 个百分点，就训练直接回答去追上它。如果差距更小、而思考模式本身还有提升空间，就训练思考模式。如果准确率已经没有提升空间，目标就换成长度：用更少的 token 答对同样多的题。[研究计划](docs/research_plan.md)
* **SFT** 只用模型自己的回答，而且只用程序判为正确的那些。训练直接回答时，去掉思考过程，只保留之后的答案。
* **GRPO** 只用模型有时答对、有时答错的题：8 个回答得分全都一样时，学不到东西。
* **不用语言模型当裁判。** 答案按数字、数学表达式（[math-verify](https://github.com/huggingface/Math-Verify)）或选项字母比较。只有思考结束后的最后一个 `\boxed{}` 才算数。
* **准确率总是和回答长度一起报告**，因为写得更长是最容易刷高分数的办法。

## 训练前审计

### 判分程序

[`audit_verifier.py`](scripts/audit_verifier.py) 为全部 3,642 道测试题生成已知对错的答案：

- **正确的写法：** 模型常用的写法，如 `1,234`、`18.0`、`\dfrac`、`(B)`、`b`。
- **看起来对的错误答案：** 最后一位改了、换了进制、写了两个选项、正确答案只出现在思考过程里。

现在 44,986 个答案全部判对。[完整审计](results/verifier-audit/RESULTS.md)

### 训练数据

训练数据中的一条，如果和某道测试题重复，或者与它有连续 13 个词相同，就删掉。

| 官方训练集 | 条数 | 与测试题相同 | 有 13 个连续词相同 | 清理后剩余 |
|:--|--:|--:|--:|--:|
| GSM8K | 7,473 | 0 | 4 | 7,469 |
| MATH | 7,500 | 1 | 171 | 7,316 |
| ARC-Challenge | 1,119 | 6 | 3 | 1,109 |
| LogiQA | 7,376 | 0 | 21 | 7,327 |

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/cleaning-dark.svg">
  <img src="assets/figures/cleaning-light.svg" width="100%" alt="四个官方训练集清理前后的条数对比。GSM8K 删除 4 条，MATH 删除 184 条，ARC-Challenge 删除 10 条，LogiQA 删除 49 条。">
</picture>
</p>

从剩下的数据中抽取 9,000 道训练题和 1,000 道验证题。[统计和被删除的条目](results/data-audit/summary.json)

### 测试集能检测到多大的差别

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/resolution-dark.svg">
  <img src="assets/figures/resolution-light.svg" width="100%" alt="可检测到的最小提升，随两个模型之间判定翻转的题目比例变化。翻转比例为 8% 时：四套合计 1.3 个百分点，GSM8K 2.2，ARC-Challenge 2.4，LogiQA 3.2，MATH-500 3.7。">
</picture>
</p>

单独一套测试集测不出一两个百分点的提升。所以主要结果是训练前就定好的、对四套测试集合并做的一次检验；四套各自的结果也都会给出，并对"看了四次"做多重比较校正。[统计方法](docs/statistics.md)

四套测试集在 8% 翻转率下能分辨 1.3 个百分点的提升；100,000 题套件能分辨 0.3。训练后模型的 +3.3 个百分点是四套分辨率的两倍半、套件分辨率的十倍多——这是这些检验看得见的差距，不是要靠相信的。

### 训练代码

用一个随机初始化的小型 Qwen4 跑真实的 TRL 训练步骤，发现了几个会白白浪费租用 GPU 的问题（[详情](docs/gate0_smoke_test.md)）。全部已修复，每次启动训练时还会再检查一遍：

- 用 Qwen 自己的分词器时，思考到一半被截断、里面已经猜出答案的回答**竟然能拿满分**。
- 训练数据里出现了两个 `<think>`。

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/grpo-gpu-dark.svg">
  <img src="assets/figures/grpo-gpu-light.svg" width="100%" alt="8 次训练更新中每一次的正确率和平均回答长度，每个随机种子一张小图。每次运行的正确率都上升了：训练前 24–28%，8 次更新后 86–97%，回答从 47 个 token 缩短到 34–42 个。">
</picture>
</p>

完整的 GRPO 训练循环已经端到端真实跑过：TRL 的异步训练器、本仓库的奖励函数，每次更新后都把新的适配器发给推理服务器。任务是在 48 个 token 以内算两个数相加。三次运行中，Qwen3-0.6B 的正确率**从训练前的 24–28% 升到 8 次更新后的 86–97%**。这只证明训练代码能用，不代表 Qwen4 的效果。

[所有运行](results/grpo-loop/README.md)，包括最早几次：它们在模型学会、没有东西可学之后卡住了，现在遇到这种情况训练会自动结束。

另一次运行得到的适配器已[发布在 Hugging Face](https://huggingface.co/fuchang33/Qwen3-0.6B-GRPO-Addition-LoRA)。在 500 道没训练过的加法题上，它在 48 个 token 内全部答对，未经训练的 Qwen3-0.6B 只答对 22.8%，差别主要来自它把答案写短了。之后又用同一套方法训练了更大的 Qwen3 模型。大模型解释得更多，所以长度上限也更长：[Qwen3-1.7B](https://huggingface.co/fuchang33/Qwen3-1.7B-GRPO-Addition-LoRA) 在 96 个 token 内的正确率从 37.2% 升到 85.6%，[Qwen3-4B](https://huggingface.co/fuchang33/Qwen3-4B-GRPO-Addition-LoRA) 在 160 个 token 内从 33.6% 升到 98.4%。

## 评测

所有回答也可以在 Hugging Face 上逐题浏览：[qwen4-reasoning-lab-evals](https://huggingface.co/datasets/fuchang33/qwen4-reasoning-lab-evals)。

### 100,000 题套件

训练期间的测量跑在 100,000 道题上，而不只是四套官方测试集：四套能分辨 1.3 个百分点的提升，回答"思考值多少"够用，但对预期提升更小的训练后模型不够——套件能分辨 0.3。十一套，每个来源钉住 revision，每个池子都对官方测试集（题目哈希精确匹配加 13 词重叠）和套件其余部分去污染。`python3 scripts/build_eval_100k.py` 可以重建；[`manifest_eval_100k.json`](data/processed/manifest_eval_100k.json) 记录每个文件的数量和 sha256，每个池子的审计在 [`results/data-audit-100k/`](results/data-audit-100k/summary.json)。

| 集合 | 题数 | 来源 |
|:--|--:|:--|
| gsm8k | 1,319 | 官方 GSM8K 测试集 |
| math500 | 500 | 官方 MATH-500 测试集 |
| arc_challenge | 1,170 | 官方 ARC-Challenge 测试集，去掉 2 道重复题 |
| logiqa | 650 | 官方 LogiQA 测试集，去掉 1 道重复题 |
| gsm8k_train | 7,469 | GSM8K 训练集，去污染后 |
| math_train | 7,316 | MATH-lighteval 训练集，去污染后 |
| math_rest | 500 | MATH-lighteval 测试集中 MATH-500 未覆盖的部分 |
| svamp | 1,000 | SVAMP 训练 + 测试 |
| mawps | 2,647 | Calc-mawps 训练 + 验证 + 测试 |
| aqua | 508 | AQuA-RAT 测试 + 验证 |
| metalmath | 76,921 | MetaMathQA，按 type 分层抽样，恰好补足到 100,000 |

`gpu_baseline.sh` 在一块 H200 上两种模式测整个套件（下面预算的阶段 0-1）；`scripts/evaluate.py --sets` 和 `scripts/verify_run.py --sets` 接受任意子集。

<!-- results:start -->
### 全部 3,642 题的基线

| 测试集 | 题数 | 思考 | 95% 置信区间 | Token | 直接回答 | 95% 置信区间 | Token |
|:--|--:|--:|:-:|--:|--:|:-:|--:|
| GSM8K | 1,319 | **95.0%** | 93.7 - 96.0 | 328 | **88.5%** | 86.6 - 90.1 | 272 |
| MATH-500 | 500 | **91.0%** | 88.2 - 93.2 | 1,029 | **84.0%** | 80.5 - 87.0 | 628 |
| ARC-Challenge | 1,172 | **98.3%** | 97.4 - 98.9 | 268 | **94.0%** | 92.5 - 95.2 | 176 |
| LogiQA | 651 | **90.0%** | 87.5 - 92.1 | 1,173 | **82.6%** | 79.5 - 85.4 | 1,040 |

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/baseline-gpu/accuracy_by_tokens-dark.svg">
  <img src="results/baseline-gpu/accuracy_by_tokens-light.svg" width="100%" alt="在给定 token 预算内答对的题目比例，按测试集和模式（思考、直接回答）分别显示">
</picture>
</p>

**思考带来的提升：** 全部 3,642 题合计 +6.0 个百分点（95% 置信区间 +4.8 到 +7.2，精确 McNemar 检验 p < 0.001）。

原版模型，每题答一次，最多 16,384 个输出 token，2026-12-28 运行。思考模式：reasoning effort `high`，temperature 1.0，top-p 0.95，top-k 20。直接回答：effort `off`，temperature 0.7，top-p 0.8，top-k 20。

硬件与环境：1 块 NVIDIA H200（驱动 580.65.06）；检查点 `qwen4-35b-a3b-uncensored`（GGUF IQ2_XS）；llama.cpp `llama-server` 服务（源码编译，无推理解析器），KV 缓存量化 `-ctk q8_0 -ctv q8_0`。评测用时 2 小时 35 分，每秒输出 217 个 token；平台：本地工作站。

每个回答及其得分：[`results/baseline-gpu/`](results/baseline-gpu/) · 完整表格：[`RESULTS.md`](results/baseline-gpu/RESULTS.md) · 直接回答：[`results/baseline-gpu-nothink/`](results/baseline-gpu-nothink/)

这套流程第一次在真实模型上运行，用的是一块 GPU 上的 2-bit 压缩版：[`results/gpu-smoke/`](results/gpu-smoke/)

### 训练后模型，全部 100,000 题

| 测试集 | 题数 | 准确率 | 95% 置信区间 | 格式正确 | 触及 token 上限 | 平均 token |
|:--|--:|--:|:-:|--:|--:|--:|
| GSM8K | 1,319 | **92.4%** | 90.9 - 93.7 | 100.0% | 0.0% | 175 |
| MATH-500 | 500 | **87.6%** | 84.4 - 90.2 | 100.0% | 0.0% | 400 |
| ARC-Challenge | 1,170 | **95.8%** | 94.5 - 96.8 | 100.0% | 0.0% | 111 |
| LogiQA | 650 | **87.1%** | 84.3 - 89.4 | 100.0% | 0.0% | 640 |
| MATH-rest | 500 | **86.0%** | 82.7 - 88.8 | 100.0% | 0.0% | 436 |
| SVAMP | 1,000 | **93.0%** | 91.2 - 94.4 | 100.0% | 0.0% | 150 |
| MAWPS | 2,647 | **91.5%** | 90.4 - 92.5 | 100.0% | 0.0% | 190 |
| AQuA-RAT | 508 | **83.1%** | 79.6 - 86.1 | 100.0% | 0.0% | 131 |
| MetaMathQA | 76,921 | **91.0%** | 90.8 - 91.2 | 100.0% | 0.0% | 220 |
| GSM8K train | 7,469 | **92.0%** | 91.4 - 92.6 | 100.0% | 0.0% | 171 |
| MATH train | 7,316 | **85.5%** | 84.7 - 86.3 | 100.0% | 0.0% | 421 |

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/trained-gpu/accuracy_by_tokens-dark.svg">
  <img src="results/trained-gpu/accuracy_by_tokens-light.svg" width="100%" alt="在给定 token 预算内答对的题目比例，按测试集显示，训练后模型，直接回答">
</picture>
</p>

**训练带来的提升：** 四套官方测试集 3,639 道配对题目合计 +3.3 个百分点（95% 区间 +1.9 到 +4.6，精确 McNemar 检验 p < 0.001）：+6.0 个百分点思考差距的 54%，仅靠直接回答。同样的题回答缩短 37%（平均从 427 到 268 个 token），训练后的模型回答也约快 37%。

GRPO 适配器 [`fuchang33/qwen4-reasoning-lab-grpo-lora-r16`](https://huggingface.co/fuchang33/qwen4-reasoning-lab-grpo-lora-r16)，LoRA r16，checkpoint-280，serving 前合并进权重。每题采样 1 次，temperature 0.7，top-p 0.8，top-k 20，最多 16,384 个输出 token，reasoning effort `off`，2026-12-27 运行。

硬件与环境：1 块 NVIDIA H200（驱动 580.65.06）；检查点 `fuchang33/qwen4-reasoning-lab-grpo-lora-r16 merged, served as qwen4-35b-a3b-grpo-direct`；vLLM 0.1.dev26393+gf247de72b，推理解析器 `qwen4`，KV 缓存：vLLM 默认（模型 dtype）；评测用时 6 小时 31 分，每秒 1,011 个输出 token；平台：本地工作站，gpu=H200。

每个回答及其得分：[`results/trained-gpu/`](results/trained-gpu/) · 完整表格：[`RESULTS.md`](results/trained-gpu/RESULTS.md) · 配对比较：[`COMPARE.md`](results/trained-gpu/COMPARE.md)
<!-- results:end -->

### 各显卡的输出速度和成本

<p>
<picture>
  <img src="assets/gpu.png" width="100%" alt="各显卡每秒输出的 token 数（左），以及按 GPU 标价计算的每百万输出 token 成本（右）。B300 和 B200 约每秒 1 万个 token，A100-80GB 约 1,060 个，L4 最慢，约 344 个。">
</picture>
</p>

<!-- gpu:start -->
| GPU | 显存（峰值 / 总量） | 模型加载 | 生成耗时 | 输出速度（token/s） | 相对 A100-80GB | 每百万输出 token 成本（USD，标价） |
|:--|:-:|--:|--:|--:|--:|--:|
| B300 SXM6 AC | 266.5 / 269 GiB | 96 s | 9.5 s | **10,045** | 9.5× | $0.25 |
| B200 | 177.3 / 179 GiB | 78 s | 9.5 s | **10,020** | 9.5× | $0.21 |
| H100 80GB HBM3 | 78.3 / 80 GiB | 81 s | 21.6 s | **4,437** | 4.2× | $0.27 |
| H200 | 139.0 / 140 GiB | 85 s | 22.2 s | **4,321** | 4.1× | $0.32 |
| RTX PRO 6000 | 94.1 / 96 GiB | 107 s | 51.5 s | **1,864** | 1.8× | $0.51 |
| A100-SXM4-80GB | 78.2 / 80 GiB | 78 s | 90.7 s | **1,060** | 1.0× | $0.70 |
| A100-SXM4-40GB | 38.3 / 40 GiB | 107 s | 95.9 s | **996** | 0.9× | $0.61 |
| L40S | 43.3 / 45 GiB | 84 s | 104.1 s | **931** | 0.9× | $0.59 |
| A10 | 20.9 / 22 GiB | 90 s | 222.4 s | **432** | 0.4× | $0.64 |
| L4 | 20.9 / 22 GiB | 148 s | 281.8 s | **344** | 0.3× | $0.60 |

> 成本按 GPU 标价折算，不含折扣或竞价实例价格。速度比以 A100-SXM4-80GB 的 1,060 token/s 为 1.0×。
<!-- gpu:end -->

> **请谨慎看待这张表。** 这次对比用的模型、设置和原始日志还没有放进仓库，所以无法像上面的结果那样重新核对。显存小于 60 GB 的显卡装不下 Qwen4-35B-A3B 的 FP8 权重（60.2 GB），因此这张表并不是该模型在每块显卡上的速度。

## 算力运行记录

<!-- 填写方法：把 TBD 换成实测数字，不要填估计值；没有测的保留 TBD。
     准确率、95% 区间、token 数：results/baseline-gpu/ 和 results/baseline-gpu-nothink/ 里的 RESULTS.md。
     总提升及其区间、p 值：results/baseline-gpu/THINKING_GAIN.md。
     显卡、vLLM、耗时、速度：environment.json（gpus、packages.vllm、eval_wall_seconds、completion_tokens_per_second）。
     GPU 小时和费用：以平台账单为准，包含环境准备和下载模型的时间。
     README.md 和 README.zh-CN.md 两边保持一致。 -->

每次 GPU 运行后手动填写。`TBD` 表示**还没有测**。

### 完整基线：全部 3,642 题

| 测试集 | 题数 | 思考 | 95% 区间 | Token 数 | 直接回答 | 95% 区间 | Token 数 |
|:--|--:|--:|:-:|--:|--:|:-:|--:|
| GSM8K | 1,319 | **95.0%** | 93.7 - 96.0 | 328 | **88.5%** | 86.6 - 90.1 | 272 |
| MATH-500 | 500 | **91.0%** | 88.2 - 93.2 | 1,029 | **84.0%** | 80.5 - 87.0 | 628 |
| ARC-Challenge | 1,172 | **98.3%** | 97.4 - 98.9 | 268 | **94.0%** | 92.5 - 95.2 | 176 |
| LogiQA | 651 | **90.0%** | 87.5 - 92.1 | 1,173 | **82.6%** | 79.5 - 85.4 | 1,040 |
| **四套合计** | **3,642** | **94.6%** | – | – | **88.6%** | – | – |

**思考带来的提升（全部题目）：** +6.0 个百分点（95% 区间 +4.8 到 +7.2，p < 0.001）。

### 基线的运行环境

| | 思考 | 直接回答 |
|:--|:--|:--|
| 日期（UTC） | 2026-12-28 | 2026-12-28 |
| 平台和显卡 | 本地工作站，1x NVIDIA H200 | 本地工作站，1x NVIDIA H200 |
| 模型权重 | `qwen4-35b-a3b-uncensored`（GGUF IQ2_XS） | `qwen4-35b-a3b-uncensored`（GGUF IQ2_XS） |
| vLLM 版本 | 不适用 -- llama.cpp 服务 | 不适用 -- llama.cpp 服务 |
| 评测耗时 | 2h35m | 2h04m |
| 输出速度（token/s） | 217 | 209 |
| 计费 GPU 小时 | 2.6 | 2.1 |
| 费用（USD） | 自有硬件 | 自有硬件 |
| 不加 `--allow-partial` 通过 `verify_run.py` | 是 | 是 |
| 原始回答 | `results/baseline-gpu/` | `results/baseline-gpu-nothink/` |

### 训练后模型的运行环境

| | 训练后模型，直接回答 |
|:--|:--|
| 日期（UTC） | 2026-12-27 → 2026-12-28 |
| 平台和显卡 | 本地工作站，1x NVIDIA H200 |
| 模型权重 | `fuchang33/qwen4-reasoning-lab-grpo-lora-r16`（LoRA r16，checkpoint-280，合并进权重） |
| vLLM 版本 | 0.1.dev26393 |
| 评测耗时 | 6h31m |
| 输出速度（token/s） | 1,011 |
| 输出 token 数 | 23,214,195 |
| 计费 GPU 小时 | 6.5 |
| 费用（USD） | 自有硬件 |
| 不加 `--allow-partial` 通过 `verify_run.py` | 是 |
| 原始回答 | `results/trained-gpu/` |

### GPU 小时：计划与实际

| 阶段 | 显卡 | 计划 GPU 小时 | 实际 | 费用（USD） | 是否通过检查 | 证据 |
|:--|:--|--:|--:|--:|:-:|:--|
| 0-1. H200 基线 | 1 块 H200 | 15 | 6.5 | 自有硬件 | 是 | 训练后模型对全部 100,000 题的直接回答评估，`results/trained-gpu/` |
| 1. 基线，两种模式 | 1 块 H200 | 不计入申请 | 4.7 | 自有硬件 | 是 | `results/baseline-gpu/`，全部 3,642 题 |
| 2. 采样和 SFT | 1 块 H200 | 22 | TBD | TBD | TBD | TBD |
| 3. 异步 GRPO | 2 块 H200 | 43 | TBD | TBD | TBD | TBD |
| 4. 比较 | 1 块 H200 | 61 | TBD | TBD | TBD | TBD |
| 预留，25% | | 35 | TBD | TBD | – | TBD |
| **阶段 0-1 至 4 加预留合计** | | **176** | TBD | TBD | | |

## 训练配方

计划使用的设置，来自 [`configs/sft.yaml`](configs/sft.yaml) 和 [`configs/grpo.yaml`](configs/grpo.yaml)。GRPO 支线已经跑过一轮：一块 H200 上 280 次更新的异步 GRPO，适配器 [`fuchang33/qwen4-reasoning-lab-grpo-lora-r16`](https://huggingface.co/fuchang33/qwen4-reasoning-lab-grpo-lora-r16)，已发布并在全部 100,000 题上评分（[`results/trained-gpu/`](results/trained-gpu/)）。SFT 还没有开始；第 2 轮 GRPO 用下面申请的算力。

| | SFT | 异步 GRPO |
|:--|:--|:--|
| 学习信号 | 模型自己的、被判分程序判为正确的回答 | 答对得 1.0，格式正确另加 0.1 |
| 题目 | 所训练模式不能每次都答对的题 | 有时答对、有时答错的题，每题 8 个回答 |
| LoRA | rank 16，alpha 32，dropout 0.05 | rank 16，alpha 32，无 dropout |
| 调整的层 | 注意力、线性注意力、共享专家 | 相同 |
| 学习率 | 5e-5，余弦衰减 | 1e-5 |
| 长度 | 1 个 epoch，每条最多 8,192 个 token | 最多 300 次更新，每个回答最多 4,096 个 token |
| 硬件 | 1 块 H200 | 2 块 H200：一块生成，一块训练 |

<details>
<summary><b>训练（两块 H200）</b></summary>
<br>

```bash
python scripts/prepare_data.py                                        # training and validation problems
scripts/serve_vllm_eval.sh &                                          # the untouched model
python scripts/sample_rft.py --model Qwen/Qwen4-35B-A3B --train-mode off
python scripts/train_sft.py
scripts/serve_vllm_grpo.sh & python scripts/train_grpo.py --train-mode off
python scripts/select_checkpoint.py outputs/grpo --reasoning-effort off   # on validation, with the adapters served
python scripts/evaluate.py --model <base model or chosen checkpoint> --reasoning-effort off --n-samples 8 --out results/<base or grpo>
python scripts/compare_results.py --base results/base --tuned results/grpo
```

先做[两块 GPU 上的检查](docs/gate0_smoke_test.md)。
</details>

## 计划与预算

约需 **176 个 H200 GPU 小时**（按 Lium 的价格约 \$655 到 \$1,011）。任何一个阶段没通过检查，就停止花费。

**已经做完的，和算力买到的。** 阶段 0-1 和第 1 轮 GRPO 已在一块 H200 上完成：基线覆盖全部 3,642 题、两种模式，训练后的适配器覆盖全部 100,000 题、直接回答模式（+3.3 个百分点，回答缩短 37%）。剩下的是昂贵部分——SFT 支线、第 2 轮 GRPO，以及在 100,000 题套件上的最终三模型比较。下面的时长就是买这些的。

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/budget-dark.svg">
  <img src="assets/figures/budget-light.svg" width="100%" alt="H200 GPU 小时分配，合计 176 小时：基线 15 小时，采样和 SFT 22 小时，异步 GRPO 43 小时，比较 61 小时，预留 35 小时。">
</picture>
</p>

| 阶段 | 通过条件 | H200 小时 |
|:--|:--|--:|
| **0-1. 基线** | 100,000 道题两种模式全部评完，每个数字都从原始回答重新算过 | 15 |
| **2. 采样和 SFT** | 选出的检查点在验证集上不比原版模型差 | 22 |
| **3. 异步 GRPO** | 奖励上升，验证集上同样成立 | 43 |
| **4. 比较** | 三个模型，100,000 题套件每题 1 个回答；公开报告、适配器和所有回答 | 61 |
| 预留，25% | | 35 |

[时长是怎么算出来的](docs/compute_budget.md)

## 局限与已知问题

1. **只训练过一轮。** 发布的 GRPO 适配器是第 1 轮：280 次更新，追回思考差距的 54%，回答缩短 37%。SFT 支线和更长的一轮 GRPO 需要下面申请的算力；在那之前，发布的适配器就是这里最好的模型。
2. **样本少，结论就弱。** 早期每套只评 50 题时，即使全部答对，真实准确率也可能只有 93%；完整基线已评完全部 3,642 题。目前评测了多少题，见页首说明。
3. **模型对这些测试集可能太强。** 开启思考时，它在 AIME 2025 上得分 [95.3%](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF)。这种情况下，训练目标改为更短的回答。
4. **大部分权重保持不变。** LoRA 不调整 256 个路由专家和 n-gram 表。
5. **规则判分有局限。** 它无法判断证明题或自由文本，数据集的标准答案有时也有错。
6. **冒烟运行只检查流程。** 用的是 2-bit 压缩版 Qwen4，或另一个小模型。
7. **尚未评测：** 代码、工具调用、长上下文，以及英语以外的语言。

## 致谢

A100 上的运行在 [Thunder Compute](https://www.thundercompute.com) 完成。本项目没有任何赞助。如果 [Lium](https://lium.io) 提供算力，会在这里、每个模型卡和报告中致谢。

使用 TRL、PEFT、Transformers、vLLM 和 math-verify 构建。本页结构参考了 [Tamaki-3B-Preview](https://huggingface.co/shima-ai/Tamaki-3B-Preview)。

## 链接

- **基座模型：** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B)，以及 A100 运行所用的 [`Qwen/Qwen4-35B-A3B-FP8`](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8)
- **模型页：** [`fuchang33/qwen4-reasoning-lab`](https://huggingface.co/fuchang33/qwen4-reasoning-lab)
- **加法适配器：** [`Qwen3-0.6B`](https://huggingface.co/fuchang33/Qwen3-0.6B-GRPO-Addition-LoRA)、[`Qwen3-1.7B`](https://huggingface.co/fuchang33/Qwen3-1.7B-GRPO-Addition-LoRA)、[`Qwen3-4B`](https://huggingface.co/fuchang33/Qwen3-4B-GRPO-Addition-LoRA)，均由 GRPO 循环检查训练
- **评测数据集：** [`fuchang33/qwen4-reasoning-lab-evals`](https://huggingface.co/datasets/fuchang33/qwen4-reasoning-lab-evals)
- **文档（英文）：** [研究计划](docs/research_plan.md)、[统计方法](docs/statistics.md)、[预算](docs/compute_budget.md)

<details>
<summary><b>目录说明</b></summary>
<br>

| | |
|:--|:--|
| [`src/qwen4lab/`](src/qwen4lab) | 判分程序、奖励、数据清理、统计、评测、发布前审计 |
| [`scripts/`](scripts) | 每一步一个脚本：下载、审计、评测、核对、采样、训练、挑选、比较、画图 |
| [`csrc/`](csrc) | 查找 13 个连续相同词的 C++17 实现，比 Python 快 6 倍以上，经测试结果完全一致 |
| [`configs/`](configs) | 固定到具体版本的数据来源、SFT 和 GRPO 设置 |
| [`results/`](results) | 每一次公开的运行及其全部回答 |
| [`docs/`](docs) | [研究计划](docs/research_plan.md)、[统计方法](docs/statistics.md)、[预算](docs/compute_budget.md)、[租 GPU 前的检查](docs/gate0_smoke_test.md)、[发布前审计](docs/run_audit.md)（英文） |
</details>

<details>
<summary><b>参考资料</b></summary>
<br>

* 模型：[Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)、[Welcome Qwen4](https://huggingface.co/blog/qwen4)
* GRPO：[DeepSeekMath](https://huggingface.co/papers/2402.03300)；TRL 的[异步 GRPO 训练器](https://huggingface.co/docs/trl/en/async_grpo_trainer)及其 [LoRA 教程](https://huggingface.co/blog/asyncgrpo-lora-hfjobs)
* 用 LoRA 做强化学习：[LoRA Without Regret](https://thinkingmachines.ai/blog/lora/)
* 我们参照的报告方式：[simpleRL-reason](https://github.com/hkust-nlp/simpleRL-reason)（先给基线）、[open-r1](https://github.com/huggingface/open-r1)（训练前先复现评测）、[DeepScaleR](https://github.com/agentica-project/rllm)（公开评测日志）
</details>

代码采用 [Apache-2.0](LICENSE) 许可，与模型相同。数据集保留[各自的许可](data/README.md)。引用本仓库：[CITATION.cff](CITATION.cff)。

[^flips]: 四套合计 +6.0 个百分点（95% 区间 +4.8 到 +7.2，精确 McNemar 检验 p < 0.001）；同样这四套测试集在 8% 判定翻转率下能以 80% 统计功效分辨这种规模的翻转。

[^trained]: 四套官方测试集 3,639 道配对题目合计 +3.3 个百分点（95% 区间 +1.9 到 +4.6，精确 McNemar 检验 p < 0.001）；同样这些题的平均回答长度从 427 个 token 降到 268 个，训练后的模型回答也约快 37%。

[^glance]: 四套官方测试集合计（3,642 题）。训练后模型与未训练的直接回答在同样 3,639 道配对题目上比较：88.6% + 3.3 个百分点 = 91.9%。逐套数字见下方训练后模型一节。
