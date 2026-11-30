from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    CHL_RASTER_PATH: str = "/Users/venkatesh/Desktop/orca_chl.tif"
    SST_RASTER_PATH: str = "/Users/venkatesh/Desktop/orca_sst.tif"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
