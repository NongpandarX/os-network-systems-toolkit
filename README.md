# OS, Computer Networks & Architecture Systems Toolkit

A polyglot (**Python 3** + **Java**) systems engineering toolkit implementing core Operating Systems algorithms, IPv4 CIDR/VLSM network planning, a multi-threaded raw TCP socket HTTP/1.1 server, and an Object-Oriented CPU Cache & IEEE-754 simulator.

> **Author:** Thananchai Pantharach (นายธนันชัย พันธราช) — Computer Science Year 3, Khon Kaen University  
> **Courses Applied:** Operating Systems & System Calls (`CP353001`), Computer Networks (`CP352005`), Computer Architecture (`CP351004`), Object-Oriented Programming (`CP351003`)

## Included Modules

| Domain | Components | Language |
| :--- | :--- | :--- |
| **Operating Systems** | CPU Schedulers (`FCFS`, `SJF`, `Round Robin`), Virtual Memory Paging (`FIFO`, `LRU`, `Optimal`), Banker's Deadlock Avoidance | Python 3 |
| **Computer Networks** | IPv4 CIDR Analyzer, VLSM Subnet Partitioning, Multi-Threaded Raw TCP Socket HTTP/1.1 Server | Python 3 |
| **Computer Architecture** | N-Way Set-Associative LRU Cache Simulator, IEEE-754 Single-Precision Binary Inspector | Java |

## Quick Start

```bash
# Run Python OS & Network test suite
python -m unittest discover -s tests -v

# Run CLI simulation report
python cli.py

# Compile & test Java CPU Cache Simulator
javac java-arch/CacheSimulator.java
java -cp java-arch CacheSimulator --test
```
