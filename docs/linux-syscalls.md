# Linux System Calls & `strace` Quick Reference

Notes & practical commands from Operating Systems (`CP353001`) lab work on Linux / WSL.

## Common System Call Categories

| Category | Syscalls | Purpose |
| :--- | :--- | :--- |
| **Process Control** | `fork`, `execve`, `waitpid`, `exit_group`, `getpid` | Process creation, image replacement, synchronization |
| **File I/O** | `openat`, `read`, `write`, `close`, `lseek`, `statx` | File descriptor operations & metadata |
| **Memory** | `brk`, `mmap`, `munmap`, `mprotect` | Heap growth & virtual memory mappings |
| **IPC & Network** | `pipe2`, `socket`, `bind`, `listen`, `accept`, `connect` | Pipes and TCP/UDP socket communication |

## Tracing Processes with `strace`

```bash
# Trace syscalls executed by ls or pwd
strace -o pwd.trace pwd

# Summarize syscall frequency and execution time
strace -c ls -la

# Filter only file-related and network-related syscalls
strace -e trace=file,network curl -s https://example.com > /dev/null
```
