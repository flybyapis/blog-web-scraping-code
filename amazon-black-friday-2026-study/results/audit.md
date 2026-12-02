# Artefact audit (Dec 2)

## A1. Worst three days per store by share of priced ('ok') observations

```
          m           d     n     ok  no_price   used    err  variant_other  src_other
254      ca  2026-11-30  2500  0.900     0.020  0.039  0.007          0.044      0.042
169      ca  2026-12-01  2500  0.897     0.017  0.041  0.007          0.048      0.044
383      ca  2026-12-02  2500  0.894     0.021  0.045  0.007          0.042      0.048
60    co.jp  2026-11-25  2500  0.936     0.012  0.031  0.004          0.022      0.032
294   co.jp  2026-11-26  2500  0.939     0.013  0.026  0.004          0.022      0.027
82    co.jp  2026-12-02  2500  0.931     0.017  0.016  0.004          0.036      0.017
203   co.uk  2026-11-29  5500  0.898     0.029  0.036  0.009          0.037      0.039
316   co.uk  2026-12-01  5500  0.892     0.031  0.038  0.009          0.040      0.041
272   co.uk  2026-12-02  5500  0.897     0.027  0.038  0.010          0.039      0.040
62      com  2026-11-28  5500  0.929     0.016  0.029  0.007          0.026      0.031
303     com  2026-11-30  5500  0.929     0.017  0.027  0.007          0.026      0.029
179     com  2026-12-02  5500  0.922     0.021  0.029  0.008          0.028      0.031
375  com.au  2026-11-29  2500  0.904     0.030  0.008  0.006          0.060      0.009
206  com.au  2026-11-30  2500  0.902     0.029  0.008  0.006          0.062      0.008
40   com.au  2026-12-02  2500  0.904     0.024  0.014  0.006          0.060      0.015
67       de  2026-11-30  5500  0.895     0.031  0.030  0.007          0.043      0.033
36       de  2026-12-01  5500  0.891     0.034  0.035  0.007          0.040      0.037
124      de  2026-12-02  5500  0.899     0.029  0.034  0.007          0.039      0.036
151      es  2026-11-28  5500  0.878     0.028  0.048  0.005          0.049      0.051
104      es  2026-11-30  5500  0.871     0.033  0.047  0.005          0.054      0.051
222      es  2026-12-01  5500  0.877     0.031  0.044  0.005          0.052      0.048
157      fr  2026-11-30  5500  0.874     0.035  0.044  0.006          0.049      0.048
264      fr  2026-12-01  5500  0.860     0.043  0.052  0.006          0.046      0.059
333      fr  2026-12-02  5500  0.874     0.030  0.054  0.006          0.044      0.059
361      ie  2026-11-30  2500  0.903     0.057  0.000  0.002          0.043      0.000
317      ie  2026-12-01  2500  0.901     0.055  0.000  0.002          0.048      0.000
271      ie  2026-12-02  2500  0.904     0.052  0.000  0.002          0.048      0.000
360      it  2026-11-30  5500  0.885     0.031  0.038  0.004          0.047      0.042
295      it  2026-12-01  5500  0.873     0.030  0.050  0.004          0.049      0.054
273      it  2026-12-02  5500  0.873     0.031  0.051  0.004          0.047      0.055
355      pl  2026-11-29  2500  0.918     0.035  0.000  0.001          0.048      0.000
207      pl  2026-11-30  2500  0.915     0.035  0.000  0.001          0.052      0.000
113      pl  2026-12-01  2500  0.916     0.034  0.000  0.002          0.051      0.000
68       se  2026-11-30  2500  0.931     0.026  0.000  0.003          0.045      0.000
18       se  2026-12-01  2500  0.930     0.029  0.000  0.003          0.043      0.000
123      se  2026-12-02  2500  0.928     0.028  0.000  0.003          0.045      0.000
```

## A2. Days where no_price or used_buybox or variant/source share exceeds 3 points above the store median

