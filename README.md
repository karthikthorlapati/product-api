# High-Performance Product API with Redis Caching

A robust E-commerce Backend API built with **FastAPI**, **SQLAlchemy**, and **Redis**. This project demonstrates advanced caching strategies to minimize database latency and handle high-traffic read operations.

## 🚀 Performance Features
- **Cache-Aside Pattern**: Reduces database load by serving frequently accessed products from Redis.
- **Efficient Invalidation**: Ensures 100% data consistency by purging cache entries on `PUT` and `DELETE` operations.
- **Resilient Architecture**: Implements graceful fallbacks; the API remains functional even if the Redis service is offline.
- **Containerized Stack**: Fully orchestrated using Docker Compose for consistent deployment.

## 🛠️ Tech Stack
- **Framework**: FastAPI (Python)
- **Database**: SQLite (SQLAlchemy ORM)
- **Cache**: Redis
- **Containerization**: Docker / Docker Compose
- **Testing**: Pytest & Requests

## 📦 Setup & Installation
1. Clone the repository.
2. Ensure Docker Desktop is running.
3. Start the application:
   ```bash
   docker-compose up --build