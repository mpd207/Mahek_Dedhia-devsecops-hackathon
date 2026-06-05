import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

AWS_KEY = os.getenv("AWS_KEY")
DB_URL = os.getenv("DB_URL")

def connect_to_db():
    if not DB_URL:
        print("Error: DB_URL environment variable is not set.")
        return
    print(f"Connecting to database via {DB_URL}...")

def call_aws_service():
    if not AWS_KEY:
        print("Error: AWS_KEY environment variable is not set.")
        return
    print(f"Calling AWS service with key {AWS_KEY}...")

if __name__ == "__main__":
    connect_to_db()
    call_aws_service()
