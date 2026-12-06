---
name: postgres-wal-maintenance
description: >
  Operational runbook for PostgreSQL write-ahead logging (WAL), autovacuum threshold tuning, B-tree bloat inspection, and pg_basebackup recovery verification.
---

# PostgreSQL WAL & Vacuum Maintenance

## Purpose
Keep primary and standby PostgreSQL 16+ database clusters healthy under sustained OLTP write throughput by tuning checkpoint pacing, monitoring transaction ID wraparound age, bounding dead-tuple accumulation, and validating continuous WAL archive integrity before failover drills.

## Operational Modes
- **Audit Mode**: Read-only SQL inspection of `pg_stat_user_tables`, `pg_stat_bgwriter`, `pg_stat_archiver`, and replication slots. Zero configuration changes.
- **Tune Mode**: Calculate per-table autovacuum scale factors and memory budgets (`maintenance_work_mem`, `autovacuum_vacuum_cost_limit`) from measured churn rates.
- **Verify Mode**: Execute `pg_verifybackup` and point-in-time recovery (PITR) smoke tests inside an isolated scratch cluster directory.

## Pre-Check Inventory
1. **Cluster Role & Version**: Confirm whether the target node is primary (`SELECT pg_is_in_recovery();` returns `false`) or streaming replica, and verify server major version (`SHOW server_version;`).
2. **Replication & Archive Health**: Check active physical/logical slots (`SELECT slot_name, active, wal_status, pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn) AS retained_bytes FROM pg_replication_slots;`). Inactive slots with `wal_status = 'unreserved'` or growing `retained_bytes` risk filling `pg_wal`.
3. **Wraparound Horizon**: Query oldest frozen XID across databases (`SELECT datname, age(datfrozenxid) FROM pg_database ORDER BY age(datfrozenxid) DESC;`). Flag any database exceeding `150,000,000` transactions for immediate `VACUUM FREEZE` scheduling.

## Procedure
1. **Inspect Checkpoint Pressure**:
   Query `pg_stat_checkpointer` (`num_timed`, `num_requested`, `write_time`, `sync_time`). When `num_requested` exceeds `25%` of total checkpoints during steady load, raise `max_wal_size` in controlled `4 GB` increments while keeping `checkpoint_completion_target = 0.9` so I/O flushes spread evenly across `checkpoint_timeout` (`15min` default).
2. **Audit High-Churn Tables**:
   Run read-only diagnostics on `pg_stat_user_tables` sorting by `n_dead_tup` and `(n_tup_upd + n_tup_del)` per hour. For append-mostly or high-update ledger tables exceeding `50M` rows, default `autovacuum_vacuum_scale_factor = 0.2` waits for 10 million dead rows before triggering vacuum; override per table using fixed thresholds (`ALTER TABLE ... SET (autovacuum_vacuum_scale_factor = 0.01, autovacuum_vacuum_threshold = 5000);`).
3. **Measure Index Bloat Without Exclusive Locks**:
   Use `pgstatindex` from the `pgstattuple` extension (`SELECT avg_leaf_density, leaf_fragmentation FROM pgstatindex('idx_orders_created_at');`) during off-peak windows. Schedule `REINDEX INDEX CONCURRENTLY` only when `avg_leaf_density < 55%` and disk headroom exceeds `2.5x` the index relation size.
4. **Verify Continuous WAL Archiving**:
   Inspect `pg_stat_archiver` for non-zero `failed_count` or stale `last_archived_time`. Confirm `archive_command` exits non-zero on partial writes and uses atomic rename or object-lock verification on the target backup bucket.
5. **Test Backup & PITR Restore**:
   Restore a staging snapshot using `pg_basebackup -D /var/lib/pgsql/pitr_check -X stream -c fast`, validate checksums via `pg_verifybackup /var/lib/pgsql/pitr_check`, and replay archived segments to a pinned timestamp (`recovery_target_time`) before signing off on backup SLA compliance.
6. **Clean Up Scratch Artifacts**:
   Remove temporary restore directories once checksum and row-count sanity assertions complete; never leave stale `.signal` files (`recovery.signal` or `standby.signal`) inside production `$PGDATA`.

## Diagnostic Reference Queries
- **Longest Running Transactions Blocking Vacuum Horizon**:
  ```sql
  SELECT pid, usename, state, now() - xact_start AS duration, wait_event_type, left(query, 80)
  FROM pg_stat_activity
  WHERE xact_start IS NOT NULL AND state <> 'idle'
  ORDER BY xact_start ASC
  LIMIT 15;
  ```
- **WAL Generation Rate Over Fixed Interval**:
  Sample `pg_current_wal_lsn()` twice separated by 60 seconds and pass both LSNs to `pg_wal_lsn_diff(lsn_end, lsn_start)` to quantify MB/min write volume before sizing `wal_keep_size` and archive retention windows.
- **Buffer Hit Ratio & Shared Buffers Pressure**:
  Inspect `pg_stat_database` (`blks_hit::float / NULLIF(blks_hit + blks_read, 0)`) alongside OS page-cache telemetry (`vmstat 5`) to separate genuine working-set misses from checkpoint writeback bursts.

## Safety & Guardrails
- **Never** delete files manually inside `$PGDATA/pg_wal` or run `pg_resetwal` on a recoverable instance; removing unarchived WAL segments destroys crash consistency and breaks downstream standbys.
- **Never** run `VACUUM FULL` on hot production tables during active user traffic because it acquires an `ACCESS EXCLUSIVE` lock and rewrites the entire heap; prefer `pg_repack` or partitioned rotation during maintenance windows.
- **Never** disable `full_page_writes` or set `fsync = off` on durable storage, as partial page writes after power loss cause silent heap and index corruption.
- **Always** verify `synchronous_standby_names` quorum behavior before restarting standby nodes so `COMMIT` calls on the primary do not stall indefinitely waiting for an unreachable replica.

## Output Checklist
Record exact measured metrics in the maintenance log: server version, `checkpoint_timeout` and `max_wal_size`, top 5 tables by `n_dead_tup`, oldest `age(datfrozenxid)`, `pg_stat_archiver` lag, `pg_verifybackup` exit code, and confirmed PITR replay timestamp.

## Escalation Thresholds
Trigger an immediate on-call review if `pg_wal` directory occupancy passes `75%` of its mounted volume, if `pg_stat_archiver.failed_count` rises across two consecutive 5-minute probes, or if `age(datfrozenxid)` surpasses `180,000,000` on any catalog relation.

