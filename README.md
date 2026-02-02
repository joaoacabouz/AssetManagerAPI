# Internal Operational Management API

A professional and scalable FastAPI for internal operational management of companies, focusing on access control, auditing, and traceability.

## 📋 Functional Description

This API is an internal operational management backoffice for companies, focusing on access control, auditing, and traceability. Its main purpose is to allow management of internal users, technical resources (such as systems, services, servers, or applications), and access permissions between users and resources, ensuring that all relevant actions are recorded in an auditable manner.

### Key Features

- **User Management**: Create, update, list, and remove internal users
- **Resource Management**: Manage systems, services, servers, and applications
- **Access Control**: Grant and revoke access in an explicit and controlled manner
- **Complete Auditing**: Detailed logging of all actions for internal auditing purposes
- **Rate Limiting**: Protection against abuse with configurable limits
- **Structured Logging**: Consistent logs for integration with external systems

## 🏗️ Project Structure

```
assetmanagerapi/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py          # v1 routes aggregator
│   │       ├── users.py             # User management routes
│   │       ├── resources.py         # Resource management routes
│   │       ├── accesses.py          # Access management routes
│   │       └── audit.py             # Audit routes
│   ├── core/
│   │   ├── config.py                # Configuration with Pydantic
│   │   ├── logging.py               # Structured logging system
│   │   └── security.py              # API Key Bearer authentication
│   ├── middleware/
│   │   └── rate_limit.py            # Rate limiting middleware
│   ├── models/
│   │   ├── base.py                  # Base models and enums
│   │   ├── user.py                  # User models
│   │   ├── resource.py              # Resource models
│   │   ├── access.py                # Access models
│   │   └── audit.py                 # Audit models
│   ├── services/
│   │   ├── database.py              # Data layer (in-memory)
│   │   ├── user_service.py          # User business logic
│   │   ├── resource_service.py      # Resource business logic
│   │   ├── access_service.py        # Access business logic
│   │   └── audit_service.py         # Audit business logic
│   ├── utils/                       # Utilities (future)
│   └── main.py                      # Application entry point
├── tests/                           # Tests (future)
├── requirements.txt                 # Python dependencies
├── Dockerfile                       # Docker configuration
├── docker-compose.yml               # Docker orchestration
├── .env.example                     # Configuration example
└── README.md                        # Documentation
```

## ⚙️ Environment Setup

### 1. Clone Repository

```bash
git clone <repository>
cd assetmanagerapi
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the `.env.example` file to `.env` and configure the variables:

```bash
cp .env.example .env
```

Edit the `.env` file with your specific configurations.

## 🚀 How to Run the Application

### Locally

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Via Docker

```bash
# Build and run with docker-compose
docker-compose up --build

# Or just run if already built
docker-compose up
```

### Verify Operation

The API will be available at:
- **API**: `http://localhost:8000`
- **Swagger Documentation**: `http://localhost:8000/docs`
- **ReDoc Documentation**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

## 🔐 Authentication System

### API Key Bearer

The API uses API Key authentication with Bearer scheme. However, for better user experience, the system accepts both formats:

1. **Standard Bearer Format**: `Authorization: Bearer your-api-key`
2. **Simplified Format**: `Authorization: your-api-key`

### How to Use in Swagger

1. Click the **"Authorize"** button at the top of the Swagger documentation
2. In the text field, enter only your API key (without "Bearer ")
3. Click **"Authorize"**
4. The system will automatically add the "Bearer " prefix when needed

### API Keys Configuration

In the `.env` file, configure the valid keys:

```env
API_KEYS=key1,key2,key3
API_KEY_NAME=X-API-Key
```

## 🚦 Rate Limiting

The system includes configurable rate limiting through environment variables:

```env
RATE_LIMIT_REQUESTS=100    # Maximum number of requests
RATE_LIMIT_WINDOW=60       # Time window in seconds
```

### Rate Limit Headers

