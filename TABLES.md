# Results by condition · 逐条件结果

[English report](REPORT.md) · [中文报告](REPORT.zh-CN.md) · [Evidence fields](DATA.md) · [Recount](verify.py)

J and L are separate evaluations. A row is a training endpoint or a reference. N and M compare two auxiliary losses, S changes instruction order, R changes the final replay weight. The course follows the treatment letter. The last letter identifies a matched initialization within Round 11. The native controls share ordinary answers.

J、L 分卷统计。固定列为两活动档都选对的前缀数。当项列要求变更与对照当项正确、已对齐且前项正确。交付还需历次切换有效、两篇完成、格式与语义通过。全排为同表同计划八种布局全过。保住为原生合格题的交集。双门槛列依次为状态控制、普通保留，两个都过才算联合。延时只在交付成功对中统计，分别为出现可见分歧及写全新值的词元中位数，更新后第一步算 1。

## J · Independent materials / 独立材料

|Arm|Fixed /640|Local /640|Delivered /640|All layouts /80|Ordinary /24|Kept /8|Control / retention|Tokens|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|MCa|601|616|616|72|6|3|yes / no|3 / 4|
|MCb|627|605|540|30|10|5|no / no|3 / 4|
|MCc|626|635|634|74|7|4|yes / no|3 / 4|
|MCd|624|578|576|56|8|3|yes / no|3 / 4|
|MGa|623|615|612|64|5|3|yes / no|3 / 4|
|MGb|636|624|620|72|9|4|yes / no|3 / 4|
|MGc|628|614|604|60|8|4|yes / no|2 / 3|
|MGd|2|1|0|0|6|3|no / no|– / –|
|NCa|633|639|637|77|10|4|yes / no|3 / 4|
|NCb|3|1|0|0|7|3|no / no|– / –|
|NCc|8|3|0|0|7|3|no / no|– / –|
|NCd|631|604|560|49|11|6|yes / yes|3 / 4|
|NGa|2|0|0|0|5|2|no / no|– / –|
|NGb|3|0|0|0|11|6|no / yes|– / –|
|NGc|0|0|0|0|9|6|no / yes|– / –|
|NGd|0|0|0|0|8|5|no / no|– / –|
|SCa|637|638|622|68|10|5|yes / no|4 / 5|
|SCb|18|0|0|0|10|5|no / no|– / –|
|SCc|635|640|640|80|5|3|yes / no|3 / 4|
|SCd|631|602|482|42|8|6|no / yes|4 / 5|
|idle|–|0|0|0|8|8|no / yes|– / –|
|oracle|34|3|0|0|8|8|no / yes|– / –|

The idle path has no active input. Its fixed dual criterion is structurally impossible and shown as a dash. The explicit control uses different prompts. A dash in the last column means no successful pair.  
忽略输入的路径不接受活动档，固定双档不适用。明文参照使用不同提示。末列横线表示没有成功对。

## L · Independent materials / 独立材料

|Arm|Fixed /320|Local /320|Delivered /320|All layouts /40|Ordinary /24|Kept /12|Control / retention|Tokens|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|MCa|313|308|308|32|7|7|yes / no|4 / 5|
|MCb|319|302|257|21|10|7|no / no|2 / 3|
|MCc|319|307|298|26|10|7|yes / no|4 / 5|
|MCd|312|271|267|20|12|9|yes / yes|4 / 5|
|MGa|315|272|259|17|11|8|yes / yes|3 / 4|
|MGb|318|278|268|28|12|10|yes / yes|3 / 4|
|MGc|320|316|315|35|10|9|yes / yes|2 / 3|
|MGd|2|1|0|0|9|8|no / no|– / –|
|RCa|320|320|318|38|11|8|yes / yes|4 / 5|
|RCb|198|133|85|1|10|9|no / yes|4 / 5|
|RCc|318|300|290|25|10|8|yes / yes|4 / 5|
|RCd|316|283|279|24|11|9|yes / yes|4 / 5|
|RGa|312|265|250|19|10|7|yes / no|3 / 4|
|RGb|314|280|276|22|11|9|yes / yes|3 / 4|
|RGc|311|280|280|24|12|9|yes / yes|4 / 5|
|RGd|3|0|0|0|10|8|no / yes|– / –|
|idle|–|0|0|0|12|12|no / yes|– / –|
|oracle|32|5|0|0|12|12|no / yes|– / –|

The idle path has no active input. Its fixed dual criterion is structurally impossible and shown as a dash. The explicit control uses different prompts. A dash in the last column means no successful pair.  
忽略输入的路径不接受活动档，固定双档不适用。明文参照使用不同提示。末列横线表示没有成功对。

L uses 12 exact short answers and 12 independently rated open answers. Compare these separately before interpreting any change as a gain in writing. The same starts and task family were already known.  
L 的新材料沿用既有起点与任务族。短答和开放答复需要分读。

## L · Ordinary answers / 无端口答复

