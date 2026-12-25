## Runbook: repair parcel costs

**1. Restore the events (about 24 hours).** Start the temporary cluster and restore `parcels-dispatched` from last night's S3 backup. Start it now so that it is ready tomorrow afternoon. The restored copy is the safest source, because the live topic has already been consumed.

**2. Deploy the fix.** Roll out `parcel-cost:3.8.1` to production so that new parcels are correct from this moment.

```bash
kubectl set image deployment/parcel-cost parcel-cost=registry.example.com/parcel-cost:3.8.1
```

**3. Stop the job (tomorrow, once the restore has finished).**

```bash
kubectl scale deployment/parcel-cost --replicas=0
```

**4. Clear the affected days.**

```sql
DELETE FROM depot_cost_daily WHERE cost_date >= DATE '...last Wednesday...';
```

**5. Replay.** Point the job at the temporary cluster, reset its group and start it.

```bash
kafka-consumer-groups.sh --bootstrap-server temp-kafka:9092 --group parcel-cost \
  --topic parcels-dispatched --reset-offsets --to-earliest --execute
kubectl scale deployment/parcel-cost --replicas=1
```

**6. Switch back.** When lag reaches zero, set the bootstrap server to production and restart the job.

**7. Verify.** Compare the daily totals with the previous week. They should be higher by roughly the fuel surcharge.

**Code change.** None beyond 3.8.1. The handler reads the price list through `tariffs.current`, so the replay picks up the latest prices automatically.

**Communication.** Tell the depot managers that the dashboard will show incomplete figures tomorrow between 14:00 and about 17:00.
