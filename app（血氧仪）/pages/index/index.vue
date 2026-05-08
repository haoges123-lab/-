<template>
	<view class="wrap">
		<view class="dev-area">
			<view class="row">
				<view class="dev-cart small-cart">
					<view class="cart-title">红细胞</view>
					<view class="dev-data">{{ rbc }}</view>
				</view>
				<view class="dev-cart small-cart">
					<view class="cart-title">白细胞</view>
					<view class="dev-data">{{ wbc }}</view>
				</view>
			</view>
			
			<view class="row">
				<view class="dev-cart small-cart">
					<view class="cart-title">血小板</view>
					<view class="dev-data">{{ plt }}</view>
				</view>
				<view class="dev-cart small-cart">
					<view class="cart-title">血糖</view>
					<view class="dev-data">
						{{ glu }} 
						<text class="unit">mmol/L</text>
					</view>
				</view>
			</view>

			<view class="dev-cart mode-cart">
				<view class="cart-title">血脂</view>
				<view class="dev-data">{{ bl }}</view>
			</view>
			
			<view class="dev-cart mode-cart">
				<view class="cart-title">当前数据状态</view>
				<view class="dev-data" :class="{'warn-text': lei}">
					{{ lei ? '异常' : '正常' }}
				</view>
			</view>

			<view class="dev-cart mode-cart">
				<view class="cart-title">设备状态</view>
				<view class="dev-data" :style="{ color: online ? '#4cd964' : '#999' }">
					{{ online ? '● 在线' : '○ 离线' }}
				</view>
			</view>

			<view class="dev-cart mode-cart">
				<view class="cart-title">设备锁定状态</view>
				<view class="dev-data" :style="{ color: jies ? '#ff4d4f' : '#4cd964' }">
					{{ jies ? '🔒 已上锁' : '🔓 已解锁' }}
				</view>
			</view>

			<view class="row" style="justify-content: center; margin-top: 20rpx;">
				<button class="upload-btn" @click="handleUpload">手动触发数据上传</button>
			</view>
		</view>
	</view>
</template>

<script>
const { createCommonToken } = require('@/key.js')

export default {
	data() {
		return {
			rbc: '0.00',
			wbc: '0.00',
			plt: '0.00',
			glu: '0.00',
			bl: '0.00',
			lei: false,
			jies: true, // 初始为 true (已上锁)
			online: false, // 设备在线状态
			token: '',
			queryTimer: null
		}
	},
	onLoad() {
		const params = {
			author_key: 'uVdxdcWf9cNVadunJyU7R4c9ucezL7EJ0aPty9t1+b0=', 
			product_id: '0k2X7o2PRh', 
			device_name: 'three' 
		};
		this.token = createCommonToken(params);
	},
	onShow() {
		this.fetchSensorData();
		this.queryTimer = setInterval(() => { this.fetchSensorData(); }, 3000);
	},
	onUnload() {
		if(this.queryTimer) {
			clearInterval(this.queryTimer);
			this.queryTimer = null;
		}
	},
	methods: {
		/**
		 * 点击上传：
		 * 1. 改变 jies 为 false (解锁状态)
		 * 2. 指令完成后回到 true (上锁状态)
		 */
		handleUpload() {
			// 点击瞬间，本地状态设为“已解锁”
			this.jies = false;
			
			uni.showLoading({ title: '指令发送中' });
			
			uni.request({
				url: 'https://iot-api.heclouds.com/thingmodel/set-device-property',
				method: 'POST',
				header: { 
					'authorization': this.token, 
					'Content-Type': 'application/json' 
				},
				data: { 
					product_id: '0k2X7o2PRh', 
					device_name: 'three', 
					params: { "shangc": true } 
				},
				success: (res) => {
					uni.showToast({ title: '指令已下发', icon: 'success' });
				},
				fail: () => {
					uni.showToast({ title: '下发失败', icon: 'error' });
				},
				complete: () => {
					uni.hideLoading();
					// 指令流程结束（无论成功失败），回到“已上锁”状态
					this.jies = true;
				}
			});
		},

		parseOneNetBool(val) {
			return (val === true || val === 1 || String(val) === 'true' || String(val) === '1');
		},

		/**
		 * 纯读取操作 (去掉了对 jies 的解析)
		 */
		fetchSensorData() {
			// 并行请求：获取属性数据和设备在线状态
			Promise.all([
				this.fetchDeviceProperties(),
				this.fetchDeviceOnlineStatus()
			]);
		},

		fetchDeviceProperties() {
			return new Promise((resolve) => {
				uni.request({
					url: 'https://iot-api.heclouds.com/thingmodel/query-device-property',
					method: 'GET',
					data: {
						product_id: '0k2X7o2PRh',
						device_name: 'three'
					},
					header: { 'authorization': this.token },
					success: (res) => {
						if (res.data && res.data.code === 0 && res.data.data) {
							const props = res.data.data;

							// 解析数值
							['rbc', 'wbc', 'plt', 'glu', 'bl'].forEach(id => {
								const p = props.find(i => i.identifier === id);
								if (p) this[id] = p.value;
							});

							// 仅解析异常状态 lei，不再干涉 jies
							const leiProp = props.find(i => i.identifier === 'lei');
							if (leiProp) this.lei = this.parseOneNetBool(leiProp.value);
						}
						resolve();
					},
					fail: () => resolve()
				});
			});
		},

		fetchDeviceOnlineStatus() {
			return new Promise((resolve) => {
				uni.request({
					url: 'https://iot-api.heclouds.com/device/info',
					method: 'GET',
					data: {
						product_id: '0k2X7o2PRh',
						device_name: 'three'
					},
					header: { 'authorization': this.token },
					success: (res) => {
						// OneNET 返回在线状态：online=true 表示在线
						if (res.data && res.data.code === 0 && res.data.data) {
							this.online = res.data.data.online === true || res.data.data.online === 1;
						} else {
							this.online = false;
						}
						resolve();
					},
					fail: () => {
						this.online = false;
						resolve();
					}
				});
			});
		}
	}
}
</script>

<style>
.wrap { padding: 20rpx; background-color: #f5f7fa; min-height: 100vh; }
.row { display: flex; justify-content: space-between; margin-bottom: 15rpx; }
.dev-cart { background-color: #ffffff; border-radius: 12rpx; display: flex; flex-direction: column; align-items: center; justify-content: center; box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.05); }
.small-cart { width: 48%; height: 130rpx; }
.mode-cart { width: 100%; height: 130rpx; margin-bottom: 15rpx; }
.cart-title { font-size: 22rpx; color: #999; margin-bottom: 6rpx; }
.dev-data { font-size: 32rpx; font-weight: bold; color: #333; }
.warn-text { color: #ff4d4f !important; } 
.unit { font-size: 18rpx; margin-left: 4rpx; color: #666; }
.upload-btn { width: 100%; background-color: #007aff; color: white; border-radius: 12rpx; font-size: 28rpx; height: 80rpx; line-height: 80rpx; margin-bottom: 30rpx;}
</style>