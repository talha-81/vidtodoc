import sys
import os
import traceback
from sqlalchemy import create_engine, inspect

# Add backend to path
sys.path.append(os.getcwd())

try:
    from core.config import settings
    from models.ai_model import AIModel
    from services.ai_service import AIService
    from sqlalchemy.orm import sessionmaker

    class MockUser:
        def __init__(self, id):
            self.id = id

    def verify():
        print(
            f"Connecting to DB: {settings.DATABASE_URL.split('@')[-1]}"
        )  # Mask password
        engine = create_engine(settings.DATABASE_URL)

        # Check tables
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"Tables found: {tables}")

        if "ai_models" not in tables:
            print("❌ 'ai_models' table MISSING!")
            return

        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()

        try:
            print("Querying AIModel...")
            models = db.query(AIModel).all()
            print(f"Found {len(models)} models:")
            for m in models:
                print(f"- {m.id} ({m.name})")

            if len(models) < 6:
                print("❌ Error: Expected at least 6 models!")
            else:
                print("✅ Database seeding verified.")

            print("\n--- Verifying AI Service Configuration ---")

            class MockSettings:
                openai_api_key_encrypted = "mock_key"
                openai_base_url = None
                gpt_model = None
                ai_model_id = "anthropic/claude-4.5-sonnet"

            # Instantiate service with mock settings
            # We catch the decryption warning
            service = AIService(user_settings=MockSettings())

            print(f"Service Model: {service.gpt_model}")

            if service.gpt_model == "anthropic/claude-4.5-sonnet":
                print("✅ Service logic verified.")
            else:
                print(f"❌ Service logic failed. Got: {service.gpt_model}")

        except Exception as e:
            print(f"❌ Error during verification: {e}")
            traceback.print_exc()
        finally:
            db.close()

    if __name__ == "__main__":
        verify()
except Exception as e:
    print(f"❌ Import/Setup Error: {e}")
    traceback.print_exc()
