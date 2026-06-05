import os

# Hardcoded secrets (to be leaked in Git history)
AWS_KEY = "AKIAIOSFODNN7EXAMPLE123"
DB_URL = "postgresql://admin:SuperSecret99@localhost/prod"

def connect_to_db():
    print(f"Connecting to database via {DB_URL}...")

def call_aws_service():
    print(f"Calling AWS service with key {AWS_KEY}...")

if __name__ == "__main__":
    connect_to_db()
    call_aws_service()
