// scrn.h - VGA text output

#ifndef SCRN_H
#define SCRN_H

#include "types.h"

void scroll(void);
void putchar (uint8_t c);
void puts(unsigned char *str);
void itoa (char *buf, int base, int d);
void printf (const char *format, ...);
void clear();
void vga_init(void);

#endif
