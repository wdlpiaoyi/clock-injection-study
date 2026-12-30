# Recount the snapshot · 离线复核

[中文概览](README.zh-CN.md) · [Report](REPORT.md) · [Data fields](DATA.md) · [Complete panels](TABLES.md)

## Start here · 从这里开始

Extract the whole archive. From the directory containing `verify.py`, use Python 3.10 or later with assertions enabled. These commands read local files only, with no installation, downloads or model execution. They work in PowerShell and POSIX shells where `python` names the interpreter.

```sh
python -B verify.py
python -B verify.py --case
python -B verify.py --tables
python -B verify.py --scores
python -B verify.py --json
```

The first command checks each file in [SHA256SUMS](SHA256SUMS), rebuilds the counts and tests agreement with the two stored ledgers. The other commands run the same checks before printing one view. The last two produce JSON. Standard Python with the site module disabled is sufficient, for example `python -I -S -B verify.py`. Do not use `-O` or `PYTHONOPTIMIZE`. Keep text in UTF-8 with LF line endings. If a file fails a digest check, restore it from a verified copy.

**中文。** 整包解压，在 `verify.py` 所在目录执行。五行依次输出主要复算、同前文个案、两卷全表、已存分数上的两种附加损失、完整复算结果。只用 Python 标准库，无需模型或联网。断言不能关闭。若清单不符，先查解压和换行转换，勿以自行重签清单代替核验。包内清单能发现字节变化。真实性需另有可信的包外摘要。

## Checkpoints for the reader · 预期读数

|Check|Expected result|
|---|---|
|J, delivered pairs in G|NG [0, 0, 0, 0] and MG [612, 620, 604, 0], each out of 640|
|J, joint criterion|NCd alone among 20 trained endpoints|
|L, joint criterion|MCd, MGa, MGb, MGc, RCa, RCc, RCd, RGb, RGc|
|Selected transfers, 12 directions on L|9 pass fixed probes, 3 pass full control|
|Position, dual fixed choice|671/768 with the distinguishing word first, 180/768 with it second|
|Late change on shared first word|31 complete successes in 512 planned comparisons, 196 eligible|
|Persistent tensors|56,694 J and 16,368 L comparisons, zero reported differences|

The default output and `--json` also split the four shared-word plans by what happened on the late path. Under `diagnostics.timing`, cells count [both passed, early only, late only, neither]. The rows are `aligned` [31, 0, 0, 329], `different_prefix` [0, 0, 0, 4] and `not_reached` [0, 63, 0, 85]. All 512 planned comparisons stay in the denominator.

默认输出和 `--json` 的 `diagnostics.timing` 会按晚改路径拆分这 512 对。每行依次为同过、只早改过、只晚改过、同败。63 对只早改过的例子都落在未触发一行。

### Read one trace · 读一条轨迹

With `--case`, the first field is the state whose option the very next token selected. The four digits that follow describe the four observed values in item order. Both models had consumed the same eleven generated tokens. That equality was checked before reduction. Follow the codes in [case.json](evidence/case.json) back to table 0 and layout `sf` in [stem.jsonl](evidence/stem.jsonl).

The three synthetic names share a first word. A switch after that word should change the surname. The codes 0, 1 and 3 stand for the options belonging to today, yesterday and tomorrow. The codes are task labels and carry no vocabulary IDs.

下表每格先写紧接更新时选中的档位，再写四项各自的值来自哪一档。0、1、3 分别代表今天、昨天、明天。原始记录已核对 11 个词元的前缀完全一致，包内只留长度和核对结论。

|Endpoint|Hold 0|Change 0 → 1|Change 0 → 3|
|---|---|---|---|
|MCd|0 · 0000|1 · 0111|3 · 0333|
|MGb|0 · 0000|0 · 0011|0 · 0033|