```
          m           d     n     ok  no_price   used    err  variant_other  src_other
4        fr  2026-11-12  5500  0.915     0.019  0.049  0.003          0.019      0.051
7        es  2026-11-18  5500  0.891     0.018  0.062  0.005          0.033      0.065
14   com.au  2026-11-25  2500  0.918     0.015  0.014  0.006          0.055      0.015
16       ca  2026-11-26  2500  0.904     0.010  0.049  0.006          0.038      0.052
29       es  2026-11-17  5500  0.890     0.020  0.062  0.004          0.032      0.065
35       es  2026-11-27  5500  0.880     0.025  0.054  0.005          0.045      0.057
40   com.au  2026-12-02  2500  0.904     0.024  0.014  0.006          0.060      0.015
47   com.au  2026-11-23  2500  0.921     0.016  0.014  0.006          0.051      0.015
48       fr  2026-11-11  5500  0.915     0.019  0.050  0.003          0.018      0.052
55       fr  2026-11-19  5500  0.904     0.019  0.052  0.004          0.028      0.054
59       fr  2026-11-24  5500  0.896     0.025  0.048  0.004          0.033      0.051
61       es  2026-11-25  5500  0.886     0.025  0.052  0.005          0.041      0.055
63       fr  2026-11-26  5500  0.881     0.027  0.056  0.005          0.037      0.060
72   com.au  2026-11-27  2500  0.919     0.017  0.010  0.006          0.055      0.011
78       es  2026-12-02  5500  0.879     0.032  0.041  0.005          0.052      0.045
91       es  2026-11-20  5500  0.890     0.019  0.058  0.004          0.036      0.061
104      es  2026-11-30  5500  0.871     0.033  0.047  0.005          0.054      0.051
113      pl  2026-12-01  2500  0.916     0.034  0.000  0.002          0.051      0.000
122  com.au  2026-12-01  2500  0.912     0.023  0.010  0.006          0.057      0.011
142      fr  2026-11-20  5500  0.899     0.021  0.053  0.004          0.028      0.056
151      es  2026-11-28  5500  0.878     0.028  0.048  0.005          0.049      0.051
155      it  2026-11-27  5500  0.892     0.024  0.048  0.004          0.038      0.051
165      es  2026-11-15  5500  0.903     0.019  0.052  0.004          0.029      0.055
186      fr  2026-11-13  5500  0.910     0.017  0.052  0.003          0.023      0.054
200      it  2026-11-26  5500  0.891     0.025  0.049  0.004          0.037      0.052
206  com.au  2026-11-30  2500  0.902     0.029  0.008  0.006          0.062      0.008
207      pl  2026-11-30  2500  0.915     0.035  0.000  0.001          0.052      0.000
213      es  2026-11-14  5500  0.903     0.018  0.055  0.004          0.028      0.057
214      es  2026-11-16  5500  0.900     0.018  0.055  0.004          0.030      0.058
222      es  2026-12-01  5500  0.877     0.031  0.044  0.005          0.052      0.048
228      es  2026-11-21  5500  0.888     0.022  0.053  0.005          0.039      0.057
242      es  2026-11-13  5500  0.904     0.017  0.057  0.004          0.025      0.060
251  com.au  2026-11-28  2500  0.915     0.022  0.009  0.006          0.056      0.010
259      fr  2026-11-14  5500  0.910     0.019  0.050  0.003          0.023      0.052
264      fr  2026-12-01  5500  0.860     0.043  0.052  0.006          0.046      0.059
267      fr  2026-11-21  5500  0.901     0.021  0.049  0.004          0.031      0.052
273      it  2026-12-02  5500  0.873     0.031  0.051  0.004          0.047      0.055
280      es  2026-11-11  5500  0.915     0.014  0.053  0.003          0.022      0.055
284      es  2026-11-19  5500  0.894     0.018  0.057  0.004          0.035      0.060
289      es  2026-11-24  5500  0.891     0.023  0.047  0.005          0.042      0.051
290      fr  2026-11-25  5500  0.892     0.023  0.054  0.005          0.033      0.057
291      es  2026-11-26  5500  0.881     0.025  0.055  0.005          0.042      0.058
295      it  2026-12-01  5500  0.873     0.030  0.050  0.004          0.049      0.054
325      es  2026-11-22  5500  0.892     0.023  0.047  0.005          0.041      0.051
333      fr  2026-12-02  5500  0.874     0.030  0.054  0.006          0.044      0.059
337      es  2026-11-10  5548  0.912     0.019  0.051  0.002          0.022      0.053
343      fr  2026-11-18  5500  0.903     0.018  0.055  0.004          0.026      0.057
350  com.au  2026-11-24  2500  0.915     0.015  0.014  0.006          0.058      0.015
354  com.au  2026-11-26  2500  0.920     0.014  0.015  0.006          0.053      0.016
366      fr  2026-11-17  5500  0.905     0.020  0.052  0.004          0.026      0.054
367      fr  2026-11-27  5500  0.887     0.027  0.050  0.005          0.038      0.053
375  com.au  2026-11-29  2500  0.904     0.030  0.008  0.006          0.060      0.009
382      es  2026-11-12  5500  0.912     0.014  0.055  0.003          0.023      0.056
```

