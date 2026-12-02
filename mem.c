// Convienient functions for manipulating memory.
// we do not have standard libc functions,
// so we must impliment everything ourselves

#include "mem.h"

unsigned char *memcpy(unsigned char *dest, const unsigned char *src, int count)
{
	int i;
	for (i = 0; i<count; i++) dest [i] = src[i];
	return dest;
}
unsigned char *memset(unsigned char *dest, unsigned char val, int count)
{
	int i;
	for (i = 0; i<count; i++) dest [i] = val;
	return dest;
}
