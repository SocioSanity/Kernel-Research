# Kernel-Research

Colby's 2016 hobby x86 Multiboot kernel. `boot.S` puts a Multiboot header in the image, sets a 16KB stack, and calls `cmain`. The linker script loads the kernel at 1MB. `main.c` clears the VGA text screen and prints `Hello World!`. `scrn.c` is the VGA driver (and `itoa` / `printf`); `mem.c` is `memcpy` / `memset`; `basicio.c` wraps the `inb` / `outb` port instructions.

The sources checked in here had transcription typos and did not build. Those are fixed. Nothing else was added: there is no IDT, keyboard driver, or shell.

## Build and run

Requires a 32-bit freestanding gcc (`gcc-multilib`), GNU ld, `qemu-system-i386`, and, for the ISO, `grub-mkrescue` and `xorriso`.

```sh
make        # build kernel.bin
make run    # qemu-system-i386 -kernel kernel.bin
make iso    # kernel.iso via grub-mkrescue
make test   # headless QEMU boot; fail unless the VGA text is Hello World!
make clean
```

The original makefile is preserved as `Makefile.cmake.orig`. It pointed `ld` at `link.ld`, had no recipe for `boot.S`, and did not pass `-m32`, `-ffreestanding`, or `-nostdlib`.
