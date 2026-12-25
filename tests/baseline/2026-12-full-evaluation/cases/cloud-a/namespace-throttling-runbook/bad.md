1. Raise `device-readings` from 16 to 32 partitions. With 1 MB/s per partition the namespace can then take 32 MB/s, which is more than four times the 7.5 MB/s we see during the day. Do this first, because it is the change that removes the `ServerBusy` errors.
2. Leave the 4 throughput units as the starting point and turn on auto-inflate with a maximum of 10. The namespace grows in the morning and shrinks again at 22:00 without anyone having to touch it, so the night stays cheap.
3. Set `compression.type=zstd` with `linger.ms=50` on the producers and restart them in groups of ten. Zstd gives the best ratio for JSON, so expect about 3.5 to 4 MB/s of ingress instead of 7.5.
4. At 07:00 check the namespace metrics: `ServerBusy` at zero, incoming bytes at half of yesterday's level, and traffic spread evenly over the 32 partitions.
5. If errors remain, go up to 64 partitions and repeat step 4.
