from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    openai_api_key: str = os.getenv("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", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    project_name: str = os.getenv("PROJECT_NAME", "Equity Solar Agents")
    env: str = os.getenv("ENV", "dev")

settings = Settings()
