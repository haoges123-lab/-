#include "stm32f10x.h"
#include <string.h>
#include <stdio.h>
#include "serial.h"
#include "delay.h"
#include "esp01s.h"

static char mqtt_cmd[512];

/**
 * @brief 发送血液指标数据到 OneNET (第一串)
 * @param rbc, wbc, plt, glu, bl 浮点数值
 */
void ESP_SendBloodData(float rbc, float wbc, float plt, float glu, float bl)
{
    // 构造 JSON 报文，适配 ProductID: 0k2X7o2PRh, DeviceName: three
    // 使用 %g 自动适配整数或浮点数显示
    sprintf(mqtt_cmd, 
        "AT+MQTTPUB=0,\"$sys/0k2X7o2PRh/three/thing/property/post\",\"{\\\"id\\\":\\\"123\\\"\\,\\\"params\\\":{\\\"rbc\\\":{\\\"value\\\":%g\\}\\,\\\"wbc\\\":{\\\"value\\\":%g\\}\\,\\\"plt\\\":{\\\"value\\\":%g\\}\\,\\\"glu\\\":{\\\"value\\\":%g\\}\\,\\\"bl\\\":{\\\"value\\\":%g\\}}}\",0,0",
        rbc, wbc, plt, glu, bl);
    
    ESP_SendCommand(mqtt_cmd, 1000);
}

/**
 * @brief 发送开关状态数据到 OneNET (第二串)
 * @param lei, jies (0为false, 1为true)
 */
void ESP_SendStatusData(uint8_t lei, uint8_t jies)
{
    // 将 0/1 转换为 JSON 识别的 true/false 字符串
    char *s_lei = lei ? "true" : "false";
    char *s_jies = (jies == 0) ? "true" : "false";

    // 构造 JSON 报文
    sprintf(mqtt_cmd, 
        "AT+MQTTPUB=0,\"$sys/0k2X7o2PRh/three/thing/property/post\",\"{\\\"id\\\":\\\"123\\\"\\,\\\"params\\\":{\\\"lei\\\":{\\\"value\\\":%s\\}\\,\\\"jies\\\":{\\\"value\\\":%s\\}}}\",0,0",
        s_lei, s_jies);
    
    ESP_SendCommand(mqtt_cmd, 1000);
}

/**
 * @brief 发送 AT 指令封装
 */
void ESP_SendCommand(const char *cmd, uint32_t delay)
{
    Serial_SendString((char *)cmd);
    Serial_SendString("\r\n");
    delay_ms(delay);
}

/**
 * @brief ESP-01S 初始化 (针对新设备: three)
 */
void ESP_Init(void)
{
    // 1. 基础测试与复位
    ESP_SendCommand("AT", 1000);
    delay_ms(1000);
    
    ESP_SendCommand("AT+RST", 1000);
    delay_ms(3000);
    
    // 2. WiFi 模式设置
    ESP_SendCommand("AT+CWMODE=1", 1000);
    delay_ms(1000);
    
    // 3. 连接 WiFi
    ESP_SendCommand("AT+CWJAP=\"MEETFAN\",\"80238023\"", 1000);
    delay_ms(5000);
    
    // 4. 配置 MQTT 用户信息 (设备: three)
    // 注意：此处 Token 需要根据你的新设备 three 重新生成，目前沿用结构但更新了设备名
    // 如果连接失败，请确认 sign 部分是否与 three 设备匹配
    ESP_SendCommand("AT+MQTTUSERCFG=0,1,\"three\",\"0k2X7o2PRh\",\"version=2018-10-31&res=products%2F0k2X7o2PRh%2Fdevices%2Fthree&et=1806324785&method=md5&sign=K3l5cKcVRXnQILPgAkpr8g%3D%3D\",0,0,\"\"", 2000);
    delay_ms(3000);
    
    // 5. 连接 MQTT 服务器
    ESP_SendCommand("AT+MQTTCONN=0,\"mqtts.heclouds.com\",1883,1", 1000);
    delay_ms(3000);
    
    // 6. 订阅回复主题 (同步更新为 three)
    ESP_SendCommand("AT+MQTTSUB=0,\"$sys/0k2X7o2PRh/three/thing/property/post/reply\",1", 1000);
    delay_ms(1000);
    
    ESP_SendCommand("AT+MQTTSUB=0,\"$sys/0k2X7o2PRh/three/thing/property/set\",1", 1000);
    delay_ms(1000);
}
/**
 * @brief 回复 OneNET 属性设置指令 (ACK)
 * @param id 接收到的指令 ID 字符串
 */
void ESP_ReplySetProperty(const char *id)
{
    // 构造回复 JSON: {"id":"xxx","code":200,"msg":"success"}
    // 注意：这里的转义字符较多，确保格式准确
    sprintf(mqtt_cmd, 
        "AT+MQTTPUB=0,\"$sys/0k2X7o2PRh/three/thing/property/set_reply\",\"{\\\"id\\\":\\\"%s\\\"\\,\\\"code\\\":200\\,\\\"msg\\\":\\\"success\\\"}\",0,0",
        id);
    
    ESP_SendCommand(mqtt_cmd, 100); // 回复不需要太长延迟
}
