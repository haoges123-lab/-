#ifndef __BLOOD_DATA_H
#define __BLOOD_DATA_H

#include "stm32f10x.h"

typedef struct {
    float rbc;  // 红细胞
    float wbc;  // 白细胞
    float plt;  // 血小板
    float glu;  // 血糖
    float bl;   // 血脂
    uint8_t lei; // 0-正常, 1-异常
} BloodRecord;

// 数据总量
#define DATA_COUNT 200

// 外部声明数据表
extern const BloodRecord BloodTable[DATA_COUNT];

#endif
