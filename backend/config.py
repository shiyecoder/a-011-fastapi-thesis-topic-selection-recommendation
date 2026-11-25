"""全局配置"""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库配置
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "123456"
    DB_NAME: str = "thesis_recommend"

    # JWT 配置
    SECRET_KEY: str = "thesis_recommend_secret_2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # 文件上传：D 盘项目同名目录
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
    UPLOAD_URL_PREFIX: str = "/uploads"

    # 服务端口
    PORT: int = 8080

    @property
    def DATABASE_URL(self) -> str:
        return (f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4")


settings = Settings()
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
