# F3 checkpoints (clock CLK_S, T = 70.3 us)

Clock: DCLOCK starting LOW, rising edges at (k-0.5)T. Read the display at the time shown (late in the LOW half after tick k).

| after tick | read at (s) | check | expected display | expected DP |
|---|---|---|---|---|
| 4100 | 0.2882608 | settles to 3 after 4096 equal ticks, DP off | 3 | 0 |
| 4400 | 0.3093508 | 300-tick jump to 6 ignored, DP on (waiting) | 3 | 1 |
| 8500 | 0.5975808 | back at 3, DP off | 3 | 0 |
| 12500 | 0.8787808 | level 5 NOT yet shown after 4000 ticks | 3 | - |
| 12620 | 0.8872168 | level 5 shown after ~4097 ticks | 5 | - |
| 12622 | 0.8873574 | bypass ON: follows input within 2 ticks, DP off | 1 | 0 |
| 12624 | 0.887498 | decoder digit 0 (bypass on) | 0 | - |
| 12626 | 0.8876386 | decoder digit 1 (bypass on) | 1 | - |
| 12628 | 0.8877792 | decoder digit 2 (bypass on) | 2 | - |
| 12630 | 0.8879198 | decoder digit 3 (bypass on) | 3 | - |
| 12632 | 0.8880604 | decoder digit 4 (bypass on) | 4 | - |
| 12634 | 0.888201 | decoder digit 5 (bypass on) | 5 | - |
| 12636 | 0.8883416 | decoder digit 6 (bypass on) | 6 | - |
| 12638 | 0.8884822 | decoder digit 7 (bypass on) | 7 | - |
