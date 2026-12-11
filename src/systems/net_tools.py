"""Computer Networks Tools: IPv4 CIDR/VLSM Calculator & Multi-Threaded Raw TCP HTTP/1.1 Server."""

from __future__ import annotations

import ipaddress
import json
import math
import socket
import threading
from typing import Callable


def analyze_cidr(cidr: str) -> dict:
    """Computes full IPv4 subnet breakdown from CIDR notation (e.g., 192.168.10.0/24)."""
    net = ipaddress.IPv4Network(cidr, strict=False)
    total_addresses = net.num_addresses
    usable_hosts = max(0, total_addresses - 2) if net.prefixlen <= 30 else total_addresses
    hosts = list(net.hosts()) if net.prefixlen <= 30 else [net.network_address]
    first_usable = str(hosts[0]) if hosts else None
    last_usable = str(hosts[-1]) if hosts else None

    return {
        "cidr": str(net),
        "network_address": str(net.network_address),
        "broadcast_address": str(net.broadcast_address),
        "subnet_mask": str(net.netmask),
        "wildcard_mask": str(net.hostmask),
        "prefix_length": net.prefixlen,
        "total_addresses": total_addresses,
        "usable_hosts": usable_hosts,
        "first_usable": first_usable,
        "last_usable": last_usable,
    }


def allocate_vlsm(base_cidr: str, requirements: list[tuple[str, int]]) -> list[dict]:
    """Allocates Variable-Length Subnet Masks (VLSM) largest-first without overlap."""
    base = ipaddress.IPv4Network(base_cidr, strict=False)
    sorted_reqs = sorted(requirements, key=lambda x: x[1], reverse=True)
    current_ip = int(base.network_address)
    end_ip = int(base.broadcast_address)
    allocations = []

    for name, needed_hosts in sorted_reqs:
        if needed_hosts <= 0:
            raise ValueError(f"Host count for {name} must be positive")
        host_bits = math.ceil(math.log2(needed_hosts + 2))
        prefix = 32 - host_bits
        block_size = 2**host_bits

        # Align current_ip to subnet boundary
        if current_ip % block_size != 0:
            current_ip += block_size - (current_ip % block_size)

        if current_ip + block_size - 1 > end_ip:
            raise ValueError(f"Insufficient address space in {base_cidr} for subnet '{name}'")

        subnet = ipaddress.IPv4Network((ipaddress.IPv4Address(current_ip), prefix))
        info = analyze_cidr(str(subnet))
        info["name"] = name
        info["requested_hosts"] = needed_hosts
        allocations.append(info)
        current_ip += block_size

    return allocations


class RawSocketHttpServer:
    """Minimal multi-threaded HTTP/1.1 server built directly on raw TCP sockets."""

    def __init__(self, host: str = "127.0.0.1", port: int = 0):
        self.host = host
        self.port = port
        self.routes: dict[tuple[str, str], Callable[[dict], tuple[int, dict]]] = {}
        self._sock: socket.socket | None = None
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def route(self, method: str, path: str, handler: Callable[[dict], tuple[int, dict]]) -> None:
        self.routes[(method.upper(), path)] = handler

    def start(self) -> int:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind((self.host, self.port))
        self._sock.listen(32)
        self._sock.settimeout(0.2)
        self.port = self._sock.getsockname()[1]
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()
        return self.port

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)
        if self._sock:
            self._sock.close()
            self._sock = None

    def _accept_loop(self) -> None:
        assert self._sock is not None
        while not self._stop_event.is_set():
            try:
                conn, addr = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            threading.Thread(target=self._handle_client, args=(conn, addr), daemon=True).start()

    def _handle_client(self, conn: socket.socket, _addr) -> None:
        with conn:
            conn.settimeout(2.0)
            try:
                raw = conn.recv(8192).decode("utf-8", errors="replace")
            except OSError:
                return
            if not raw:
                return

            lines = raw.split("\r\n")
            request_line = lines[0].split(" ")
            if len(request_line) < 2:
                return
            method, path = request_line[0].upper(), request_line[1]

            handler = self.routes.get((method, path))
            if handler:
                status, payload = handler({"method": method, "path": path})
            else:
                status, payload = 404, {"error": "Not Found", "path": path}

            reason = {200: "OK", 201: "Created", 400: "Bad Request", 404: "Not Found"}.get(status, "OK")
            body = json.dumps(payload).encode("utf-8")
            response = (
                f"HTTP/1.1 {status} {reason}\r\n"
                f"Content-Type: application/json\r\n"
                f"Content-Length: {len(body)}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("utf-8") + body
            conn.sendall(response)
