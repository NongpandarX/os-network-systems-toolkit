"""CLI Demonstration for OS Scheduling, Paging, Banker's Algorithm, and VLSM Subnetting."""

from __future__ import annotations

import json

from src.systems.net_tools import allocate_vlsm, analyze_cidr
from src.systems.os_sim import (
    Process,
    bankers_safety_check,
    schedule_fcfs,
    schedule_round_robin,
    schedule_sjf,
    simulate_paging,
)


def main() -> None:
    procs = [
        Process("P1", arrival=0, burst=6),
        Process("P2", arrival=1, burst=4),
        Process("P3", arrival=2, burst=2),
        Process("P4", arrival=3, burst=5),
    ]
    report = {
        "cpu_scheduling": {
            "fcfs_avg_wait": schedule_fcfs(procs)["avg_waiting"],
            "sjf_avg_wait": schedule_sjf(procs)["avg_waiting"],
            "rr_q2_avg_wait": schedule_round_robin(procs, quantum=2)["avg_waiting"],
        },
        "virtual_memory": {
            policy: simulate_paging([7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2], capacity=3, policy=policy)
            for policy in ("fifo", "lru", "optimal")
        },
        "bankers_safe": bankers_safety_check(
            available=[3, 3, 2],
            maximum=[[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]],
            allocation=[[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]],
        ),
        "cidr_analysis": analyze_cidr("10.35.0.0/22"),
        "vlsm_campus_plan": allocate_vlsm(
            "192.168.100.0/24",
            [("CS-Lab", 60), ("AI-Cluster", 28), ("Staff-LAN", 12), ("Router-Link", 2)],
        ),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
