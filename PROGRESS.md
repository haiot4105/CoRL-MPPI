# Tuning progress

Updated: 2026-12-28 16:24:44 MSK
Car-like status: finished, exit code 143
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 7
Diff-drive chunk: 3

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 3839
- Complete: 17
- Pruned: 3822
- Failed: 0
- Trials created: 3903
- Trials reporting steps: 448
- Mean step: 25.33 / 45
- Step range: 5 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1544
- Complete: 63
- Pruned: 1481
- Failed: 0
- Trials created: 1608
- Trials reporting steps: 448
- Mean step: 37.51 / 45
- Step range: 7 to 45
- Best completed value: 5.86998

## Diff-drive

### diff-drive mppi

- Finished trials: 1990
- Complete: 18
- Pruned: 1972
- Failed: 0
- Trials created: 1990
- Trials reporting steps: 192
- Mean step: 41.43 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 630
- Complete: 67
- Pruned: 563
- Failed: 0
- Trials created: 662
- Trials reporting steps: 96
- Mean step: 44.16 / 45
- Step range: 36 to 45
- Best completed value: 3.02182

### diff-drive mppi_n_step

- Finished trials: 2422
- Complete: 21
- Pruned: 2401
- Failed: 0
- Trials created: 2422
- Trials reporting steps: 128
- Mean step: 36.56 / 45
- Step range: 18 to 45
- Best completed value: 5.62755

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `chunk-04-20261227-221021.tgz`
- `chunk-05-20261228-063354.tgz`
- `chunk-06-20261228-145522.tgz`
- `chunk-07-20261228-161815.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `chunk-02-20261228-060818.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 140/100000 trials finished; best=10.542678023301546
[mppi] tuning: 150/100000 trials finished; best=10.542678023301546
[mppi] tuning: 160/100000 trials finished; best=10.542678023301546
[mppi] tuning: 170/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 30/100000 trials finished; best=5.869980879836595
[mppi] tuning: 180/100000 trials finished; best=10.542678023301546
[mppi] tuning: 190/100000 trials finished; best=10.542678023301546
2026-12-28 16:18:04 chunk 7 pipeline exit 143
```

## Diff-drive console

```
[mppi_rl] tuning: 60/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 70/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 80/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 90/100000 trials finished; best=3.037240507577928
[mppi_rl] tuning: 100/100000 trials finished; best=3.037240507577928
[mppi_rl] tuning: 110/100000 trials finished; best=3.037240507577928
[mppi_rl] tuning: 120/100000 trials finished; best=3.037240507577928
[mppi_rl] tuning: 130/100000 trials finished; best=3.0218164260668994
```
