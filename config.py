import os

class Config:
    # MySQL配置
    MYSQL_HOST = 'localhost'
    MYSQL_PORT = 3306
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = ''
    MYSQL_DATABASE = 'blood_system'

    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # AI API配置
    AI_API_URL = 'http://openai.motanni.top:3000/v1/chat/completions'
    AI_API_KEY = 'sk-FXARegeDQQRxvfJvJFOloSrgKrb9X0czukmOGAR6BTVbemYr'
    AI_MODEL = 'MiniMax-M2.7-highspeed'

    # 密钥
    SECRET_KEY = os.urandom(24)

    # 上传超时(秒)
    UPLOAD_TIMEOUT = 30
