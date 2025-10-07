# Project Tasks API

A minimal Project/Tasks API with Users & RBAC built with FastAPI, PostgreSQL, SQLAlchemy (async), and Docker.

## Features

- **JWT Authentication** with role-based access control
- **Projects & Tasks** management with proper permissions
- **Audit Logging** for all create/update/delete operations
- **Async Database** operations with SQLAlchemy 2.0
- **Comprehensive Testing** with pytest
- **Docker Compose** for easy development and deployment

## Quick Start

1. **Clone and setup:**
   ```bash
   git clone <repository>
   cd project-tasks-api
   cp .env.example .env