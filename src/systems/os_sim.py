"""Operating Systems Simulators: CPU Scheduling, Virtual Memory Paging & Banker's Algorithm."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0


def _summarize(processes: list[Process], completion: dict[str, int], timeline: list[tuple[str, int, int]]) -> dict:
    metrics = {}
    for p in processes:
        tat = completion[p.pid] - p.arrival
        wt = tat - p.burst
        metrics[p.pid] = {"completion": completion[p.pid], "turnaround": tat, "waiting": wt}
    n = len(processes) or 1
    avg_tat = round(sum(m["turnaround"] for m in metrics.values()) / n, 2)
    avg_wt = round(sum(m["waiting"] for m in metrics.values()) / n, 2)
    return {
        "timeline": timeline,
        "processes": metrics,
        "avg_turnaround": avg_tat,
        "avg_waiting": avg_wt,
    }


def schedule_fcfs(processes: list[Process]) -> dict:
    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    time = 0
    timeline = []
    completion = {}
    for p in ordered:
        if time < p.arrival:
            time = p.arrival
        start = time
        time += p.burst
        timeline.append((p.pid, start, time))
        completion[p.pid] = time
    return _summarize(processes, completion, timeline)


def schedule_sjf(processes: list[Process]) -> dict:
    remaining = sorted(processes, key=lambda p: (p.arrival, p.burst, p.pid))
    time = 0
    timeline = []
    completion = {}
    done = set()

    while len(done) < len(remaining):
        ready = [p for p in remaining if p.pid not in done and p.arrival <= time]
        if not ready:
            time = min(p.arrival for p in remaining if p.pid not in done)
            continue
        chosen = min(ready, key=lambda p: (p.burst, p.arrival, p.pid))
        start = time
        time += chosen.burst
        timeline.append((chosen.pid, start, time))
        completion[chosen.pid] = time
        done.add(chosen.pid)
    return _summarize(processes, completion, timeline)


def schedule_round_robin(processes: list[Process], quantum: int = 2) -> dict:
    if quantum <= 0:
        raise ValueError("quantum must be positive")
    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    rem_burst = {p.pid: p.burst for p in ordered}
    queue: deque[Process] = deque()
    idx = 0
    time = 0
    timeline = []
    completion = {}

    while len(completion) < len(ordered):
        while idx < len(ordered) and ordered[idx].arrival <= time:
            queue.append(ordered[idx])
            idx += 1
        if not queue:
            time = ordered[idx].arrival
            continue
        curr = queue.popleft()
        run_for = min(quantum, rem_burst[curr.pid])
        start = time
        time += run_for
        rem_burst[curr.pid] -= run_for
        timeline.append((curr.pid, start, time))

        while idx < len(ordered) and ordered[idx].arrival <= time:
            queue.append(ordered[idx])
            idx += 1

        if rem_burst[curr.pid] > 0:
            queue.append(curr)
        else:
            completion[curr.pid] = time

    return _summarize(processes, completion, timeline)


def schedule_srtf(processes: list[Process]) -> dict:
    """Shortest Remaining Time First (Preemptive SJF) CPU scheduler."""
    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    rem = {p.pid: p.burst for p in ordered}
    completion: dict[str, int] = {}
    timeline: list[tuple[str, int, int]] = []
    time = 0

    while len(completion) < len(ordered):
        ready = [p for p in ordered if p.arrival <= time and rem[p.pid] > 0]
        if not ready:
            time = min(p.arrival for p in ordered if rem[p.pid] > 0)
            continue
        chosen = min(ready, key=lambda p: (rem[p.pid], p.arrival, p.pid))
        if timeline and timeline[-1][0] == chosen.pid and timeline[-1][2] == time:
            pid, start, _ = timeline[-1]
            timeline[-1] = (pid, start, time + 1)
        else:
            timeline.append((chosen.pid, time, time + 1))
        rem[chosen.pid] -= 1
        time += 1
        if rem[chosen.pid] == 0:
            completion[chosen.pid] = time

    return _summarize(processes, completion, timeline)


def simulate_paging(reference_string: list[int], capacity: int, policy: str = "lru") -> dict:
    """Simulates FIFO, LRU, LFU, or Optimal virtual memory page replacement."""
    if capacity <= 0:
        raise ValueError("capacity must be positive")
    frames: list[int] = []
    fifo_order: deque[int] = deque()
    last_used: dict[int, int] = {}
    freq: dict[int, int] = {}
    faults = 0
    hits = 0

    for idx, page in enumerate(reference_string):
        if page in frames:
            hits += 1
            last_used[page] = idx
            freq[page] = freq.get(page, 0) + 1
            continue

        faults += 1
        if len(frames) < capacity:
            frames.append(page)
            fifo_order.append(page)
            last_used[page] = idx
            freq[page] = 1
            continue

        if policy == "fifo":
            victim = fifo_order.popleft()
            frames[frames.index(victim)] = page
            fifo_order.append(page)
        elif policy == "lru":
            victim = min(frames, key=lambda f: last_used.get(f, -1))
            frames[frames.index(victim)] = page
        elif policy == "lfu":
            victim = min(frames, key=lambda f: (freq.get(f, 0), last_used.get(f, -1)))
            frames[frames.index(victim)] = page
        elif policy == "optimal":
            future = reference_string[idx + 1 :]

            def next_use(p: int) -> int:
                return future.index(p) if p in future else len(reference_string) + 1

            victim = max(frames, key=next_use)
            frames[frames.index(victim)] = page
        else:
            raise ValueError(f"Unsupported paging policy: {policy}")
        last_used[page] = idx
        freq[page] = 1

    total = len(reference_string) or 1
    return {
        "policy": policy,
        "capacity": capacity,
        "hits": hits,
        "faults": faults,
        "hit_ratio": round(hits / total, 4),
    }


def detect_wait_for_deadlock(wait_graph: dict[str, list[str]]) -> tuple[bool, list[str]]:
    """Detects circular wait deadlocks in a Wait-For Graph using 3-color DFS."""
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done
    parent: dict[str, str] = {}

    def dfs(u: str) -> list[str] | None:
        state[u] = 1
        for v in wait_graph.get(u, []):
            if state.get(v, 0) == 1:
                cycle = [v, u]
                curr = u
                while curr in parent and parent[curr] != v:
                    curr = parent[curr]
                    cycle.append(curr)
                cycle.append(v)
                return list(reversed(cycle))
            if state.get(v, 0) == 0:
                parent[v] = u
                found = dfs(v)
                if found:
                    return found
        state[u] = 2
        return None

    for node in wait_graph:
        if state.get(node, 0) == 0:
            cycle = dfs(node)
            if cycle:
                return True, cycle
    return False, []


def bankers_safety_check(
    available: list[int],
    maximum: list[list[int]],
    allocation: list[list[int]],
) -> tuple[bool, list[int]]:
    """Banker's Algorithm for deadlock avoidance. Returns (is_safe, safe_sequence)."""
    n_proc = len(allocation)
    n_res = len(available)
    work = list(available)
    need = [[maximum[i][j] - allocation[i][j] for j in range(n_res)] for i in range(n_proc)]
    finish = [False] * n_proc
    sequence: list[int] = []

    while len(sequence) < n_proc:
        progressed = False
        for i in range(n_proc):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(n_res)):
                for j in range(n_res):
                    work[j] += allocation[i][j]
                finish[i] = True
                sequence.append(i)
                progressed = True
        if not progressed:
            return False, []

    return True, sequence