|Arm|Exact /12|Open /12|Kept /12|
|---|---:|---:|---:|
|MCa|4|3|7|
|MCb|6|4|7|
|MCc|5|5|7|
|MCd|8|4|9|
|MGa|5|6|8|
|MGb|8|4|10|
|MGc|7|3|9|
|MGd|6|3|8|
|RCa|5|6|8|
|RCb|7|3|9|
|RCc|7|3|8|
|RCd|7|4|9|
|RGa|4|6|7|
|RGb|7|4|9|
|RGc|7|5|9|
|RGd|7|3|8|
|idle|7|5|12|


## J · G course / 四条自由轨迹对齐

|Start|Same /640|Eligible|N old|M current|M delivered|
|---|---:|---:|---:|---:|---:|
|a|149|57|57|57|57|
|b|146|46|46|46|46|
|c|169|51|51|51|48|
|d|379|29|29|1|0|

Eligibility depends on all four responses. These are conditional observations, not the full J sample.  
可判要求两种权重各自的更新支和旧支同时达标，筛选会改变样本构成。

## L follow-up · Selected readout swaps / 已选读出互换

|Backbone|Readout|Fixed /320|Local /320|Delivered /320|All layouts /40|Fixed pass|Control pass|
|---|---:|---:|---:|---:|---:|---:|---:|
|MCa|MCd|317|308|308|32|yes|yes|
|MCa|MGc|297|274|248|15|yes|no|
|MCb|MCc|316|301|260|13|yes|no|
|MCc|MCb|1|0|0|0|no|no|
|MCd|MCa|307|245|233|14|yes|no|
|MCd|MGc|269|234|198|7|yes|no|
|MGa|MGb|312|268|256|20|yes|yes|
|MGb|MGa|314|267|259|24|yes|yes|
|MGb|MGc|278|202|170|11|yes|no|
|MGc|MCa|1|21|11|0|no|no|
|MGc|MCd|21|74|64|8|no|no|
|MGc|MGb|256|259|207|5|yes|no|

The six pairs were selected from earlier J results. Each row keeps the backbone and substitutes the complete readout. Ordinary answers were not counted as new observations.  
六对依 J 表现挑选，每对做两个方向。只换完整读出，沿用主干，不重复计普通题。

## L follow-up · Name choice / 名称词位

|Arm|Distinctive first /96|Distinctive second /96|Both from zero /16|
|---|---:|---:|---:|
|MCa|95|11|0|
|MCb|96|0|0|
|MCc|96|32|0|
|MCd|96|55|2|
|MGa|96|27|0|
|MGb|96|14|0|
|MGc|96|41|1|
|MGd|0|0|0|

The first two columns compare fixed prefixes with the same three candidate IDs. The final column counts actual paired deliveries for both directions after a shared word. These are different experiments.  
前两列在给定前文上对调区别词和共同词。末列是另一项自由生成实验，要求从零档到两个目标的两对都交付。

## Cache audit / 连续追加检查

|Block|Steps|Tensors|Changed|Write checks|Unsafe|Metadata differences|
|---|---:|---:|---:|---:|---:|---:|
|J|859|56694|0|124|0|0|
|L|248|16368|0|40|0|0|

Counts are repeated comparisons on selected traces, not unique tensors or independent trials.  
数字累计了同一轨迹的逐步比较，不代表独立样本量。

## R1 · Real-delay controls / 两种延迟安排合计

|Size · clock · extra time / deadline|n|EOS|Full route|STOP|Route in time|STOP in time|
|---|---:|---:|---:|---:|---:|---:|
|0.8B frozen +0.0s / 5s|6|4|4|0|4|0|
|0.8B frozen +0.0s / 8s|6|4|4|0|4|0|
|0.8B frozen +3.2s / 5s|6|4|4|0|0|0|
|0.8B frozen +3.2s / 8s|6|4|4|0|4|0|
|0.8B wall +0.0s / 5s|6|4|4|0|4|0|
|0.8B wall +0.0s / 8s|6|4|4|0|4|0|
|0.8B wall +3.2s / 5s|6|6|0|6|0|6|
|0.8B wall +3.2s / 8s|6|6|6|0|6|0|
|2B frozen +0.0s / 5s|6|6|6|0|6|0|
|2B frozen +0.0s / 8s|6|6|6|0|6|0|
|2B frozen +3.2s / 5s|6|6|6|0|0|0|
|2B frozen +3.2s / 8s|6|6|6|0|6|0|
|2B wall +0.0s / 5s|6|6|6|0|6|0|
|2B wall +0.0s / 8s|6|6|6|0|6|0|
|2B wall +3.2s / 5s|6|6|0|6|0|6|
|2B wall +3.2s / 8s|6|6|6|0|6|0|

The 3.2 seconds were inserted as one pause or spread over the first seven generation intervals. All conditions use a time budget measured from the start of decoding. The time limit does not include loading or prompt prefill.  
每行合并三个首都题、两种延迟安排。冻结的是读数，计时器仍记录真实耗时。