Each response includes informative headers:
- `X-RateLimit-Limit`: Request limit
- `X-RateLimit-Window`: Time window
- `X-RateLimit-Reset`: Time until limit reset
- `Retry-After`: Wait time (when limited)

## 📊 API Versioning

The API supports configurable versioning through the `.env` file:

```env
API_VERSION=v1
```

Routes follow the pattern: `/api/{version}/endpoint`

Example: `/api/v1/users`

### Versioning Benefits

- Coexistence of multiple versions
- Gradual migration between versions
- Maintenance of backward compatibility
- Separate documentation per version

## 🌐 CORS Configuration

CORS is configurable through environment variables:

```env
CORS_ORIGINS=http://localhost:3000,https://your-domain.com
CORS_METHODS=GET,POST,PUT,DELETE
CORS_HEADERS=Content-Type,Authorization
```

## 📝 Structured Logging

The system uses configurable structured logging:

```env
LOG_LEVEL=INFO          # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT=json         # json or text
```

### Log Formats

**JSON Format** (recommended for production):
```json
{
  "timestamp": "2025-01-02T10:30:00Z",
  "level": "INFO",
  "logger": "app.services.user_service",
  "message": "User created successfully",
  "module": "user_service",
  "function": "create_user",
  "line": 45,
  "user_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Text Format** (useful for development):
```
[2025-01-02T10:30:00Z] INFO app.services.user_service:create_user:45 - User created successfully
```

## 🔧 Port Configuration

The API port is configurable through the `.env` file:

```env
API_PORT=8000
```

### Port in Docker

In `docker-compose.yml`, the port is also configurable:

```yaml
ports:
  - "${API_PORT:-8000}:${API_PORT:-8000}"
```

## 📚 Usage Examples

### Create User

```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Authorization: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "joao.silva",
    "email": "joao.silva@company.com",
    "full_name": "João Silva",
    "department": "IT",
    "role": "Administrator",
    "is_active": true
  }'
```

### Create Resource

```bash
curl -X POST "http://localhost:8000/api/v1/resources/" \
  -H "Authorization: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Main Web Server",
    "description": "Main web applications server",
    "resource_type": "SERVER",
    "location": "Data Center 1",
    "owner": "infra.team@company.com",
    "is_active": true
  }'
```

### Grant Access

```bash
curl -X POST "http://localhost:8000/api/v1/accesses/" \
  -H "Authorization: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-id-here",
    "resource_id": "resource-id-here",
    "access_level": "ADMIN",
    "reason": "Administrative access required",
    "expires_at": "2025-12-31T23:59:59Z"
  }'
```

### Query Audit

```bash
curl -X GET "http://localhost:8000/api/v1/audit/?user_id=user-id-here&page=1&size=10" \
  -H "Authorization: your-api-key"
```

## 🧪 Testing

To run tests (when implemented):

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific tests
pytest tests/test_users.py
```

## 🚀 Production Deployment

### Security Considerations

1. **Environment Variables**: Never expose `.env` in production
2. **API Keys**: Use strong and unique keys
3. **HTTPS**: Always use HTTPS in production
4. **Rate Limiting**: Configure appropriate limits
5. **Logging**: Use JSON format for integration with centralized systems

### Performance

1. **Database**: Consider PostgreSQL or MySQL for production
2. **Redis**: Use Redis for distributed rate limiting
3. **Load Balancer**: Configure load balancing for high availability
4. **Monitoring**: Integrate with monitoring systems

### Docker Production

```bash
# Build for production
docker build -t assetmanagerapi:prod .

# Run with production configurations
docker run -d \
  --name assetmanagerapi-prod \
  --env-file .env.prod \
  -p 8000:8000 \
  assetmanagerapi:prod
```

## 🤝 Contributing

1. Fork the project
2. Create a branch for the feature (`git checkout -b feature/new-feature`)
3. Commit the changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support or questions:
- Open an issue on GitHub
- Contact the development team
- Consult the documentation at `/docs`

---

**Note**: This API was designed for internal use and should not be exposed publicly without proper security measures.
