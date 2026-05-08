#ifndef __ESP01S_H
#define __ESP01S_H

#include "stm32f10x.h"

// 第一组：发送血液指标数据 (rbc, wbc, plt, glu, bl)
void ESP_SendBloodData(float rbc, float wbc, float plt, float glu, float bl);

// 第二组：发送状态开关数据 (lei, jies)
void ESP_SendStatusData(uint8_t lei, uint8_t jies);

// 基础功能函数
void ESP_Init(void);
void ESP_SendCommand(const char *cmd, uint32_t delay_ms);
void ESP_ReplySetProperty(const char *id);

#endif
