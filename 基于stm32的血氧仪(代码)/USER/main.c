#include "stm32f10x.h"
#include "delay.h"
#include "esp01s.h"
#include "serial.h"
#include <string.h>
#include <stdio.h>
#include "blood_data.h"
#include "LED.h"

uint32_t last_report_time = 0; 
uint8_t jies = 0;       // 由 App 控制（0表示允许发送，1表示停止？请根据实际调整）
uint16_t data_index = 0; // 当前发送到的行号
uint32_t timer_count = 0;

/* --- 解析专用缓冲区 --- */
char cmd_cache[512];
uint16_t cache_idx = 0;

/**
 * @brief 解析 MQTT 接收到的属性设置命令，支持 jies 和 shangc
 */
void MQTT_Parse_Only(char *str) {
    char *ptr;

    // 检查是否包含属性设置标识（兼容 "thing/property/set"）
    if (strstr(str, "thing/property/set") != NULL) {
        
        // 解析 jies（更新全局变量 jies）
        ptr = strstr(str, "\"jies\"");
        if (ptr != NULL) {
            ptr = strchr(ptr, ':');
            if (ptr != NULL) {
                ptr++; 
                while(*ptr == ' ' || *ptr == '\"') ptr++;
                if (strncmp(ptr, "true", 4) == 0 || *ptr == '1') {
                    jies = 0;   // true → 0（业务定义）
                } else if (strncmp(ptr, "false", 5) == 0 || *ptr == '0') {
                    jies = 1;   // false → 1
                }
            }
        }
        
        // 解析 shangc：若值为 true/1，则立即上传一次数据，并自增索引
        ptr = strstr(str, "\"shangc\"");
        if (ptr != NULL) {
            ptr = strchr(ptr, ':');
            if (ptr != NULL) {
                ptr++; // 跳过冒号
                while(*ptr == ' ' || *ptr == '\"') ptr++;
                if (strncmp(ptr, "true", 4) == 0 || *ptr == '1') {
                    // 使用当前 data_index 指向的数据上传
                    BloodRecord current = BloodTable[data_index];
                    ESP_SendBloodData(current.rbc, current.wbc, current.plt, current.glu, current.bl);
                    delay_ms(500);
                    ESP_SendStatusData(current.lei, jies); // 使用最新的 jies 值
                    delay_ms(300);
                    
                    // 索引自增，准备下一轮新数据
                    data_index++;
                    if (data_index >= DATA_COUNT) {
                        data_index = 0;
                    }
                }
            }
        }
    }
}

/**
 * @brief 串口流检查，逐字节缓存并按行解析
 */
void MQTT_Check_Serial_Stream(void) {
    uint8_t byte;
    while (Serial_GetByte(&byte)) {
        if (cache_idx < 511) {
            cmd_cache[cache_idx++] = byte;
        }

        // 遇到换行符或回车符时处理一行
        if (byte == '\n' || byte == '\r') {
            if (cache_idx > 5) { // 忽略太短的杂乱字符
                cmd_cache[cache_idx] = '\0';
                MQTT_Parse_Only(cmd_cache);
            }
            cache_idx = 0;
        }
    }
}

int main(void) 
{
    //初始化
    SystemInit(); //初始化
    delay_init(72);//延时初始化
    LED_init();//LED灯初始化
    Serial_Init();//串口初始化
    ESP_Init();

    while (1)  
    {
        MQTT_Check_Serial_Stream();          // 实时处理接收到的命令
        
        BloodRecord current = BloodTable[data_index]; // 当前要发送的数据

        if (jies == 0) 
        {
            last_report_time = 0;
            // 如果业务需要在此上报当前状态，可取消下面注释
            // ESP_SendStatusData(current.lei, jies);
        }
        else // jies == 1
        {
            // 自动定时上传（每 1000ms）
            last_report_time++;
            if (last_report_time >= 1000)
            {
                ESP_SendBloodData(current.rbc, current.wbc, current.plt, current.glu, current.bl);
                delay_ms(500); // 必须的小延时
                ESP_SendStatusData(current.lei, jies);
                delay_ms(300);

                data_index++; // 轮换到下一组数据
                if (data_index >= DATA_COUNT) {
                    data_index = 0;
                }
                last_report_time = 0;
            }
        }
        delay_ms(1);
    }
}
