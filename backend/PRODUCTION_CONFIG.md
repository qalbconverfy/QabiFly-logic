# Production Configuration Guide

## Environment Setup

### 1. Generate Secret Key
```bash
python manage.py shell
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

### 2. External Database Setup (Render/AWS RDS)

**Render PostgreSQL:**
1. Create a PostgreSQL instance on Render
2. Copy the Internal Database URL
3. Add to `.env`: `DATABASE_URL=postgresql://user:password@host:5432/database`

**Expected Format:**
```
postgresql://qabifly_user:password@dpg-xxx.render.com:5432/qabifly_db
```

### 3. External Redis Setup (Redis Cloud)

**Redis Cloud:**
1. Create a Redis database on Redis Cloud
2. Copy the connection string
3. Add to `.env`: `REDIS_URL=redis://:password@host:port/0`

**Expected Format:**
```
redis://:password@redis-cloud-host:12345/0
CELERY_BROKER_URL=redis://:password@redis-cloud-host:12345/1
CELERY_RESULT_BACKEND=redis://:password@redis-cloud-host:12345/2
```

## Key Features Configured

### ✅ Database
- Auto-parsed from `DATABASE_URL` environment variable
- Connection pooling enabled (max 600 seconds)
- Health checks enabled
- Supports PostgreSQL (Render, AWS RDS, etc.)

### ✅ Caching & Sessions
- Redis-backed caching with django-redis
- Session storage in Redis (faster than database)
- Connection pool with 50 max connections
- Automatic retry on timeout

### ✅ Celery Tasks
- Using Redis as both broker and result backend
- Separate Redis DBs: 1 for broker, 2 for results
- Task time limits: 30 min hard limit, 25 min soft limit
- Automatic task discovery from apps

### ✅ REST Framework
- Token + Session authentication
- Pagination (20 items per page)
- Search and ordering filters
- Rate limiting: 100 req/hr (anonymous), 1000 req/hr (users)

### ✅ Security
- CSRF protection with cookie validation
- Session cookies: HttpOnly, Secure (HTTPS only in production), SameSite=Lax
- CORS configuration
- HSTS headers (1 year) in production
- Content Security Policy
- WhiteNoise for static file serving

### ✅ Production Optimizations
- Static files stored with WhiteNoise compression
- Gunicorn with 4 workers
- Debug disabled in production
- Security headers enabled
- SSL redirect enabled

## Running Commands

### Create Database Tables
```bash
docker-compose exec backend python manage.py migrate
```

### Create Superuser
```bash
docker-compose exec backend python manage.py createsuperuser
```

### Collect Static Files
```bash
docker-compose exec backend python manage.py collectstatic --noinput
```

### Test Celery Connection
```bash
docker-compose exec backend python manage.py shell
from qabifly.celery import app
app.connection()
```

### Run Celery Worker
```bash
# In docker-compose.yml, add a celery service or run:
docker-compose exec backend celery -A qabifly worker -l info
```

### Run Celery Beat (Scheduled Tasks)
```bash
docker-compose exec backend celery -A qabifly beat -l info
```

## Testing External Connections

### Test Database
```bash
python manage.py dbshell
```

### Test Redis
```bash
docker-compose exec backend python -c "
import redis
from django.conf import settings
r = redis.from_url(settings.REDIS_URL)
print('Redis Connection:', r.ping())
"
```

### Test Celery
```bash
docker-compose exec backend python manage.py shell
from qabifly.celery import app
result = app.send_task('qabifly.tasks.debug_task')
print('Task ID:', result.id)
```

## Troubleshooting

### Import Error: `dj_database_url`
```bash
pip install dj-database-url
```

### Import Error: `django_redis`
```bash
pip install django-redis
```

### Redis Connection Refused
- Check `REDIS_URL` format
- Verify Redis Cloud firewall rules
- Test connection: `redis-cli -u "redis://..."` ping`

### Database Connection Refused
- Check `DATABASE_URL` format
- Verify Render database is running
- Check IP whitelist in Render dashboard

### Gunicorn Workers Not Connecting
- Increase worker count in Dockerfile
- Check memory availability on server
- Monitor with: `docker stats qabifly-backend`

## Security Checklist

- [ ] Update `SECRET_KEY` with generated key
- [ ] Set `DEBUG=False` in production
- [ ] Update `ALLOWED_HOSTS` with your domain
- [ ] Update `CSRF_TRUSTED_ORIGINS` with frontend domain
- [ ] Update `CORS_ALLOWED_ORIGINS` for frontend
- [ ] Use strong database password
- [ ] Use strong Redis password
- [ ] Enable SSL/TLS certificates
- [ ] Set up HTTPS redirect in Nginx
- [ ] Configure email backend for production
- [ ] Set up monitoring/logging (Sentry, etc.)

## Production Deployment

1. Copy `.env.example` to `.env`
2. Update all credentials
3. Build: `docker-compose build backend`
4. Start: `docker-compose up -d`
5. Migrate: `docker-compose exec backend python manage.py migrate`
6. Collect static: `docker-compose exec backend python manage.py collectstatic`
7. Verify: `curl http://localhost:8000/health`

---

**Last Updated**: May 2026
