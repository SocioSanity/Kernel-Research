# Working build for Colby's Multiboot kernel.
# The original makefile is preserved as Makefile.cmake.orig.

CC	:= gcc
LD	:= ld

CFLAGS	:= -m32 -ffreestanding -fno-pie -fno-pic -fno-stack-protector -fno-builtin -fno-asynchronous-unwind-tables -nostdinc -O -g -Wall -I.
ASFLAGS	:= -m32 -ffreestanding -fno-pie -fno-pic -nostdinc -I.
LDFLAGS	:= -m elf_i386 -nostdlib -T linker.ld

OBJS	:= boot.o main.o mem.o basicio.o scrn.o

.PHONY: all run iso test clean

all:	kernel.bin

kernel.bin:	$(OBJS) linker.ld
	$(LD) $(LDFLAGS) -o kernel.bin $(OBJS)
	@echo Done!

boot.o:	boot.S
	$(CC) $(ASFLAGS) -c boot.S -o boot.o

main.o:	main.c types.h mem.h basicio.h scrn.h
	$(CC) $(CFLAGS) -c main.c -o main.o

mem.o:	mem.c mem.h
	$(CC) $(CFLAGS) -c mem.c -o mem.o

basicio.o:	basicio.c basicio.h types.h
	$(CC) $(CFLAGS) -c basicio.c -o basicio.o

scrn.o:	scrn.c scrn.h types.h mem.h basicio.h
	$(CC) $(CFLAGS) -c scrn.c -o scrn.o

run:	kernel.bin
	qemu-system-i386 -kernel kernel.bin

iso:	kernel.bin
	mkdir -p isodir/boot/grub
	cp kernel.bin isodir/boot/kernel.bin
	printf '%s\n' \
		'set timeout=0' \
		'set default=0' \
		'menuentry "kernel" {' \
		'	multiboot /boot/kernel.bin' \
		'	boot' \
		'}' > isodir/boot/grub/grub.cfg
	grub-mkrescue -o kernel.iso isodir

test:	kernel.bin
	python3 test_vga.py

clean:
	rm -f $(OBJS) kernel.bin kernel.iso vga.dump
	rm -rf isodir