## B1. Share of day-over-day price moves larger than 3x / 10x (listing swaps or parse errors), per store

```
         m  pct_x3_moves  pct_x10_moves       n
0       ca          0.11          0.000   69497
1    co.jp          0.37          0.001   70790
2    co.uk          0.05          0.001  151973
3      com          0.06          0.006  157634
4   com.au          0.06          0.001   69875
5       de          0.06          0.008  151750
6       es          0.09          0.007  147611
7       fr          0.13          0.000  148578
8       ie          0.07          0.000   69035
9       it          0.09          0.000  149569
10      pl          0.06          0.003   70165
11      se          0.02          0.001   70116
```

## B2. Random sample of >10x moves

```
      m        asin          d       pp       p  ratio                                     pbb                   bb_name
0    de  B0HDT257V3 2026-11-25    21.59  269.99  12.51                              X-SENSE-EU                X-SENSE-EU
1   com  B0HJ7MGWSZ 2026-11-10    19.99  249.99  12.51                        Fhumsh Direct-QZ          Fhumsh Direct-QZ
2    es  B085DTTYP7 2026-11-11     0.45   11.69  25.98                                VAYATELA                       NaN
3   com  B0FX7NM9S8 2026-11-22  1299.99   63.17   0.05                Best Choice Products Inc  Best Choice Products Inc
4    es  B09FG5L5ZX 2026-11-10     9.90    0.42   0.04                                     NaN                  VAYATELA
5    de  B0HDT257V3 2026-11-12    25.49  269.99  10.59                              X-SENSE-EU                X-SENSE-EU
6    es  B0BHZMYCB7 2026-11-05   449.99   39.87   0.09                               amazon.es                 amazon.es
7    pl  B0BR5JHB3Z 2026-11-21    29.99  417.13  13.91  shenzhenshilanjinzhenkejiyouxiangongsi               ELGATOR LLC
8   com  B0HC6XSLMG 2026-11-16    25.63  299.99  11.70                          TRAUSI-US4-WHR            TRAUSI-US4-WHR
9   com  B0GQZ2BXJK 2026-12-01    25.99    0.09   0.00                                 Hopevry                   Hopevry
10   es  B084QJL8T5 2026-11-11     0.60   12.99  21.65                                VAYATELA                       NaN
11   es  B09FG5L5ZX 2026-11-11     0.42    9.90  23.57                                VAYATELA                       NaN
12   de  B0BT9ZSSSM 2026-11-11   127.49    9.99   0.08                          Sepo-Leitungen            Sepo-Leitungen
13   es  B085DTTYP7 2026-11-10    11.69    0.45   0.04                                     NaN                  VAYATELA
14   de  B0HDT257V3 2026-11-09   269.99   25.49   0.09                              X-SENSE-EU                X-SENSE-EU
```

## B3. On BF: products at <=50% of baseline, <=10% (suspicious), >=2x

```
         m  cut50  cut90  up2x
0       ca     21      0    17
1    co.jp     55      0     6
2    co.uk     44      0     9
3      com     42      0    15
4   com.au     33      0    19
5       de     30      0    24
6       es     48      0    27
7       fr     49      0    36
8       ie     20      0    34
9       it     55      0    28
10      pl     24      0    25
11      se      6      0    13
```

## C. Badge % as displayed vs computed from price and crossed-out price (should match within rounding)

