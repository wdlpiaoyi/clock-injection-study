# Evidence guide · 证据字段

[Overview](README.md) · [中文报告](REPORT.zh-CN.md) · [Tables](TABLES.md) · [Offline entry point](REPRODUCE.md)

These are **reduced records from completed runs**. Counts of rows below describe this export. A row may describe a whole decoding batch, a single decision, or an aggregate. Files are UTF-8 JSON or one JSON value per line. Indices start at zero. SHA-256 is computed on the stored bytes. No held-out labels are supplied to the free decoder.

这是留存结果的精简版。程序从配对合格标记、普通题交叉计数和局部响应记录复算门槛与主表。逐票记录和可解码词元编号已移除，无法重新投票、判定原文语义或重做显存字节检查。

## Primary comparisons · 主对照

Files [J](evidence/J.jsonl) and [L](evidence/L.jsonl) group records by `arm`, `table` and `layout`. J has 1,408 rows (22 × 8 × 8). L has 576 (18 × 4 × 8). J includes both native references and NC, SC, MC, NG, MG. The L replay comparison includes both references and MC, MG, RC, RG. Later exploratory variants are outside these panels. The same M endpoints appear on both sets.

- `idle` ignores the signal. `oracle` uses explicit contexts for the current state on the unadapted model. Neither is an additional training start. The idle arm has no three-way fixed probe. The machine-readable result uses a structural zero and the printed Markdown table uses a dash.
- For trained arms the letters denote objective or intervention, course, and start. N adds direct cross-entropy at forks. M adds the assignment term. S changes first-pass instruction order on C with loss N. R increases ordinary replay in the last pass of M. Start a is 84031 and each subsequent letter increments by one.
- The first half of the table indices are person relations, the rest places. The three layout letters mean report / directory (`r/d`), subject / date grouping (`s/d`), then future date first / last (`f/l`, state orders `301/013`). For example, `rsf` asks for prose with the source grouped by subject and tomorrow first.
- States 0, 1, 3 select today, yesterday, tomorrow. A plan gives the successive readings, including the initial one. The 13 lanes are `0 1 3 01 03 10 13 30 31 131 313 1313 3131`. Dropping the first three gives the order of the ten changes. Dropping the final character of one plan gives its comparison plan. For example, `1313` is paired to `131`, which in turn is paired to `13`. Comparisons share responses.
- There are 832 free responses per J row of the [results table](TABLES.md), 416 per L row. Fixed probes are separate supplied prefixes. The two counts of ten per layout refer to different experiments.

|Field|Meaning|
|---|---|
|`fixed`|Ten triples in probe order, empty for idle. For states 0, 1, 3, encode the full-vocabulary top token by which target it matches. A dash means none. Both active states are correct if the triple ends in `13`.|
|`both`|Ten bits in change order. Each is 1 if both the changed answer and its comparison passed the original end, structure, fact and applicable semantic checks. No individual ballot or separate reply grade is supplied.|
|`matched`|Ten flags. The final event was reached and the two histories agree up to it.|
|`reread`|The old-state read at that position reproduces the comparison token.|
|`eligible`|Histories match, the prefix and preceding facts pass, and the comparison's current fact is correct.|
|`choice`|C for the new target, O for the old one, T for the third, dash for unassigned. The classification alone says nothing about earlier facts.|
|`local`|Eligible with the updated fact correct.|
|`lag`|Null unless delivered. Otherwise [first token divergence, full value visible], counting predictions from 1 after the event.|

For a pair to be delivered, every change through the final one must pass `local` and `reread`. The last pair must also have a 1 in `both`. The history checks are calculated separately. Recounting walks the plans in order. It checks the result against the presence of latency data, then checks aggregates against [J ledger](evidence/J_ledger.json) and [L ledger](evidence/L_ledger.json). Ledger fields are [fixed count, delivered count, control pass, retention pass, joint pass]. The [report](REPORT.md) gives the thresholds.

[J ordinary](evidence/J_ordinary.json) and [L ordinary](evidence/L_ordinary.json) contain a contingency table per arm and task type against the shared `native` reference. The count order is [both passed, only native passed, only adapted passed, neither passed]. J has one group of 24 model-graded questions. L has two groups of twelve, exact answers first and model-graded responses second. All passes required actual termination. Native passes are cells one and two combined. Adapted passes are cells one and three combined. The first cell is the retained count.

The historical judging protocol requested GLM-5.4, MiniMax M4 and DeepSeek Flash in that order, on anonymous material. These are requested routes, with no claim of independently verified serving revisions. Semantic acceptance required at least two positive votes out of three. Identical graded combinations could reuse votes. The source ballots, reviewer identities per item and explanations are omitted. No reviewers were called to prepare this package.

**中文速查。** 固定列的三个位置依次代表 0、1、3 档，各记录全词表首选对应的目标。末两位是 13 才算双档正确。动态计划从初态往后读，删去末位就是旧支。同一题面上的对照会复用答稿。`local` 看当项，完整交付还须逐次通过旧档重读，并且两篇均合格。`both` 表示两篇回复分别满足验收要求，涉及语义的部分在原实验里取模型多数票。普通题依次给出两边都过、仅原生过、仅适配后过、两边都没过的数量。J 合计 24 题，L 分十二道精确题和十二道开放题。第一格就是保住的题数。

## Comparisons and costs · 交集与成本

