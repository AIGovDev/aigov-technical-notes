# Where does a bounded authorization call spend its time?

**AIGov engineering research note · 27 December 2026 · preliminary measurements, not peer-reviewed**

## Abstract

A serial native AIGov Core exercise recorded 60 synthetic authorization cases, excluding 10 predetermined warmups. We distinguish the decision phase from approval/setup, execution, evidence export, and independent verification/readback. Median decision time was 1.772 ms for the 25 allowed cases and 1.308 ms for the 25 denied cases; median complete case spans were 22.716 and 18.013 ms. Decision time alone accounted for a median 7.62% and 7.38% of the respective complete case span. The result illustrates why a fast decision path must not be presented as end-to-end capacity. This is a fixed fixture measurement with localhost services and no concurrent clients or remote APIs, not a production benchmark.

## What was actually measured

A native Linux x86_64 AIGov Core binary (source [b5c898ec5218e21e39a0e42031c149a6f3a33e9d](https://github.com/AIGovDev/aigov-core/tree/b5c898ec5218e21e39a0e42031c149a6f3a33e9d), SHA256 `1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9`) and matching SDK wheel (`0.4.0rc1`, SHA256 `1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f`) were used with Python 3.12.16 and PostgreSQL 17.12. The artifact is now available as a [historical reproducibility download](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec). The execution environment was a shared x86_64 cloud host with nine visible logical CPUs and no exclusive CPU or memory reservation; competing work may affect timing. No model calls, remote financial systems, actual payment, or real human approvals were involved.

Each fresh run sets up a synthetic invoice reservation and a reviewed binding (correct amount and payee). In alternating cases the presented amount either matches or does not match that binding. Only ALLOW dispatches to a synthetic SQLite performer. The harness independently reopens the effect store and verifies the Core evidence. The 60 cases alternated 30 ALLOW / 30 DENY; the first ten rows (five per verdict) were declared warmups and excluded *before* aggregate calculation. Timing used Python's monotonic perf_counter_ns.

| Phase (milliseconds; median of case values) | ALLOW, n=25 | DENY, n=25 |
|---|---:|---:|
| Fixture setup and synthetic review | 9.599 | 9.489 |
| Core decision phase | 1.772 | 1.308 |
| Executor phase | 4.370 | not dispatched |
| Explicit evidence export | 1.919 | 1.648 |
| Final verification and effect readback | 4.824 | 4.517 |
| Complete measured case span | 22.716 | 18.013 |

Medians are calculated independently and need not sum to the median total. Nearest-rank decision p95: ALLOW 2.740 ms, DENY 1.625 ms (24th sorted sample out of 25); minimum/maximum respectively 1.208–6.311 ms and 0.993–2.949 ms. The median of adjacent ALLOW-minus-DENY decision differences was +0.515 ms; ALLOW took longer in 23/25 adjacent pairs. Because ordering was fixed, this is a descriptive paired contrast, not an estimate of a causal overhead or formal statistical inference.

## Evidence has an operational cost

Every measured allowed case produced a receipt and one independently observed effect; every measured denied case produced neither. The ALLOW compact canonical JSON export was 16,883 bytes with four evidence events; DENY was 13,550 bytes with two. These are fixture-level JSON exports including context, not isolated receipt sizes or network packet counts. The measured difference is 3,333 bytes per fixture export (24.6% relative to DENY).

Sum the 50 decision phases: 82,886,331 ns, corresponding to 603.24 decisions per summed decision-phase second. Sum the 50 measured full case spans: 1.06874326 s, corresponding to 46.78 cases per summed measured-case second. Neither figure measures true sustained throughput. Loop overhead and idle intervals between measured spans are excluded, and there is no concurrency, network variability, queueing, production traffic or load saturation.

The design implication is simple: budget separately for provision/review, authorization, executor, export and verification. An optimization of the decision service alone cannot be equated to an optimization of the workflow. Collect production-specific distributions only after defining the actual operation and security requirements, including network latency, I/O durability and deployment topology.

## Limitations and reproducibility

This is one local synthetic workload on one shared host; no competing implementation baseline, randomization, independently repeated performance experiment, scaling, p99, production capacity, or general security guarantee is established. The exact native binary and wheel above were verified before the historical run. The public [partial-workflow fixture](https://github.com/AIGovDev/aigov-integrations/tree/057a43180bd27ca8014b43b4ffef562b8fc47eeb/benchmarks/partial-workflow-recovery) shares the synthetic workflow model, but its runner is a distinct recovery evaluation, **not** the timing runner. Do not treat it as a reproduction of these measurements. The table below provides all observed fields as recorded, encoded as lossless numeric CSV for independent offline reanalysis. Original JSONL SHA256 `dd901b972ad07a62b48de73acb11a4394abaf5ad30749620363d99942d54ddeb`; original timing harness SHA256 `21e91ef13ff97fab4b53d627c014b2337638f382f90951e7c48d78f14bf562e4` (historical local source, not a public source URL). No raw secret, model input, signed grant or personal information is present.

A new native timing run would require a separately reviewed benchmark harness, the exact pinned binary/SDK, a fresh loopback PostgreSQL instance and synthetic effect store. This note permits reproduction of the *analysis*, not a claim that the full timing harness is already publicly distributed.

### Recorded data

All durations are integer nanoseconds. Empty executor phase = no dispatch. The first ten rows are warmups; no other rows were excluded. `test=PASS` means the fixture assertions passed, not that every case executed.

```csv
decision_ns,executor_phase_ns,export_bytes_canonical_json,export_event_count,export_ns,index,native_checks,native_decision,observed_effects,receipts,setup_ns,test,total_case_ns,verification_readback_ns,warmup
1134692,3731331,16883,4,1409357,0,7,ALLOW,1,1,12876572,PASS,22929402,3571229,True
1073129,,13550,2,895962,1,4,DENY,0,0,9478579,PASS,15047282,3234591,True
1562528,3126487,16883,4,1136345,2,7,ALLOW,1,1,8210460,PASS,17569153,3317266,True
850664,,13550,2,1047220,3,4,DENY,0,0,9147370,PASS,13905620,2583699,True
1134201,3189023,16883,4,1301994,4,7,ALLOW,1,1,7479156,PASS,16734102,3426681,True
790463,,13550,2,981141,5,4,DENY,0,0,7611711,PASS,12306756,2682417,True
1714427,3143234,16883,4,1429507,6,7,ALLOW,1,1,7512943,PASS,17289075,3299258,True
857164,,13550,2,4353455,7,4,DENY,0,0,7252510,PASS,15472384,2767050,True
1727907,3688045,16883,4,1307133,8,7,ALLOW,1,1,10877014,PASS,21361786,3542616,True
867328,,13550,2,1010004,9,4,DENY,0,0,7516352,PASS,12501255,2907057,True
1207833,3243254,16883,4,1197236,10,7,ALLOW,1,1,7204362,PASS,16686531,3656458,False
1047912,,13550,2,1154131,11,4,DENY,0,0,7287447,PASS,12607796,2913647,False
1434866,4097483,16883,4,1529468,12,7,ALLOW,1,1,10055129,PASS,21858581,4497737,False
1115433,,13550,2,1212600,13,4,DENY,0,0,13709628,PASS,19620408,3334652,False
1619594,4257105,16883,4,1496158,14,7,ALLOW,1,1,8783685,PASS,20732507,4335353,False
1195264,,13550,2,1396287,15,4,DENY,0,0,9721740,PASS,16196431,3612602,False
1396327,4229483,16883,4,1558622,16,7,ALLOW,1,1,9396420,PASS,20904737,4104915,False
993229,,13550,2,1300723,17,4,DENY,0,0,9476481,PASS,15984611,3954867,False
1639344,4074193,16883,4,1573605,18,7,ALLOW,1,1,9870716,PASS,21393870,4055881,False
1055714,,13550,2,1583069,19,4,DENY,0,0,8622958,PASS,14928133,3420322,False
1347573,3654315,16883,4,1659595,20,7,ALLOW,1,1,10586285,PASS,22210197,4756037,False
1081722,,13550,2,1448471,21,4,DENY,0,0,14157554,PASS,20336154,3409025,False
1491631,4806889,16883,4,1840262,22,7,ALLOW,1,1,8648971,PASS,21212030,4229533,False
2949231,,13550,2,1563089,23,4,DENY,0,0,8706695,PASS,17235645,3738722,False
1544791,4434422,16883,4,1918565,24,7,ALLOW,1,1,9896735,PASS,22659335,4616928,False
1191938,,13550,2,1564801,25,4,DENY,0,0,11003235,PASS,18033434,3950372,False
1624171,4040978,16883,4,1940589,26,7,ALLOW,1,1,9392854,PASS,21875391,4640282,False
1447114,,13550,2,2282244,27,4,DENY,0,0,10330510,PASS,18775904,4517066,False
6310703,6513499,16883,4,1959196,28,7,ALLOW,1,1,8158211,PASS,27775685,4620813,False
1229375,,13550,2,1462096,29,4,DENY,0,0,8950588,PASS,16095280,4183013,False
1626094,4704229,16883,4,1671252,30,7,ALLOW,1,1,10235456,PASS,23095006,4598244,False
1068773,,13550,2,1437690,31,4,DENY,0,0,8158266,PASS,14989054,4024683,False
1560365,4171855,16883,4,1787397,32,7,ALLOW,1,1,9599006,PASS,22067542,4648776,False
1624541,,13550,2,1595482,33,4,DENY,0,0,9067363,PASS,16990544,4331186,False
1732785,4274560,16883,4,1675698,34,7,ALLOW,1,1,14192097,PASS,27115869,4824140,False
1301223,,13550,2,1643780,35,4,DENY,0,0,9481398,PASS,16938631,4307761,False
1826376,4641925,16883,4,2433121,36,7,ALLOW,1,1,9310880,PASS,23954609,5561513,False
1307523,,13550,2,1674397,37,4,DENY,0,0,9075495,PASS,17470213,5132775,False
1947729,5248871,16883,4,1932306,38,7,ALLOW,1,1,12577691,PASS,27324625,5318626,False
1371840,,13550,2,1703791,39,4,DENY,0,0,11442057,PASS,19663554,4874947,False
1771944,4171836,16883,4,2051786,40,7,ALLOW,1,1,9360305,PASS,22608438,5071974,False
1201192,,13550,2,1930553,41,4,DENY,0,0,8748642,PASS,16663416,4549606,False
1926678,4369579,16883,4,2029713,42,7,ALLOW,1,1,8468529,PASS,22314128,5314981,False
1404870,,13550,2,1649259,43,4,DENY,0,0,9817335,PASS,18120835,5047457,False
1789270,4209372,16883,4,1783050,44,7,ALLOW,1,1,9656462,PASS,22716340,5095840,False
1232240,,13550,2,1647696,45,4,DENY,0,0,9099302,PASS,16844009,4660413,False
1892466,4423716,16883,4,1864414,46,7,ALLOW,1,1,9566337,PASS,27345366,9385192,False
1598391,,13550,2,1701508,47,4,DENY,0,0,11549029,PASS,19855684,4760594,False
1900679,4232887,16883,4,2194502,48,7,ALLOW,1,1,9805357,PASS,23880037,5538137,False
1394404,,13550,2,2041000,49,4,DENY,0,0,9488799,PASS,18012973,4880074,False
2118076,4811792,16883,4,2032948,50,7,ALLOW,1,1,9274686,PASS,24007349,5580902,False
1407564,,13550,2,1965105,51,4,DENY,0,0,10060132,PASS,18804177,5148720,False
2030314,4788276,16883,4,2274442,52,7,ALLOW,1,1,10001433,PASS,25269423,5983980,False
1515037,,13550,2,2019538,53,4,DENY,0,0,10631254,PASS,19649883,5251354,False
2198056,5129782,16883,4,2526473,54,7,ALLOW,1,1,9905899,PASS,26488123,6487400,False
1346242,,13550,2,2211818,55,4,DENY,0,0,9409510,PASS,18490854,5310404,False
2239720,4844831,16883,4,2437699,56,7,ALLOW,1,1,9434908,PASS,26035189,6732880,False
1458631,,13550,2,2009122,57,4,DENY,0,0,10139812,PASS,45021641,31098760,False
2740326,5301220,16883,4,3881207,58,7,ALLOW,1,1,11798925,PASS,34839816,10918897,False
1429217,,13550,2,6923679,59,4,DENY,0,0,10520506,PASS,25043272,5889928,False
```

### Reproduce the descriptive statistics

Save the CSV block as `timing.csv` and run Python 3.12 (standard library only). Denied cases have no executor time, so do not treat their missing executor phase as a measured duration.

```python
import csv, math, statistics
with open("timing.csv", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 60 and sum(r["warmup"] == "True" for r in rows) == 10
rows = [r for r in rows if r["warmup"] == "False"]
assert all(r["test"] == "PASS" for r in rows)
for verdict in ("ALLOW", "DENY"):
    run = [r for r in rows if r["native_decision"] == verdict]
    durations = sorted(int(r["decision_ns"]) for r in run)
    assert len(run) == 25
    assert {int(r["receipts"]) for r in run} == {int(verdict == "ALLOW")}
    assert {int(r["observed_effects"]) for r in run} == {int(verdict == "ALLOW")}
    print(verdict, "decision p50 / nearest-rank p95 ms",
          statistics.median(durations)/1e6,
          durations[math.ceil(0.95 * len(run))-1]/1e6)
    for field in ("setup_ns", "executor_phase_ns", "export_ns",
                  "verification_readback_ns", "total_case_ns"):
        present = [int(r[field]) for r in run if r[field]]
        print(field, statistics.median(present)/1e6 if present else "not measured")
    print("decision share of complete span", statistics.median(
        int(r["decision_ns"])/int(r["total_case_ns"]) for r in run))
print("phase rate", len(rows)*1e9/sum(int(r["decision_ns"]) for r in rows))
print("case span rate", len(rows)*1e9/sum(int(r["total_case_ns"]) for r in rows))
```