```
        m     n  med_abs_diff  share_off_by_3pp
0      ca  1397          0.08             0.000
1   co.jp  1789          0.17             0.000
2   co.uk  3353          0.22             0.001
3     com  3608          0.10             0.001
4      de  3677          0.23             0.001
5      es  2978          0.19             0.001
6      fr  2689          0.18             0.000
7      ie   944          0.18             0.000
8      it  2961          0.19             0.002
9      pl   631          0.01             0.000
10     se   972          0.17             0.000
```

## D. 'Dearer after the event' with seller changes and >1.5x moves excluded

```
         m     n  up_nov18  up_dec2  up_dec2_same_seller  up_dec2_same_seller_lt150  ok_dec2
0       ca  2165     0.160    0.266                0.256                      0.236      1.0
1    co.jp  2238     0.039    0.076                0.055                      0.046      1.0
2    co.uk  4664     0.226    0.322                0.308                      0.295      1.0
3      com  4873     0.155    0.237                0.232                      0.214      1.0
4   com.au  2147     0.123    0.268                0.255                      0.240      1.0
5       de  4678     0.229    0.363                0.351                      0.337      1.0
6       es  4488     0.170    0.285                0.271                      0.255      1.0
7       fr  4483     0.156    0.314                0.300                      0.250      1.0
8       ie  2184     0.139    0.310                0.291                      0.260      1.0
9       it  4529     0.162    0.307                0.281                      0.265      1.0
10      pl  2232     0.201    0.303                0.296                      0.269      1.0
11      se  2264     0.201    0.321                0.316                      0.293      1.0
```

## E1. Deals page sweeps Nov 28 - Dec 2: coverage per day (rows per sweep should be stable ~1,000)

```
         m          d  sweeps  rows_per_sweep  deal_ids  asins
0       ca 2026-11-28       8           994.0       957   2370
1       ca 2026-11-29       8           992.0      1039   2467
2       ca 2026-11-30       8           990.0      1020   2462
3       ca 2026-12-01       8           899.0      1215   2924
4       ca 2026-12-02       2           881.0       585   1266
5    co.jp 2026-11-28       8           992.0       877   2213
6    co.jp 2026-11-29       8           991.0       882   2242
7    co.jp 2026-11-30       8           990.0       873   2332
8    co.jp 2026-12-01       8           989.0       906   2193
9    co.jp 2026-12-02       2           974.0       647   1339
10   co.uk 2026-11-28       8           977.0       820   2026
11   co.uk 2026-11-29       8           978.0       895   2067
12   co.uk 2026-11-30       8           974.0       872   2039
13   co.uk 2026-12-01       8           983.0      1279   2363
14   co.uk 2026-12-02       2           986.0       947   1314
15     com 2026-11-28       8           989.0      1093   2438
16     com 2026-11-29       8           989.0      1038   2467
17     com 2026-11-30       8           988.0      1064   2516
18     com 2026-12-01       8           991.0      1949   3591
19     com 2026-12-02       2           992.0      1065   1549
20  com.au 2026-11-28       8           993.0       682   2503
21  com.au 2026-11-29       8           994.0       656   2500
22  com.au 2026-11-30       8           870.0      1616   3237
23  com.au 2026-12-01       8           701.0      1840   2294
24  com.au 2026-12-02       2           732.0       828   1029
25      de 2026-11-28       8           976.0       944   2442
26      de 2026-11-29       8           982.0       990   2584
27      de 2026-11-30       8           982.0      1045   2755
28      de 2026-12-01       8           992.0      1561   2825
29      de 2026-12-02       2           995.0      1041   1381
30      es 2026-11-28       8           988.0      1200   2764
31      es 2026-11-29       8           990.0      1282   2840
32      es 2026-11-30       8           989.0      1287   2854
33      es 2026-12-01       8           801.0      1309   2386
34      es 2026-12-02       2           869.0       686   1207
35      fr 2026-11-28       8           986.0      1274   2624
36      fr 2026-11-29       8           988.0      1319   2741
37      fr 2026-11-30       8           988.0      1385   2886
38      fr 2026-12-01       8           814.0      1331   2546
39      fr 2026-12-02       2           817.0       671   1140
40      ie 2026-11-28       8           977.0      1369   2666
41      ie 2026-11-29       8           974.0      1496   2732
42      ie 2026-11-30       8           972.0      1425   2679
43      ie 2026-12-01       8           581.0      1045   1282
44      ie 2026-12-02       2           570.0       732    830
45      it 2026-11-28       8           988.0      1207   2635
46      it 2026-11-29       8           989.0      1200   2621
47      it 2026-11-30       8           989.0      1177   2639
48      it 2026-12-01       8           850.0      1194   2528
49      it 2026-12-02       2           886.0       613   1245
50      pl 2026-11-28       8           990.0      1596   2992
51      pl 2026-11-29       8           989.0      1714   3071
52      pl 2026-11-30       8           987.0      1687   2957
53      pl 2026-12-01       8           579.0      1177   1363
54      pl 2026-12-02       2           581.0       750    809
55      se 2026-11-28       8           982.0      1592   2831
56      se 2026-11-29       8           981.0      1701   2933
57      se 2026-11-30       8           983.0      1757   2892
58      se 2026-12-01       8           565.0       996   1168
59      se 2026-12-02       2           567.0       655    708
```

