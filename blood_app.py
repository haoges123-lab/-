import tkinter as tk
from tkinter import ttk, messagebox
import paho.mqtt.client as mqtt
import random
import string
import mysql.connector
from datetime import datetime
import threading

PRODUCT_ID = "0k2X7o2PRh"
DEVICE_NAME = "three"
MQTT_SERVER = "mqtts.heclouds.com"
MQTT_PORT = 1883

TOPIC_SET = f"$sys/{PRODUCT_ID}/{DEVICE_NAME}/thing/property/set"
TOPIC_POST_REPLY = f"$sys/{PRODUCT_ID}/{DEVICE_NAME}/thing/property/post/reply"

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "123456",
    "database": "blood_app",
}


class BloodApp:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("智能血氧仪控制台")
        self.window.geometry("600x500")

        self.client = None
        self.auth_code = ""
        self.pending_data = {}
        self.is_unlocked = False

        self.setup_ui()
        self.connect_mqtt()
        self.init_database()

    def setup_ui(self):
        title_frame = tk.Frame(self.window, bg="#2c3e50", height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(
            title_frame,
            text="智能血氧仪数据管理系统",
            font=("Microsoft YaHei", 20, "bold"),
            fg="white",
            bg="#2c3e50",
        )
        title_label.pack(pady=20)

        main_frame = tk.Frame(self.window, bg="#ecf0f1")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        status_frame = tk.LabelFrame(
            main_frame,
            text="连接状态",
            font=("Microsoft YaHei", 12),
            bg="#ecf0f1",
            padx=10,
            pady=10,
        )
        status_frame.pack(fill=tk.X, pady=(0, 15))

        self.status_label = tk.Label(
            status_frame,
            text="● 未连接",
            font=("Microsoft YaHei", 11),
            fg="#e74c3c",
            bg="#ecf0f1",
        )
        self.status_label.pack()

        auth_frame = tk.LabelFrame(
            main_frame,
            text="身份码生成",
            font=("Microsoft YaHei", 12),
            bg="#ecf0f1",
            padx=10,
            pady=10,
        )
        auth_frame.pack(fill=tk.X, pady=(0, 15))

        self.auth_label = tk.Label(
            auth_frame,
            text="未生成",
            font=("Consolas", 18, "bold"),
            fg="#2c3e50",
            bg="#ecf0f1",
            width=15,
        )
        self.auth_label.pack(pady=5)

        self.auth_entry = tk.Entry(
            auth_frame, font=("Consolas", 14), justify="center", state="readonly"
        )
        self.auth_entry.pack(fill=tk.X, pady=5)

        btn_frame = tk.Frame(auth_frame, bg="#ecf0f1")
        btn_frame.pack(pady=5)

        self.unlock_btn = tk.Button(
            btn_frame,
            text="① 解锁状态",
            font=("Microsoft YaHei", 12),
            bg="#3498db",
            fg="white",
            activebackground="#2980b9",
            relief=tk.FLAT,
            padx=20,
            pady=8,
            command=self.unlock_device,
        )
        self.unlock_btn.pack(side=tk.LEFT, padx=5)

        self.copy_btn = tk.Button(
            btn_frame,
            text="复制身份码",
            font=("Microsoft YaHei", 10),
            bg="#95a5a6",
            fg="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            command=self.copy_auth_code,
        )
        self.copy_btn.pack(side=tk.LEFT, padx=5)

        data_frame = tk.LabelFrame(
            main_frame,
            text="血液检测数据",
            font=("Microsoft YaHei", 12),
            bg="#ecf0f1",
            padx=10,
            pady=10,
        )
        data_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.upload_btn = tk.Button(
            data_frame,
            text="② 开始上传并保存",
            font=("Microsoft YaHei", 14, "bold"),
            bg="#27ae60",
            fg="white",
            activebackground="#1e8449",
            relief=tk.FLAT,
            padx=30,
            pady=10,
            command=self.start_upload,
        )
        self.upload_btn.pack(pady=10)

        tree_frame = tk.Frame(data_frame, bg="#ecf0f1")
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("auth_code", "rbc", "wbc", "plt", "glu", "bl", "time")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=6)

        col_names = ["身份码", "红细胞", "白细胞", "血小板", "血糖", "血脂", "时间"]
        for col, name in zip(columns, col_names):
            self.tree.heading(col, text=name)
            self.tree.column(col, width=80, anchor="center")

        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.log_frame = tk.LabelFrame(
            main_frame,
            text="操作日志",
            font=("Microsoft YaHei", 12),
            bg="#ecf0f1",
            padx=10,
            pady=5,
        )
        self.log_frame.pack(fill=tk.X)

        self.log_text = tk.Text(
            self.log_frame,
            height=6,
            font=("Consolas", 9),
            bg="#2c3e50",
            fg="#ecf0f1",
            relief=tk.FLAT,
        )
        self.log_text.pack(fill=tk.X)

        self.load_history()

    def log(self, msg):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {msg}\n")
        self.log_text.see(tk.END)

    def connect_mqtt(self):
        try:
            self.client = mqtt.Client(client_id=DEVICE_NAME)
            self.client.on_connect = self.on_connect
            self.client.on_message = self.on_message
            self.client.connect(MQTT_SERVER, MQTT_PORT, 60)
            self.client.loop_start()
            self.log("正在连接MQTT服务器...")
        except Exception as e:
            messagebox.showerror("连接错误", f"MQTT连接失败: {e}")
            self.log(f"连接失败: {e}")

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.status_label.config(text="● 已连接", fg="#27ae60")
            self.log("MQTT连接成功")
            client.subscribe(TOPIC_POST_REPLY)
            self.log(f"已订阅: {TOPIC_POST_REPLY}")
        else:
            self.status_label.config(text="● 连接失败", fg="#e74c3c")
            self.log(f"连接失败，rc={rc}")

    def on_message(self, client, userdata, msg):
        payload = msg.payload.decode("utf-8")
        self.log(f"收到消息: {payload[:100]}...")

        try:
            if '"rbc"' in payload or '"wbc"' in payload:
                import json

                data = json.loads(payload)
                params = data.get("data", {}).get("params", {})

                if params:
                    self.pending_data = {
                        "rbc": params.get("rbc", {}).get("value", 0),
                        "wbc": params.get("wbc", {}).get("value", 0),
                        "plt": params.get("plt", {}).get("value", 0),
                        "glu": params.get("glu", {}).get("value", 0),
                        "bl": params.get("bl", {}).get("value", 0),
                        "lei": params.get("lei", {}).get("value", False),
                    }
                    self.window.after(0, self.process_uploaded_data)
        except Exception as e:
            self.log(f"解析错误: {e}")

    def generate_auth_code(self):
        chars = string.ascii_uppercase + string.ascii_lowercase + string.digits
        return "".join(random.choice(chars) for _ in range(6))

    def unlock_device(self):
        if not self.client or not self.client.is_connected():
            messagebox.showwarning("警告", "MQTT未连接")
            return

        self.auth_code = self.generate_auth_code()
        self.auth_label.config(text=self.auth_code)
        self.auth_entry.config(state="normal")
        self.auth_entry.delete(0, tk.END)
        self.auth_entry.insert(0, self.auth_code)
        self.auth_entry.config(state="readonly")

        self.is_unlocked = True
        self.unlock_btn.config(bg="#f39c12", text="① 已解锁")
        self.log(f"解锁成功，身份码: {self.auth_code}")

        payload = '{"id":"123","params":{"shangc":{"value":true}}}'
        self.client.publish(TOPIC_SET, payload)
        self.log("已下发上传指令")

    def copy_auth_code(self):
        if self.auth_code:
            self.window.clipboard_clear()
            self.window.clipboard_append(self.auth_code)
            messagebox.showinfo("提示", "身份码已复制到剪贴板")
        else:
            messagebox.showwarning("警告", "请先生成身份码")

    def start_upload(self):
        if not self.client or not self.client.is_connected():
            messagebox.showwarning("警告", "MQTT未连接")
            return

        if not self.auth_code:
            messagebox.showwarning("警告", "请先点击【解锁状态】生成身份码")
            return

        if not self.pending_data:
            messagebox.showinfo("提示", "正在等待数据上传，请稍候...")
            return

        self.save_to_database()

    def process_uploaded_data(self):
        self.log("收到上传数据")
        self.upload_btn.config(bg="#e74c3c", text="正在保存...")

        payload = '{"id":"123","params":{"jies":{"value":true}}}'
        self.client.publish(TOPIC_SET, payload)
        self.log("已自动上锁")

        self.start_upload()

    def init_database(self):
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS blood_records (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    auth_code VARCHAR(10) NOT NULL,
                    rbc FLOAT NOT NULL,
                    wbc FLOAT NOT NULL,
                    plt FLOAT NOT NULL,
                    glu FLOAT NOT NULL,
                    bl FLOAT NOT NULL,
                    status VARCHAR(10),
                    create_time DATETIME NOT NULL
                )
            """)
            conn.commit()
            cursor.close()
            conn.close()
            self.log("数据库连接成功")
        except mysql.connector.Error as e:
            self.log(f"数据库错误: {e}")
            messagebox.showerror("数据库错误", f"连接失败: {e}")

    def save_to_database(self):
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()

            status = "异常" if self.pending_data.get("lei") else "正常"

            cursor.execute(
                """
                INSERT INTO blood_records 
                (auth_code, rbc, wbc, plt, glu, bl, status, create_time)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
                (
                    self.auth_code,
                    self.pending_data.get("rbc", 0),
                    self.pending_data.get("wbc", 0),
                    self.pending_data.get("plt", 0),
                    self.pending_data.get("glu", 0),
                    self.pending_data.get("bl", 0),
                    status,
                    datetime.now(),
                ),
            )

            conn.commit()
            cursor.close()
            conn.close()

            self.tree.insert(
                "",
                0,
                values=(
                    self.auth_code,
                    f"{self.pending_data.get('rbc', 0):.2f}",
                    f"{self.pending_data.get('wbc', 0):.2f}",
                    f"{self.pending_data.get('plt', 0):.2f}",
                    f"{self.pending_data.get('glu', 0):.2f}",
                    f"{self.pending_data.get('bl', 0):.2f}",
                    datetime.now().strftime("%Y-%m-%d %H:%M"),
                ),
            )

            self.log(f"数据已保存，身份码: {self.auth_code}")
            messagebox.showinfo("成功", f"数据保存成功！\n身份码: {self.auth_code}")

            self.auth_code = ""
            self.auth_label.config(text="未生成")
            self.auth_entry.config(state="normal")
            self.auth_entry.delete(0, tk.END)
            self.auth_entry.config(state="readonly")
            self.pending_data = {}
            self.is_unlocked = False
            self.unlock_btn.config(bg="#3498db", text="① 解锁状态")
            self.upload_btn.config(bg="#27ae60", text="② 开始上传并保存")

        except mysql.connector.Error as e:
            messagebox.showerror("数据库错误", f"保存失败: {e}")
            self.log(f"保存失败: {e}")

    def load_history(self):
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT auth_code, rbc, wbc, plt, glu, bl, create_time FROM blood_records ORDER BY id DESC LIMIT 10"
            )
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        row[0],
                        f"{row[1]:.2f}",
                        f"{row[2]:.2f}",
                        f"{row[3]:.2f}",
                        f"{row[4]:.2f}",
                        f"{row[5]:.2f}",
                        row[6].strftime("%Y-%m-%d %H:%M")
                        if hasattr(row[6], "strftime")
                        else str(row[6]),
                    ),
                )
            cursor.close()
            conn.close()
            self.log(f"已加载{len(rows)}条历史记录")
        except:
            pass

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = BloodApp()
    app.run()
