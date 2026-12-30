# Clock Injection — Updating External State During Generation While Isolating the Persistent Cache

**wdlpiaoyi** · Technical report and offline recount · [Licensing and attribution](RIGHTS.md) · [AI contributions](#research-roles-and-ai-use)

[Zenodo](https://zenodo.org/records/25783780) · [DOI 10.5281/zenodo.25783780](https://doi.org/10.5281/zenodo.25783780) · [Citation and BibTeX](SOURCES.md#bibtex)

[简体中文](README.zh-CN.md) · [Technical report](REPORT.md) · [All runs in the main comparison](TABLES.md) · [Evidence guide](DATA.md) · [Related work](SOURCES.md)

> **Scope** · Recount deliveries, retention and decision thresholds using standard Python. Judgments are aggregated. Individual ballots, weights and full answers are omitted, so training, semantic grading and device-level checks cannot be replayed here.

**Can a decoder change what it is about to write when an external reading changes, while its persistent state still depends only on the tokens it has consumed?**

A decoder can do both in the settings tested here. How reliably it changes course depends on training and on where the update lands. In one test a model kept the old surname after an update, then used the new state correctly for the next two entries. A different run switched the surname immediately. Both had written the same eleven tokens. [Inspect the recorded choices](evidence/case.json).

## A result that needs both columns

On held-out set J, four matched starts of Qwen3.5-0.8B trained on course G delivered **0, 0, 0, 0** correct response pairs out of 640 each under loss N. Replacing one auxiliary term with an assignment loss M yielded **612, 620, 604, 0**. The fourth initialization delivered 560 pairs under N and 576 under M on course C. Another start on C regressed from 637 to 616. Across the two courses, **none of the eight M endpoints met J’s ordinary-task retention rule**. With different materials, tasks and timing on L, three of four M starts on G and one on C passed both control and retention. No start passed both courses under M.

![J. Each row compares N and M from the same start. Three G runs gain over 600 delivered pairs. None of the M runs keeps the required six of eight native passes.](J.png)

The left panel counts a changed response and its comparison response only when both satisfy the task and the switch history checks. The right panel tracks which ordinary questions the original model already passed. Turning off the temporary readout still leaves the trained low-rank weights active. J uses synthetic English tasks and model judgments. Reused tables, branches and layouts make the pairs dependent.

## Recount locally

From this directory, use standard Python 3.10 or later with assertions enabled.

```sh
python -B verify.py
python -B verify.py --case
python -B verify.py --tables
```

The first command checks the [file manifest](SHA256SUMS) and rebuilds the headline counts. The other commands show the two recorded trajectories and the complete J/L tables. [Reproduction notes](REPRODUCE.md) include the recorded score calculation and machine-readable output. No packages, network, GPU or model files are needed.

## Three mechanisms, three different claims

1. **Frozen clock slots.** A calibrated digit rewrites selected attention keys and values. A real delay can change the answer. Later cache writes can carry the old reading.
2. **Late Binding.** Commit the consumed token independently of the reading. Use a final residual edit or a disposable computation to choose the next token. Private branches cost memory and time.
3. **Trainable readout.** Adapt a state-blind backbone with low-rank weights and use the current state in a temporary final-block query. With fixed weights, tokens, positions, masks and execution layout, selected sequential audits found no persistent tensor differences. Changing the generated text changes subsequent inputs.

This is a **research evidence snapshot**. It includes reduced records and a replay program. It does not include the training environment, original weights, full outputs, or a deployable controller. The later three-state task tests access to a supplied signal. It does not establish autonomous timekeeping or general control over open-ended writing.

[Chronometric Injection](https://doi.org/10.5281/zenodo.22715818) already studies a non-token elapsed-time channel. Our emphasis is the update during generation and the boundary between a persistent write and a temporary read. See [the comparison](SOURCES.md) and [scope and rights](RIGHTS.md).

## Research roles and AI use

**wdlpiaoyi** set the research questions and constraints, requested specific controls, reviewed the findings and chose what to publish.

**OpenAI Codex (GPT-6.3 Astra)** designed paired comparisons, implemented cache isolation and trainable readouts, prepared synthetic tasks, and ran local training and evaluation. It compared matched seeds, traced failures from the first changed token through the completed answers, and checked ordinary-task retention. Codex also coordinated model reviews, checked counts against saved records, wrote the offline recount, plotted the recorded data and drafted both language editions. The author supplied the model name. The study did not independently track the serving revision for every run.

| AI tool | Contribution |
|---|---|
| GLM-5.4 | Reviewed a control design in Round 10 and was requested for anonymous semantic ratings in Round 11. |
| MiniMax M4 | Proposed word pairs in Round 10 and was requested for anonymous semantic ratings in Round 11. |
| DeepSeek Flash | Assisted with paired statistics in Round 10 and was requested for anonymous semantic ratings in Round 11. |
| Gemini Neon | Drafted ordinary tasks in Round 10. |
| Gemini Carbon Medium via AGY | Reviewed anonymized excerpts of the methods and results before publication. It did not read the full report or run the code. |

Qwen3.5-0.8B and Qwen3.5-2B were the experimental models. The three Round 11 judge names identify the models requested for anonymous ratings. Their serving revisions were not independently verified. The [voting procedure](DATA.md) had no human calibration.

## Licenses

[MIT](LICENSE) covers the code. [CC BY 4.0](LICENSE-CONTENT.md) covers the text, original figure and eligible reduced data.
