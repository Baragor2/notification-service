from pydantic import BaseModel, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseModel):
    secret_key: str = "dev-secret"
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "INFO"
    debug: bool = False


class PostgresConfig(BaseModel):
    user: str
    password: str
    host: str
    port: int = 5432
    name: str

    @computed_field
    @property
    def connection_uri(self) -> str:
        return (
            f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        )


class RabbitMQConfig(BaseModel):
    user: str = "guest"
    password: str = "guest"
    host: str = "rabbitmq"
    port: int = 5672

    @computed_field
    @property
    def url(self) -> str:
        return f"amqp://{self.user}:{self.password}@{self.host}:{self.port}/"


class CeleryConfig(BaseModel):
    result_backend: str = "rpc://"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter="__",
    )

    app: AppConfig = Field(default_factory=AppConfig)
    postgres: PostgresConfig
    rabbitmq: RabbitMQConfig = Field(default_factory=RabbitMQConfig)
    celery: CeleryConfig = Field(default_factory=CeleryConfig)

    def flask_config(self) -> dict:
        return {
            "SECRET_KEY": self.app.secret_key,
            "SQLALCHEMY_DATABASE_URI": self.postgres.connection_uri,
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
            "CELERY_BROKER_URL": self.rabbitmq.url,
            "CELERY_RESULT_BACKEND": self.celery.result_backend,
            "LOG_LEVEL": self.app.log_level,
        }


TEST_FLASK_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    "CELERY_BROKER_URL": "memory://",
    "CELERY_RESULT_BACKEND": "cache+memory://",
    "CELERY_TASK_ALWAYS_EAGER": True,
    "SECRET_KEY": "test-secret",
    "LOG_LEVEL": "WARNING",
}
