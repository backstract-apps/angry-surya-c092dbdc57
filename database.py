

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-e1bea2f79813425abf85a7554fbc8e92-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzg4MDM0NzQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUyOGYyLWY3MDEtNzc5Yy1hODZjLTgyNWZiZTUzNWJjMiJdfSwicnciOnsibnMiOlsiMDE5ZTI4ZjItZjcwMS03NzljLWE4NmMtODI1ZmJlNTM1YmMyIl19fSwicmlkIjoiZGU3ODg1NjgtYzljNy00YTNjLWJmNTAtYWQ2Y2NkM2UyOTI1In0.Tca6fq12g705uyx2SLlfDfAThdxlP9mW3FgsQ-PAhNmVuKWgPqO8NBB6wjiovCJJLx8BIpZOcobfUKj40XxWBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