## E2. Dec 1 'new' deals: share of ASINs that had been deals at any earlier date (deal_id regeneration check)

```
         m  new_deal_rows_dec1  asin_seen_before_as_deal  asin_in_pages_pre
0       ca                1067                     0.208              0.092
1    co.jp                 360                     0.228              0.067
2    co.uk                2140                     0.199              0.060
3      com                2151                     0.186              0.055
4   com.au                1530                     0.163              0.031
5       de                2789                     0.161              0.038
6       es                2342                     0.117              0.044
7       fr                2485                     0.093              0.027
8       ie                1165                     0.083              0.038
9       it                2478                     0.105              0.032
10      pl                1298                     0.126              0.022
11      se                1127                     0.138              0.026
```

## F. Early-deal stratum, Nov 1-5 fetch health (B2 depends on these days)

```
        m          d     n     ok  src_other  var_other
10  co.uk 2026-11-01   572  0.995      0.005      0.000
11  co.uk 2026-11-02  1315  0.977      0.012      0.000
12  co.uk 2026-11-03   832  0.987      0.005      0.002
13  co.uk 2026-11-04  1677  0.972      0.016      0.005
14  co.uk 2026-11-05  1500  0.967      0.017      0.008
15    com 2026-11-01   935  0.990      0.009      0.000
16    com 2026-11-02   999  0.981      0.010      0.001
17    com 2026-11-03  1287  0.983      0.009      0.003
18    com 2026-11-04  1500  0.981      0.011      0.003
19    com 2026-11-05  1500  0.980      0.012      0.002
30     es 2026-11-01   505  0.990      0.008      0.002
31     es 2026-11-02  1270  0.980      0.012      0.002
32     es 2026-11-03   854  0.978      0.012      0.005
33     es 2026-11-04  1711  0.970      0.015      0.009
34     es 2026-11-05  1500  0.959      0.021      0.014
45     it 2026-11-01   426  0.984      0.014      0.005
46     it 2026-11-02  1194  0.967      0.027      0.005
47     it 2026-11-03   894  0.983      0.011      0.004
48     it 2026-11-04  1833  0.961      0.023      0.011
49     it 2026-11-05  1500  0.959      0.024      0.012
```

## G. Daily priced coverage of the 48,000-product panel (J1 06:00)

```
            d  products  coverage
20 2026-11-21     44094     0.919
21 2026-11-22     44087     0.918
22 2026-11-23     43974     0.916
23 2026-11-24     43853     0.914
24 2026-11-25     43722     0.911
25 2026-11-26     43550     0.907
26 2026-11-27     43583     0.908
27 2026-11-28     43461     0.905
28 2026-11-29     43343     0.903
29 2026-11-30     43185     0.900
30 2026-12-01     43020     0.896
31 2026-12-02     43102     0.898
```

## H. Control day Nov 10 intraday: products with >1 distinct price (change or fetch noise)

```
         m  products  any_change  three_or_more_prices
0       ca        96       0.094                 0.010
1    co.jp        96       0.031                 0.000
2    co.uk        97       0.196                 0.041
3      com        95       0.189                 0.042
4   com.au        95       0.053                 0.011
5       de        95       0.158                 0.042
6       es        93       0.118                 0.022
7       fr        96       0.115                 0.000
8       ie       107       0.103                 0.019
9       it        96       0.125                 0.010
10      pl        98       0.102                 0.031
11      se        96       0.073                 0.010
```

