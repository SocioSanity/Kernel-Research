#!/usr/bin/env python3
"""Boot kernel.bin in headless QEMU and require "Hello World!" on the VGA text screen."""

import os
import socket
import subprocess
import sys
import time

SOCK = "/tmp/colby-kernel-monitor.sock"
DUMP = "vga.dump"
EXPECTED = b"Hello World!"
ATTR = 0xF0
VGA_ADDR = "0xB8000"
VGA_LEN = 80 * 25 * 2


def recv_available(sock):
    sock.settimeout(0.2)
    chunks = []
    try:
        while True:
            data = sock.recv(4096)
            if not data:
                break
            chunks.append(data)
    except socket.timeout:
        pass
    return b"".join(chunks)


def main():
    if os.path.exists(SOCK):
        os.unlink(SOCK)
    if os.path.exists(DUMP):
        os.unlink(DUMP)

    proc = subprocess.Popen(
        [
            "qemu-system-i386",
            "-kernel", "kernel.bin",
            "-m", "32M",
            "-display", "none",
            "-no-reboot",
            "-monitor", "unix:%s,server,nowait" % SOCK,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )

    try:
        for _ in range(50):
            if os.path.exists(SOCK):
                break
            if proc.poll() is not None:
                err = proc.stderr.read().decode("utf-8", "replace")
                sys.stderr.write(err)
                sys.exit("QEMU exited before the monitor socket was ready")
            time.sleep(0.1)
        else:
            sys.exit("QEMU monitor socket did not appear")

        # The kernel prints before it halts. Give it a moment, then dump VGA RAM.
        time.sleep(0.5)
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.connect(SOCK)
        recv_available(sock)
        sock.sendall(("pmemsave %s %d %s\n" % (VGA_ADDR, VGA_LEN, DUMP)).encode())
        time.sleep(0.3)
        reply = recv_available(sock)
        sock.sendall(b"quit\n")
        sock.close()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)

        if not os.path.exists(DUMP) or os.path.getsize(DUMP) < VGA_LEN:
            sys.stderr.write(reply.decode("utf-8", "replace"))
            sys.exit("QEMU did not write %s" % DUMP)

        data = open(DUMP, "rb").read(VGA_LEN)
        got = bytes(data[i * 2] for i in range(len(EXPECTED)))
        attrs = [data[i * 2 + 1] for i in range(VGA_LEN // 2)]
        rest = bytes(data[i * 2] for i in range(len(EXPECTED), VGA_LEN // 2))
        if got != EXPECTED or any(a != ATTR for a in attrs) or any(c != 0x20 for c in rest):
            preview = "".join(chr(b) if 32 <= b < 127 else "." for b in data[0::2][:80])
            sys.stderr.write("VGA row 0: %r\n" % preview)
            sys.stderr.write("chars %r first attrs %s\n" % (got, attrs[:len(EXPECTED)]))
            sys.exit(1)
        print("PASS: VGA text is Hello World!")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=5)
        if os.path.exists(SOCK):
            os.unlink(SOCK)


if __name__ == "__main__":
    main()
