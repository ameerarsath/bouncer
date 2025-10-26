# SecureGuard Enterprise - Production Venue Management System

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)](https://github.com/bouncer/enterprise)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](docker-compose.yml)
[![Production Ready](https://img.shields.io/badge/production-ready-green.svg)](#production-deployment)

A comprehensive, enterprise-grade venue management and security system built with modern technologies and production best practices.

## 🚀 Features

### Core Functionality
- **Role-Based Access Control (RBAC)** with granular permissions
- **Unified Authentication System** with JWT session management
- **Multi-Factor Authentication (MFA)** support with TOTP and backup codes
- **Real-time Booking Management** with status tracking and notifications
- **Secure Messaging System** with end-to-end encryption
- **Comprehensive Audit Logging** for security and compliance
- **Review and Rating System** with validation and moderation

### Enterprise Security
- **Advanced Rate Limiting** with distributed Redis implementation
- **Session Management** with concurrent session limits
- **Password Policies** with complexity requirements and expiration
- **Account Lockout** protection against brute force attacks
- **Security Headers** and Content Security Policy (CSP)
- **IP Whitelisting** for administrative access
- **Audit Trail** for all security-relevant events

### Production Infrastructure
- **PostgreSQL Database** with connection pooling and optimization
- **Redis Caching** for session storage and performance
- **Docker Containerization** with multi-stage builds
- **Nginx Reverse Proxy** with SSL termination and load balancing
- **Prometheus Monitoring** with comprehensive metrics
- **Grafana Dashboards** for system observability
- **Structured Logging** with JSON formatting and log rotation
- **Health Checks** for all services and dependencies

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Nginx Proxy   │    │   Backend API   │
│   (React SPA)   │◄──►│   (SSL/LB)      │◄──►│   (FastAPI)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                      │
                       ┌─────────────────┐           │
                       │   Monitoring    │           ▼
                       │ (Prometheus+    │    ┌─────────────────┐
                       │   Grafana)      │    │   PostgreSQL    │
                       └─────────────────┘    │   (Primary DB)  │
                                              └─────────────────┘
                                                      │
                                              ┌─────────────────┐
                                              │      Redis      │
                                              │   (Cache/Sessions)│
                                              └─────────────────┘
```

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.12)
- **Database**: PostgreSQL 15 with connection pooling
- **Caching**: Redis 7 with distributed sessions
- **Authentication**: JWT with refresh tokens
- **ORM**: SQLAlchemy 2.0 with async support
- **Validation**: Pydantic V2 for data validation
- **Security**: bcrypt, passlib, python-multipart

### Frontend
- **Framework**: React 18 with TypeScript
- **State Management**: React Context + useReducer
- **Routing**: React Router v6
- **UI Components**: Custom responsive components
- **HTTP Client**: Axios with interceptors
- **Build Tool**: Vite with optimized bundling

### Infrastructure
- **Containerization**: Docker with multi-stage builds
- **Orchestration**: Docker Compose with service dependencies
- **Reverse Proxy**: Nginx with security headers
- **Monitoring**: Prometheus + Grafana dashboards
- **Logging**: Structured JSON logs with rotation
- **SSL**: TLS 1.3 with certificate management

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local development)
- Python 3.12+ (for local development)
- Git

### Production Deployment

1. **Clone the repository**
   ```bash
   git clone https://github.com/bouncer/enterprise.git
   cd enterprise
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your production values
   ```

3. **Deploy with Docker Compose**
   ```bash
   # Basic deployment
   docker-compose up -d

   # With monitoring
   docker-compose --profile monitoring up -d

   # Full production with SSL
   docker-compose --profile production up -d
   ```

4. **Initialize database**
   ```bash
   docker-compose exec backend python -m alembic upgrade head
   ```

5. **Verify deployment**
   ```bash
   curl http://localhost/health
   ```

### Local Development

1. **Backend development**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python -m app.main
   ```

2. **Frontend development**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## 📚 API Documentation

### Authentication Endpoints

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "full_name": "John Doe"
}
```

#### Refresh Token
```http
POST /api/auth/refresh
Content-Type: application/json

{
  "refresh_token": "your_refresh_token"
}
```

### Booking Endpoints

#### Create Booking
```http
POST /api/bookings
Authorization: Bearer <token>
Content-Type: application/json

{
  "venue_id": "uuid",
  "event_name": "Company Party",
  "start_date": "2024-06-15T18:00:00Z",
  "end_date": "2024-06-16T02:00:00Z",
  "expected_guests": 100
}
```

#### Get Bookings
```http
GET /api/bookings?status=CONFIRMED&limit=20
Authorization: Bearer <token>
```

### Full API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🔧 Configuration

### Environment Variables

#### Database Configuration
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/bouncer_db
REDIS_URL=redis://localhost:6379/0
```

#### Security Configuration
```bash
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

#### Rate Limiting
```bash
RATE_LIMIT_ATTEMPTS=100
RATE_LIMIT_WINDOW_MINUTES=15
MAX_CONCURRENT_SESSIONS=3
```

## 🔍 Monitoring

### Prometheus Metrics

#### HTTP Metrics
- `http_requests_total` - Total HTTP requests by method and endpoint
- `http_request_duration_seconds` - Request duration histogram
- `http_request_size_bytes` - Request size histogram
- `http_response_size_bytes` - Response size histogram

#### Business Metrics
- `bookings_total` - Total bookings by status
- `users_registered_total` - Total registered users
- `active_sessions_total` - Active user sessions
- `revenue_total` - Total revenue generated

#### Security Metrics
- `failed_login_attempts_total` - Failed login attempts
- `blocked_requests_total` - Rate-limited requests
- `authentication_failures_total` - Authentication failures
- `authorization_denied_total` - Authorization denials

### Grafana Dashboards

Access Grafana at: http://localhost:3001
- **Default credentials**: admin/admin (change on first login)

## 🔒 Security

### Authentication & Authorization

#### Role Hierarchy
1. **SUPER_ADMIN** - Full system access
2. **ADMIN** - Administrative functions
3. **BOUNCER** - Venue management functions
4. **USER** - Basic user functions

#### Permission System
- **Resource-based**: Permissions tied to specific resources
- **Action-based**: CRUD operations on resources
- **Scope-based**: Own, department, or organization scope

### Rate Limiting

#### Default Limits
- **General API**: 100 requests per 15 minutes
- **Authentication**: 5 requests per minute
- **Upload endpoints**: 2 requests per minute
- **Concurrent connections**: 10 per IP

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Support

### Documentation
- **API Documentation**: http://localhost:8000/docs
- **Architecture Guide**: [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Deployment Guide**: [DEPLOYMENT.md](docs/DEPLOYMENT.md)
- **Security Guide**: [SECURITY.md](docs/SECURITY.md)

---

**Built with ❤️ for the venue management industry** 