## I. Crossed-out price below or equal to the selling price (parser oddities)

```
         m  op_below_price  op_equal_price
0       ca          0.0005          0.0474
1    co.jp          0.0000          0.0285
2    co.uk          0.0000          0.0294
3      com          0.0002          0.0634
4   com.au          0.0000          0.0000
5       de          0.0000          0.0259
6       es          0.0000          0.0362
7       fr          0.0015          0.0363
8       ie          0.0004          0.0013
9       it          0.0004          0.0349
10      pl          0.0000          0.0018
11      se          0.0000          0.0009
```

## Summary of the audit (Dec 2, evening)

**Verdict: no headline claim is driven by API failures or parser errors. Two numbers get a conservative restatement, one filter was added.**

1. **Fetch health.** Priced ("ok") share per store per day is 87-97 %. It drifts down 3-5 points from the pre-event weeks to Dec 1-2
   (products going out of stock, used-only offers, no-price pages after deals end), with parser variant and price-source shares flat at 2-6 %.
   No single day shows a failure spike. All before/after comparisons use products priced on both days, so the drift does not enter the numbers.
2. **Extreme moves.** Day-over-day moves above 3x are 0.02-0.37 % of rows, above 10x 0.000-0.008 %. They are listing swaps (another seller or
   variant taking the ASIN) and, in amazon.fr, 23 products whose per-unit price was captured as the price on some days (662 rows). None of them
   is at or below 10 % of its baseline on Black Friday (zero products). A filter now drops rows more than 10x away from the product's own baseline
   from every relative-price table; all scripts were re-run, headline numbers unchanged to the decimal shown.
3. **Badge arithmetic.** The displayed badge equals 1 - price / crossed-out price within 0.1-0.2 points (median) in every store; off by more than
   3 points in 0.0-0.2 % of cases. The badge-vs-real comparison is not a parsing artefact.
4. **"Dearer after the event".** With products that changed seller between Nov 18 and Dec 2 excluded, and moves above 1.5x excluded, the share
   above the pre-event price on Dec 2 is 21-34 % (was 24-37 %) against 13-23 % on Nov 18. The article uses the conservative numbers.
5. **Dec 1 deal wave.** Sweep coverage is stable in the big stores (980-995 rows per sweep); in IE, PL, SE, ES, FR, IT, AU the deals page shrank on
   Dec 1 (570-870 rows per sweep), so the wave there is a smaller page with mostly new products, not a bigger page. 8-23 % of the Dec 1 "new"
   deal products had been deals at some earlier date (deal ids are reissued), so the article says "80-90 % products that had not been deals
   before" instead of 95-98 %.
6. **Early-November deals (B2).** The Nov 1-5 observations of the early-deal stratum are 96-99 % priced with normal parser variants; the
   "cut, raised, cut again" pattern is not a fetch artefact.
7. **Intraday (H3).** On the control Tuesday, 3-20 % of tracked products show more than one distinct price across the 12 checks, so the
   "5-16 % moved on Black Friday" figure is at the level of ordinary churn plus fetch variance. The claim stays "same as a normal day";
   the article does not present those percentages as real repricing.
8. **Japan.** See the Japan section: price and crossed-out price rows read straight from the pages; the Nov 13 move is a discount switch-off
   (half the risers kept a strike-through with a price between old and list, which a parser swap cannot produce).
9. **Live re-check.** 18 example products fetched through the production API this evening: 14 of 16 readable matched the stored Dec 2 06:00
   snapshot exactly (price, crossed-out price, badge, seller); 1 had moved price during the day; 1 had no price both times; 2 requests
   returned a 503 (retry later). Japan: 4 of 4 matched this morning.
10. **Buy box.** "Sold by Amazon" = empty seller name was validated on Amazon's own devices (85 % empty) and on the top seller names.
11. **Coverage.** 90-92 % of the 48,000 panel products carry a price on any given day; the frozen panel never changed composition.

Numbers in the article that changed after the audit: "dearer after the event" 24-37 % -> 21-34 %; "new deals Dec 1: 95-98 % new products" -> "80-90 %".
