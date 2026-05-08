#include "stm32f10x.h"                  // Device header
#include "LED.h"
#include "delay.h"

void	LED_init()
{
		/*开启时钟*/
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC, ENABLE);	//开启GPIOA的时钟
															//使用各个外设前必须开启时钟，否则对外设的操作无效
	/*GPIO初始化*/
	GPIO_InitTypeDef GPIO_InitStructure;					//定义结构体变量
	
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;		//GPIO模式，赋值为推挽输出模式
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_13;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;		//GPIO速度，赋值为50MHz
	GPIO_Init(GPIOC, &GPIO_InitStructure);					//将赋值后的构体变量传递给GPIO_Init函数
	GPIO_ResetBits(GPIOC, GPIO_Pin_13);
}
void	led_test()
{
	GPIO_ResetBits(GPIOC, GPIO_Pin_13);
	delay_ms(500);										//延时500ms
	GPIO_SetBits(GPIOC, GPIO_Pin_13);
	delay_ms(500);		
}
