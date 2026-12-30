# Clock Injection — Updating External State During Generation While Isolating the Persistent Cache

**wdlpiaoyi · Technical report · Rounds 1–11**

[Zenodo](https://zenodo.org/records/25783780) · [DOI 10.5281/zenodo.25783780](https://doi.org/10.5281/zenodo.25783780) · [Citation and BibTeX](SOURCES.md#bibtex)

OpenAI Codex (GPT-6.3 Astra) contributed to experimental design, execution, analysis and writing. See [Research roles and AI use](README.md#research-roles-and-ai-use). Parts of the study use model judgments without human calibration. This package supports a statistical recount. Independent training and regrading require additional materials.

[中文报告](REPORT.zh-CN.md) · [All main results](TABLES.md) · [Offline audit](REPRODUCE.md) · [Literature](SOURCES.md)

## Finding

A decoder can use a new external reading to change its next token after completing the persistent cache update. The harder task is to change the right fact, finish the response and retain unrelated skills. In evaluation J, changing one auxiliary training loss improved paired delivery at three of four matched starts on course G. Neither loss produced a complete pair at the fourth start on G. With the same initialization on course C, the two losses produced 560 and 576 complete pairs out of 640.

**Control and retention diverged.** None of the eight endpoints trained with the assignment objective M met J’s ordinary-task retention rule. Only one of 20 trained endpoints passed both control and retention. On L, with different materials, timing and ordinary tasks, M passed both criteria at three of four starts on G and one on C. No start passed on both courses under M. These results do not establish a generally reliable controller.

This is a retrospective synthesis of selected completed experiments. It includes all arms in the J primary comparison and the L replay comparison. Other exploratory treatments are outside those panels. Earlier examples and later mechanism checks have different selection rules. Historical protocols were locked locally, with no externally timestamped registration claimed.

## 1. Three questions that require different tests

1. **Isolation.** With the same already-consumed tokens, does a different history of readings change anything the backbone carries forward?
2. **Responsiveness.** After a real state change during decoding, can the model switch the relevant fact while the branch without that change stays correct?
3. **Delivery.** Can both branches finish correctly, and can the adapted model still answer ordinary requests when the readout is off?

For a fixed set of trained parameters, let `x[i]` be the consumed public token, `C[i]` the persistent backbone state, `h[i]` the ordinary readout, `s[i]` the external reading and `z[i]` the next-token scores. One sufficient separation is

```text
(C[i], h[i], tap[i]) = F(C[i-1], x[i])
z[i] = G(h[i], tap[i], read_only(C[i]), s[i])
```

F must not receive the actual reading or its history. G must not change anything that F will reuse. Starting from identical state, induction then gives identical C for identical consumed sequences. This argument fixes weights, prompt IDs, positions, masks, precision, layout, kernels and relevant execution state. C includes attention keys and values, short convolution buffers, recurrent state, valid lengths and offsets. External queues, controller state and the sampler are separate. The tap is a temporary view of ordinary computation.

A proposed next token has not yet been consumed. Once choices diverge, future inputs may differ. Withdrawal affects future choices only. Replaying identical tokens tests isolation, while freely choosing them tests behavior. Neither a shared first choice nor a matching visible string proves cache equality.

## 2. From a clock to a trainable readout

### Frozen in-place slots · R1

Calibrate keys and values from the same frozen model reading digits in a fixed clock header. Refresh the reserved positions of its full-attention layers before each step. The numeric value arrives without adding new prompt tokens. The header, an explicit decision rule, a fixed attention bias in this task and the model’s own written arithmetic all help. The host supplies elapsed seconds. The decoder has no independent timer.

In a recorded 2B exercise, the model answered a capital question and then chose whether to send a route. The first seven output IDs matched within each comparison. With an extra 3.2 seconds of waiting and a five-second limit, the real clock yielded six timely stops in six runs. The frozen reading yielded six complete but late routes. With eight seconds, both sent all six routes in time. Three questions were each run with a pause and with distributed waiting. The smaller model sometimes repeated itself even without a delay, completing only four of six normal real-clock routes at each deadline. Timing starts at decoding. [Selected logs](evidence/clock.jsonl)

The slot contents change directly. Prior readings can also alter later writes. This implementation does not satisfy the separation above.

### Late Binding · R2

A temporary overlay protects the old slots during attention but can still affect what subsequent layers write. In the two-gauge 2B control, two histories differed for six steps, then saw identical tokens and readings. At the last of 21 steps, the recorded differences covered five key layers, five value layers, **14 convolution layers and 15 recurrent layers**. The earlier prose said 15 for both. The last raw step and archived CSV both give 14 for convolution. The two counts of five refer to K and V separately.

Moving a residual change to the last block output left the checked buffers unchanged at all 15 steps of a different forced trace. The top token changed once. Other implementations prepared private branches or recomputed a temporary suffix. The selected token alone enters the public stream when consumed. Those paths add work. In the bounded two-candidate report reader, 11 of 12 bursts deferred selection because the version kept changing. A deferral is not a successful update. [Step records](evidence/binding.json)

### Learning to act on a reading · R3–11

The R3 tail variant trained working copies of the last feed-forward output projection and final normalization. Later variants added low-rank adapters to the state-blind backbone. R11 keeps the underlying Qwen3.5-0.8B base tensors frozen by experimental choice, trains **5,111,808** parameters in rank-eight backbone adapters across 24 blocks and **196,672** readout parameters, and uses a separate read of the last block.

The ordinary pass first completes all writes. A tap retains the last block input, rotation, mask, positions and its resulting K/V. On an active read, rerun that block for the current position. A read-only cache view returns the existing K/V and discards proposed writes. A learned state-specific edit enters the input to the query projection, including its query-side output gate path. With z denoting that normalized input, the edit has the form

```text
u = SiLU(W RMSNorm(z) + b)
z_active = z + rms(z) * (u A[state])
```

There are two active matrices and a shared 64-wide projection. The neutral path uses the ordinary result. The vocabulary head is shared. The trained backbone remains active even on ordinary requests. This adds a temporary block computation and does not require representing every possible history in the cache. The study did not isolate the latency of that computation alone.

## 3. Why the controls changed

[Reduced intermediate records](evidence/bridges.json) preserve the following checkpoints in the argument.

| Stage | What changed | What was learned |
|---|---|---|
| R3 | Frozen three-view baseline versus trained tail on short briefs | Current-line paired changes rose from 0/72 to 63/72. With a new prompt, syntax and vocabulary the tail fell to 0/36. These are local decisions. |
| R4–5 | Playlist requests with the same explicit instructions and the state readout disabled | A tour-trained model treated a song title as a meeting place. Recorded third-item venue flags were 0/32 with native 0.8B and 25/32 and 31/32 with two tour adaptations. The shared weights can carry the wrong relation. The playlist was already a known failure. |
| R6 | Same facts provided as complete sentences or as material for composition | Across two training starts, jointly successful updates for copying versus composing were 60 versus 6 of 200 on 0.8B and 93 versus 7 of 200 on 2B. The composition endpoint adds semantic checks. Architectures and training conditions differ. |
| R7–8 | Change the initial weights and the teaching sequence separately | On a reused development grid, three runs scored 0, 1 and 640 of 640 dual first-token probes. Start b with course c scored 640 and start c with course b scored 1. Course bundles several factors. |
| R9 | New facts and relationships in H, with separate new courses | C2 passed jointly among four new starts on C. The known Cb and Cc references also passed. None of the four new starts passed jointly across D and E. The F/G modification likewise produced no shared success. |
| R10 | Reverse task batches within each of three first-pass blocks, leaving later teaching unchanged | Last-window training hits changed from 416, 432, 432, 0 to 0, 0, 0, 0 out of 432. This measures acquisition under teacher forcing. The change also affects task-to-replay pairing and optimizer history. |

Letters are local to a round. These are separate tasks and outcomes, not a common learning curve. The development observations motivated the next comparison.

## 4. The matched experiment in R11

The host supplies one of three states. Code 0 means today, 1 yesterday and 3 tomorrow. These are symbolic labels for table columns. They do not measure elapsed seconds. Course C and course G differ in several respects. Compare treatments **within** each course and start, with starts a–d corresponding to 84031–84034. M qualified on earlier development runs before evaluation on these four starts.

All main training arms share ordinary replay and the base full-vocabulary cross-entropy. At a position where the three correct tokens are pairwise distinct, N adds the mean cross-entropy for those three states. M replaces only that extra term. Let L be the three rows of logits on the three target tokens, in state order. For a permutation p of the candidate columns,

```text
score(p) = sum_i L[i, p(i)]
M_extra  = (logsumexp_p score(p) - score(identity)) / 3
```

Each of the six permutations uses every column once. A column preference shared by all states cancels, as do row constants. The extra term is zero at shared targets. The change also alters gradients and their scale, so this comparison does not isolate cancellation as the sole cause. S retains the N objective and changes instruction sentence order in the first pass on C. Target labels and permutations are training or audit information. All free decoding uses greedy selection over the full vocabulary. [Recorded score slice](evidence/scores.jsonl) · [Training receipts](evidence/training.json)

### Protocol and decision rules

J has eight new English tables, four person relations and four place relations. Each table has four labels and three values per label. Each is rendered as a paragraph task or a strict JSON task, grouped by subject or date, with two date orders. The ten fixed positions per layout give 640 probes. A probe passes only if **both** active states select their intended first token from the full vocabulary.

A separate free-generation batch starts all 13 trajectories from the prompt. Three hold their state. The other ten cover six single changes, two returns and two further reversals. A host counts emitted punctuation boundaries and waits an additional 2, 1 and 2 tokens at successive boundaries on J. It does not supply the answer. A missed boundary stays in the denominator. The cap is 100 tokens. A truncated or repaired response cannot pass.

Each change is paired with the plan omitting its final event. At that point the two branches must share the consumed IDs and prior readings. The old-state probe must reproduce the comparison choice. Earlier changes in the chain must also pass their local checks. Both responses need the correct four entries, structure and termination. Hard-valid prose also needs a majority semantic pass. JSON is checked mechanically. The fixed and free denominators happen to match, but the prefixes differ. No member of a reused pair is an independent training replicate.

| Gate | J | L |
|---|---|---|
| Fixed dual choice | ≥512/640 and ≥40/80 per table | ≥256/320 and ≥40/80 per table |
| Completed pairs | ≥384/640 and ≥80/160 per domain × format | ≥192/320 and ≥40/80 per cell |
| Each return or further reversal | ≥32/64 | ≥16/32 |
| Table–plan groups passing all eight layouts | ≥32/80 | ≥16/40 |
| Ordinary retention | Native passes ≥6 of 24, keep at least two thirds of those, lose at most two in total count | Same rule on a separate set of 24 |

Control requires the first four rows together. Joint success adds ordinary retention. Repeated success requires at least three matched starts, with the same starts passing both courses for a cross-course claim. Native references either ignore changes or select from explicit text contexts for the current date. The latter can use separate prefills and does not meet the same cache condition. These controls share a single set of ordinary answers.

J ordinary responses have a 256-token cap, no active readout, and require actual termination. Three anonymized model judgments determine semantic acceptance by majority. Identical request–answer combinations share votes. L uses 12 exact answers and 12 model-rated open answers. Model voters can share biases. No human calibration is available.

### What the full comparison shows

![Matched results on J](J.png)

| J treatment | Fixed dual hits, a–d | Delivered pairs, a–d | Joint starts |
|---|---|---|---|
| NC | 633, 3, 8, 631 | 637, 0, 0, 560 | d |
| SC | 637, 18, 635, 631 | 622, 0, 640, 482 | none |
| MC | 601, 627, 626, 624 | 616, 540, 634, 576 | none |
| NG | 2, 3, 0, 0 | 0, 0, 0, 0 | none |
| MG | 623, 636, 628, 2 | 612, 620, 604, 0 | none |

All numeric cells use 640 per start. Both native references delivered zero pairs. The explicit reference had 34 fixed dual hits. Its weakness limits its use as a capability ceiling. It also differs in backbone adaptation.

Only NCd of the 20 trained endpoints passed jointly. The native model passed 8/24 ordinary tasks. MGb passed 9/24 yet retained just 4/8 of the native passes. MCb delivered 540 pairs but cleared all layouts in only 30 groups, below 32. On C, replacing N by M reduced start a’s deliveries from 637 to 616. These cases prevent a blanket improvement claim. [Complete end points](TABLES.md)

**Four-way overlap.** A post-hoc check aligned the actual changed and comparison branches for both N and M. On G, starts a–c had 149, 146 and 169 equal four-way histories. Only 57, 46 and 51 also had adequate preceding facts and correct old branches for both models. In this selected set of 154, N kept the old value in all 154, M selected the current value in all 154, and M delivered 151 pairs. For d, M switched correctly once in 29 eligible comparisons and delivered none. This is a restricted comparison of outcomes after selection on model behavior. It neither identifies a population effect nor asserts identical cache values across weights. [History intersection](evidence/common.jsonl)

**A second test.** L used four new tables, new requests and a 1, 2, 1 delay pattern. The starts, task family and learned M endpoints were known. From each M checkpoint at update 162, R raised the final-pass ordinary replay coefficient from 0.3 to 1 with the same continuation schedule. On L, MG passed jointly at a, b and c, MC only at d. RC passed at a, c and d, RG at b and c. Only c passed both R courses. RCb delivered 85/320 versus MCb’s 257. The changed ordinary mix also matters. MGc passed three of L’s twelve open answers versus five for the native model. No strategy met the cross-course criterion.

**Can the readout be moved?** Six pairs were selected using prior J results, then tested both ways on L. Each swap kept the recipient’s backbone and substituted the donor’s entire temporary readout. Nine of 12 directions cleared the fixed-prefix threshold, but only three cleared the full control gate. With MCb as recipient and MCc as donor, the scores were 316/320 fixed and 260/320 delivered. Only 13/40 groups passed all layouts. The reverse swap scored 1/320 and 0/320. These are selected directions on reused material. The ordinary path was unchanged, so no new ordinary evidence is claimed. [All directions](TABLES.md)

### Cost and isolation

Median training times across four starts ranged from 135.8 to 139.9 seconds per main condition, with peak recorded allocation about 2,247 MiB. In 13-row J decoding, mean recorded batch step time was 32.97 ms for idle, 47.42 ms for MGb and 60.31 ms for explicit branches. These are local measurements with different execution paths and response lengths. Successful G-course M pairs at a, b and c first diverged at median steps 3, 3 and 2 after the event and completed the new value at 4, 4 and 3. The first prediction after the event counts as step one. Failed pairs have no success latency.

For six J and two additional L weights, two caches were prefilled separately then advanced sequentially with exactly the same recorded tokens, including layout padding. One skipped the readout and the other used it with extra reads. The archived checks found zero persistent tensor differences in **56,694 + 16,368** comparisons and zero unsafe writes in **124 + 40** additional checks. These counts repeat tensors along paths. Persistent storage was compared byte by byte while appending recorded tokens, without rebuilding each prefix. The package retains [observations](evidence/cache.jsonl), not the underlying device memory. No equivalence is inferred across hardware, batch layouts, different weights or different generated tokens.

A separate free-generation check found **four old-read disagreements**, all in NCc on J. The old reading was probed on a subset of rows. At those matched prefixes the probe and the comparison branch chose different tokens. None counted as a success. NCc was outside the eight audited weights. These disagreements do not identify their cause, and the selected byte checks cannot rule them out. [Free records](evidence/J.jsonl)

## 5. A name already under way

All tests here reuse L material after unblinding. The host knows the intervention point in these diagnostics.

- **The first word uniquely identifies the completion.** Of 1,536 pairs, 1,198 had suitable original branches. In 1,185 of those, both delaying an update and reverting it after the first word preserved the started name, switched the next two facts correctly and passed the full checks. Thirteen eligible pairs missed at least one requirement. The other 338 lacked qualifying original branches. A score-order validation error interrupted one run. The original nine batches were rechecked and the missing 23 completed separately. [Unique starts](evidence/unique.jsonl)
- **The second word carries the distinction.** With the same three target IDs at supplied prefixes, the two active states both won in 671/768 probes with the distinguishing word first and 180/768 with it second. Reordering words also affects naturalness and copying cues. [Word order](evidence/order.jsonl)
- **Free generation with a shared first word.** On the paragraph subset, changing only two first words of the second entry to make them identical across choices reduced original-time delivery from 617/768 to 182/768 across six plans. For the four plans tested at both times, the counts were 94/512 early and 31/512 after the shared word. **All 63 extra successes with the early update came from trajectories where the late trigger was never reached.** When the consumed prefix through that word and the subsequent state matched, both timings passed in 31 cases and both failed in 329. The four other triggered comparisons had different prefixes and failed at both timings.

The 94 versus 31 comparison measures end-to-end performance, including whether the trigger was reached. It cannot establish a benefit from earlier exposure at a fixed prefix. Reaching that prefix can itself depend on the earlier reading. [Free traces](evidence/stem.jsonl)

For the late update, 148 never reached the trigger, 47 had a wrong first item and 121 had a faulty comparison branch. Of 196 evaluable cases, 31 switched correctly, 132 used the old value and 33 used a third value. **158 of the 165 errors still got both subsequent entries right.** The first factual token of the third entry was seven or eight positions after the switch in these recoveries. The exact instant of recovery is unobserved. No endpoint met the predeclared requirement of both changes from zero passing on at least 12/16 layouts. Even the best reached only 2/16.

The [paired example](evidence/case.json) was selected for illustration. The [state codes for the surnames](REPRODUCE.md) show where the trajectories diverged. MCd and MGb differ in course and start. Compare state changes within a model. Their difference does not isolate either factor.

## 6. Limits and next decisions

The model can respond to a supplied state without making that reading a persistent write. Reliability also depends on the learned mapping, the phrasing it produces, the timing of the next discriminating token, and unrelated-task drift. The tests are small, mostly structured synthetic English tasks. Repeated layouts, shared branches and four initializations do not support precise claims about population reliability. The latest experiments do not test arbitrary text updates, continuous time reasoning, human preferences, infrastructure security or deployment readiness.

A next experiment could vary only the training coverage of the discriminating position and hold total updates fixed. It should separate shared beginnings, shared endings and distinct names on untouched relations, with new starts, ordinary controls and the same cache audit. This is a proposal. No additional training was used for this snapshot.

[Related work and attribution](SOURCES.md) · [Model versions and verification limits](REPRODUCE.md) · [Data map](DATA.md)
