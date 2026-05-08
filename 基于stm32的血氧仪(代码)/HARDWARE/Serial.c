#include "serial.h"
#include <stdarg.h>
#include <string.h>
#include <stdio.h>

/* 环形缓冲区定义 */
#define RX_FIFO_SIZE 256
static uint8_t rx_fifo[RX_FIFO_SIZE];
static volatile uint16_t rx_fifo_head = 0;
static volatile uint16_t rx_fifo_tail = 0;

/**
  * @brief  向环形缓冲区写入一个字节（中断调用）
  */
static void fifo_put(uint8_t data) {
    uint16_t next_head = (rx_fifo_head + 1) % RX_FIFO_SIZE;
    if (next_head != rx_fifo_tail) {
        rx_fifo[rx_fifo_head] = data;
        rx_fifo_head = next_head;
    }
}

/**
  * @brief  从环形缓冲区读取一个字节
  * @retval 1:成功，0:缓冲区空
  */
int Serial_GetByte(uint8_t *data) {
    if (rx_fifo_head == rx_fifo_tail) {
        return 0;
    }
    *data = rx_fifo[rx_fifo_tail];
    rx_fifo_tail = (rx_fifo_tail + 1) % RX_FIFO_SIZE;
    return 1;
}

/**
  * @brief  串口1初始化 (PA9 TX, PA10 RX, 115200)
  */
void Serial_Init(void) {
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1, ENABLE);
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
    
    GPIO_InitTypeDef GPIO_InitStructure;
    // TX: PA9
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_9;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &GPIO_InitStructure);
     
    // RX: PA10
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_10;
    GPIO_Init(GPIOA, &GPIO_InitStructure);
    
    USART_InitTypeDef USART_InitStructure;
    USART_InitStructure.USART_BaudRate = 115200;
    USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
    USART_InitStructure.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;
    USART_InitStructure.USART_Parity = USART_Parity_No;
    USART_InitStructure.USART_StopBits = USART_StopBits_1;
    USART_InitStructure.USART_WordLength = USART_WordLength_8b;
    USART_Init(USART1, &USART_InitStructure);
    
    USART_ITConfig(USART1, USART_IT_RXNE, ENABLE);
    
    NVIC_InitTypeDef NVIC_InitStructure;
    NVIC_InitStructure.NVIC_IRQChannel = USART1_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;
    NVIC_Init(&NVIC_InitStructure);
    
    USART_Cmd(USART1, ENABLE);
}

/**
  * @brief  串口中断处理函数
  */
void USART1_IRQHandler(void) {
    if (USART_GetITStatus(USART1, USART_IT_RXNE) != RESET) {
        uint8_t data = USART_ReceiveData(USART1);
        fifo_put(data);
    }
}

/* ---------------- 基础发送函数 ---------------- */

void Serial_SendByte(uint8_t Byte) {
    USART_SendData(USART1, Byte);
    while (USART_GetFlagStatus(USART1, USART_FLAG_TXE) == RESET);
}

void Serial_SendString(char *String) {
    for (uint8_t i = 0; String[i] != '\0'; i++) {
        Serial_SendByte(String[i]);
    }
}

void Serial_Printf(char *format, ...) {
    char String[SERIAL_RX_BUFFER_SIZE];
    va_list arg;
    va_start(arg, format);
    vsnprintf(String, sizeof(String), format, arg);
    va_end(arg);
    Serial_SendString(String);
}