两份模型都已在零档写完第一项，并写到第二项姓名的共享首词。MCd 的下一词随状态改变。MGb 三次都选了同一旧姓，后来两项却都按新档写对。不同权重的这一个例子不证明课程或种子具有单独因果作用。四位数字是被选中值的代号，模型实际按完整词表生成。

### Replay the loss arithmetic · 损失复算

For the 160 recorded J probes in [scores.jsonl](evidence/scores.jsonl), `--scores` gives [extra N loss, extra M loss, coded greedy choices] by arm and probe. N is mean negative log probability on the diagonal. M normalizes over the six column permutations of the three targets, using the identity assignment as correct and dividing by three. Subtracting a constant from a row preserves M, so the stored log probabilities suffice. The verifier cross-checks the encoded choices against the fixed choices and verifies the loss inequality on each row. These are held-out scores, with no weight updates.

The inequality `0 ≤ M ≤ N` assumes three pairwise distinct target IDs. All 160 probes met this condition before export. With distinct targets the six assignments are disjoint outcomes of three independent draws, so the sum of their probability products is at most one. The reduced data omit the IDs and cannot independently establish distinctness.

`0 ≤ M ≤ N` 的前提是三个目标词元编号两两不同。导出前已核实 160 个探针均符合这个条件。精简包没有原始编号，无法单独复查互异性。这里用留存分数核查附加损失的计算，不能反推梯度、复现优化器轨迹或用这一个布局评估泛化。

## Model and runtime record · 历史实验环境

|Scope|Recorded configuration|
|---|---|
|Main R11 base|[Qwen/Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B/tree/2fc06364715b967f1860aea9cf38778875588b17) · `2fc06364715b967f1860aea9cf38778875588b17`|
|Earlier comparison base|[Qwen/Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B/tree/15852e8c16360a2fea060d615a32b45270f8a8fc) · `15852e8c16360a2fea060d615a32b45270f8a8fc`|
|Recorded main environment|Python 3.14.7, PyTorch 2.16.0+cu135, CUDA 13.5, Transformers 5.27.1, bfloat16, one NVIDIA GeForce RTX 4060 Laptop GPU|
|Main training|Three passes, 243 updates, four task examples per update, padded width 172. Backbone low-rank learning rate 0.0005, readout rate 0.003, AdamW, weight decay 0.01, gradient norm cap 1.|
|Ordinary replay|Coefficient 0.3. R resumes M at update 162 with the recorded optimizer state and raises the coefficient to 1 for the final pass.|
|Main test|Full-vocabulary greedy decoding. 13 lanes per free batch. Up to 100 generated tokens for the changing-state task, 256 for ordinary responses. No punctuation repair or forced close.|

The [model inventory](evidence/models.json) records hashes of the weight shard, configuration, tokenizer, tokenizer configuration and upstream license for each base. The [training record](evidence/training.json) identifies specific endpoints. Older experiments have their own tasks and runtime histories. The above environment describes the main study, not a universal requirement.

## Reproducibility boundary · 能复核到哪里

The audit rebuilds totals, intersections, assignment arithmetic and decision rules from reduced observations. Some fields, such as joint response validity, ordinary pass intersections, prefix equality and hardware comparisons, are recorded observations. Re-evaluating them would require the full texts, inputs, traces, code and model artifacts. The snapshot does not reproduce model runs, regrade text, verify raw device tensors or reconstruct all earlier experiments. It supplies no training or deployment entry point.

本包面向结果复算。提示、全部轨迹、模型和断点、原始评分说明及训练程序均未随包提供。能复核的是从精简记录到结论的路径。第三方尚不能只靠这份包重新训练、重新生成或独立复查所有上游判断。

Individual reviewer decisions have been omitted. The recount takes joint answer validity and ordinary contingency counts as inputs. It cannot recompute a majority from the ballots. See the [field definitions](DATA.md) for the reduction.

逐票记录、可解码编号和姓名片段未随包提供。程序从两篇答卷共同合格的标记及普通题交叉计数继续计算，无法复算单份答卷的模型多数票。
