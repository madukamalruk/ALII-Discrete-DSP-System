# F4 checkpoints (clock CLK_555A, T = 721 us)

Expected Display 2 at the end of blocks 1..40: [0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6]

Clock: DCLOCK starting LOW, rising edges at (k-0.5)T. Read the display at the time shown (late in the LOW half after tick k).

| after tick | read at (s) | check | expected display | expected DP |
|---|---|---|---|---|
| 256 | 0.1848914 | end of block 1 | 0 | - |
| 512 | 0.3694674 | end of block 2 | 0 | - |
| 768 | 0.5540434 | end of block 3 | 0 | - |
| 1024 | 0.7386194 | end of block 4 | 1 | - |
| 1280 | 0.9231954 | end of block 5 | 1 | - |
| 1536 | 1.107771 | end of block 6 | 1 | - |
| 1792 | 1.292347 | end of block 7 | 1 | - |
| 2048 | 1.476923 | end of block 8 | 1 | - |
| 2304 | 1.661499 | end of block 9 | 1 | - |
| 2560 | 1.846075 | end of block 10 | 1 | - |
| 2816 | 2.030651 | end of block 11 | 1 | - |
| 3072 | 2.215227 | end of block 12 | 2 | - |
| 3328 | 2.399803 | end of block 13 | 2 | - |
| 3584 | 2.584379 | end of block 14 | 2 | - |
| 3840 | 2.768955 | end of block 15 | 2 | - |
| 4096 | 2.953531 | end of block 16 | 2 | - |
| 4352 | 3.138107 | end of block 17 | 2 | - |
| 4608 | 3.322683 | end of block 18 | 2 | - |
| 4864 | 3.507259 | end of block 19 | 2 | - |
| 5120 | 3.691835 | end of block 20 | 3 | - |
| 5376 | 3.876411 | end of block 21 | 3 | - |
| 5632 | 4.060987 | end of block 22 | 3 | - |
| 5888 | 4.245563 | end of block 23 | 3 | - |
| 6144 | 4.430139 | end of block 24 | 4 | - |
| 6400 | 4.614715 | end of block 25 | 4 | - |
| 6656 | 4.799291 | end of block 26 | 4 | - |
| 6912 | 4.983867 | end of block 27 | 4 | - |
| 7168 | 5.168443 | end of block 28 | 5 | - |
| 7424 | 5.353019 | end of block 29 | 5 | - |
| 7680 | 5.537595 | end of block 30 | 5 | - |
| 7936 | 5.722171 | end of block 31 | 5 | - |
| 8192 | 5.906747 | end of block 32 | 5 | - |
| 8448 | 6.091323 | end of block 33 | 6 | - |
| 8704 | 6.275899 | end of block 34 | 6 | - |
| 8960 | 6.460475 | end of block 35 | 6 | - |
| 9216 | 6.645051 | end of block 36 | 6 | - |
| 9472 | 6.829627 | end of block 37 | 6 | - |
| 9728 | 7.014203 | end of block 38 | 6 | - |
| 9984 | 7.198779 | end of block 39 | 6 | - |
| 10240 | 7.383355 | end of block 40 | 6 | - |
| 10240 | 7.383355 | AVG RESET -> Display 2 = 0 (S preset to 8) | 0 | - |
