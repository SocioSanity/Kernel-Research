// basicio.h - inbyte / outbyte port I/O

#ifndef BASICIO_H
#define BASICIO_H

#include "types.h"

uint8_t inbyte (uint16_t port);
void outbyte (uint16_t port, uint8_t data);

#endif
