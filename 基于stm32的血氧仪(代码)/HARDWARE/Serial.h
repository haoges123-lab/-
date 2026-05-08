#ifndef __SERIAL_H
#define __SERIAL_H

#include "stm32f10x.h"
#include <stdint.h>

#define SERIAL_RX_BUFFER_SIZE 256   // 接收缓冲区大小

void Serial_Init(void);
void Serial_SendByte(uint8_t Byte);
void Serial_SendString(char *String);
void Serial_Printf(char *format, ...);

int Serial_GetByte(uint8_t *data);

#endif