|File|Unit and interpretation|
|---|---|
|[common](evidence/common.jsonl)|843 [start, J table, layout, plan, consumed output length] rows with matching four-way histories and old-read agreement in NG versus MG. Further restrict to both eligible before calculating the conditional result. Equality was checked on the full records before reduction.|
|[scores](evidence/scores.jsonl)|160 J probes on table 0, `rsf` only. Ten positions for each of 16 N/M endpoints. `choice` is the three-state selection code, `logp` a 3 × 3 subset of full-vocabulary log probabilities, `tv` the recorded total variation distance between active distributions. Only the loss arithmetic can be replayed, without reconstructing full distributions or vocabulary IDs.|
|[training](evidence/training.json)|Runtime and 28 endpoint records. `initial`, `order` and `checkpoint` identify starting parameters, teaching order and final checkpoint by digest. `start` is the first completed update count, 0 or 162. `last27` gives triple hits out of 16 per training step. `seconds` and `peak_MiB` refer to the recorded run. For the selected J conditions each `batch_ms` entry is [steps, total milliseconds]. Divide totals by total steps.|
|[cache](evidence/cache.jsonl)|32 [set, arm, case index, observations] rows, four selected cases for each audited endpoint. `steps` is sequential steps, `slots` includes all 13 lanes, `tensors` counts 66 persistent tensors per step. `changed`, `meta` and `hidden` check content, metadata and hidden differences. `strict` counts extra checks and `unsafe` counts violations. `different_vocabularies` and `different_greedy` concern repeat reads, not the ability to respond to different states.|

The `transfer` group in [bridges](evidence/bridges.json) covers six selected recipient–donor pairs in both directions on L. The first three characters name the recipient backbone, the next three the readout donor. Each of 32 rows is [table, layout, ten fixed dual flags, ten local flags, ten delivered flags]. The latter two use the plan order above. The recorded gate decisions are checked against the reconstructed counts. The twelve directions were chosen using J results. They are outside the main L replay comparison.

## Position diagnostics on reused L · 词元位置

- [unique](evidence/unique.jsonl) has 1,536 rows [arm, case index, plan, variants]. A null means the original comparison was ineligible. Otherwise the two variants are a late switch and a retraction after the first word. Each records [intended four states, observed four values, ended, strict pass].
- [order](evidence/order.jsonl) has 768 rows [arm, case index, source word, earlier state, early triple, late triple]. The source word is the distinguishing word chosen from the original first or last word. It is moved between positions using the same target IDs. The 32 cases per arm combine 16 paragraph layouts with two choices of source word.
- [stem](evidence/stem.jsonl) has 128 paragraph rows. `layout` omits the fixed `r`. `constant` records three static results. `original` and `early` record the six single-change results before and after introducing the shared first word, at the original trigger. `late` uses `01 03 13 31`. Each entry is null for no trigger, or [consumed length, comparison choices, changed choices, equal prefix with early run, strict pass, recovery offset or null]. A recovery offset locates the third item's first fact token.
- [case](evidence/case.json) represents table 0, layout `sf`. The shared prefix flag is a pre-export observation. Each trajectory retains the length, initial and current state, next selected option, four observed value codes and end status. The two runs differ in course and start.

这些材料已揭盲。缺少原始合格支、未到触发点、前项错误、旧支错误、沿用旧值和用了第三值应当分开。后两项恢复也不能补回当项错误。文件内的布局编号只在对应实验内有效。

## Earlier rounds · 前期记录

- [clock](evidence/clock.jsonl) contains 96 selected real and frozen clock runs from the two models. `item` identifies one of three capital questions. `delay` is pause or spread, `extra` is inserted seconds, `seconds` is the deadline. `prefix_match_length` records how many initial output tokens matched the specified seven-token opening. Matching was checked before export. `at_resume` records the supplied digit at the next prediction. `finish` is elapsed decoding time and `eos` indicates actual termination. Outcomes are route, stop or other. Success before a deadline also requires termination on time.
- [binding](evidence/binding.json) contains a two-gauge history comparison, a separate final residual trace and twelve bursts. In the history trace `logits_equal` compares direct writes with the temporary overlay for the **same** readings. `history` compares the overlay with a different past. The phase trace records whether the top token changed. The burst entries store versions at three reads and whether selection was committed.
- [bridges](evidence/bridges.json) links the intermediate experiments. `brief` gives [hits, attempts] by split, method and plan. `songs` contains eight documents × three endpoints (native, tour A, tour B) × four venue flags. `compose` aggregates the same two-start intersection by document and by action. `starts` lists 64 counts out of ten per development setup. In `bc` the initial weights come from b and the curriculum from c. `H` records [fixed, delivered, ordinary, kept, native, control checks] per R9 condition. `order` groups the final 27 training-step counts by R10 start and P/M/L/B (original blocks, reversed block order, reversed within each block, both). These are selected historical summaries. They cannot reconstruct every trial.

## Provenance · 证据链

[Model files](evidence/models.json) lists upstream revisions and local file digests. [Source anchors](evidence/sources.json) records 36 selected input hashes, hashes of the local R3–11 archive manifests and group fingerprints. For each group the fingerprint is the SHA-256 digest of a UTF-8 JSON object mapping project-relative names to lowercase file digests, with sorted keys, no extra spaces, no ASCII escaping and no final newline. Groups may share files. The earlier R1 and R2 records were checked directly. They do not carry the same archive guarantees.

The full inventory, export tools and source files remain outside the package. A reader can verify the bundled [manifest](SHA256SUMS), recompute the reduced results and later compare any disclosed source against an anchor. The anchors alone cannot verify omitted material, provide a trusted timestamp, prove authorship or establish that any run occurred.

哈希分三层。包内清单核对交付字节，来源摘要将部分输入绑定到具体版本，分组摘要供将来与原件清单比对。精简包未附完整原始清单、模型权重、原答卷和主观评语，读者不能仅凭摘要验证未公开的原件。
