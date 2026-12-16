"""Automated Unit & Socket Integration Tests for OS & Network Systems Toolkit."""

from __future__ import annotations

import json
import unittest
import urllib.request

from src.systems.net_tools import RawSocketHttpServer, allocate_vlsm, analyze_cidr
from src.systems.os_sim import (
    Process,
    bankers_safety_check,
    detect_wait_for_deadlock,
    schedule_fcfs,
    schedule_round_robin,
    schedule_sjf,
    schedule_srtf,
    simulate_paging,
)


class TestOsAndNetworkToolkit(unittest.TestCase):
    def test_cpu_schedulers(self):
        procs = [
            Process("P1", arrival=0, burst=5),
            Process("P2", arrival=1, burst=3),
            Process("P3", arrival=2, burst=1),
        ]
        fcfs = schedule_fcfs(procs)
        sjf = schedule_sjf(procs)
        rr = schedule_round_robin(procs, quantum=2)

        self.assertEqual(fcfs["processes"]["P1"]["completion"], 5)
        self.assertLessEqual(sjf["avg_waiting"], fcfs["avg_waiting"])
        self.assertEqual(rr["processes"]["P3"]["completion"], 5)

        srtf = schedule_srtf([Process("P1", 0, 8), Process("P2", 1, 4), Process("P3", 2, 2)])
        self.assertEqual(srtf["processes"]["P3"]["completion"], 4)
        self.assertEqual(srtf["processes"]["P2"]["completion"], 7)

    def test_lfu_and_wait_for_deadlock(self):
        lfu = simulate_paging([1, 2, 1, 1, 3, 4], capacity=2, policy="lfu")
        self.assertGreater(lfu["hits"], 0)

        has_deadlock, cycle = detect_wait_for_deadlock({"P1": ["P2"], "P2": ["P3"], "P3": ["P1"]})
        self.assertTrue(has_deadlock)
        self.assertGreaterEqual(len(cycle), 4)

        no_deadlock, empty = detect_wait_for_deadlock({"P1": ["P2"], "P2": ["P3"], "P3": []})
        self.assertFalse(no_deadlock)
        self.assertEqual(empty, [])

    def test_virtual_memory_paging_optimal_beats_fifo(self):
        refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
        fifo = simulate_paging(refs, capacity=3, policy="fifo")
        lru = simulate_paging(refs, capacity=3, policy="lru")
        opt = simulate_paging(refs, capacity=3, policy="optimal")

        self.assertEqual(fifo["faults"], 15)
        self.assertEqual(lru["faults"], 12)
        self.assertEqual(opt["faults"], 9)

    def test_bankers_algorithm(self):
        safe, seq = bankers_safety_check(
            available=[3, 3, 2],
            maximum=[[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]],
            allocation=[[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]],
        )
        self.assertTrue(safe)
        self.assertEqual(len(seq), 5)

        unsafe, empty = bankers_safety_check(
            available=[0, 0],
            maximum=[[2, 2], [2, 2]],
            allocation=[[1, 0], [0, 1]],
        )
        self.assertFalse(unsafe)
        self.assertEqual(empty, [])

    def test_cidr_and_vlsm_allocation(self):
        info = analyze_cidr("192.168.1.42/24")
        self.assertEqual(info["network_address"], "192.168.1.0")
        self.assertEqual(info["broadcast_address"], "192.168.1.255")
        self.assertEqual(info["usable_hosts"], 254)

        plan = allocate_vlsm("192.168.10.0/24", [("LabA", 60), ("LabB", 25), ("WAN", 2)])
        self.assertEqual(plan[0]["cidr"], "192.168.10.0/26")
        self.assertEqual(plan[1]["cidr"], "192.168.10.64/27")
        self.assertEqual(plan[2]["cidr"], "192.168.10.96/30")

    def test_raw_socket_http_server(self):
        server = RawSocketHttpServer(host="127.0.0.1", port=0)
        server.route("GET", "/status", lambda _req: (200, {"service": "raw-http", "ok": True}))
        port = server.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/status", timeout=3) as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(data["ok"])
        finally:
            server.stop()


if __name__ == "__main__":
    unittest.main()
