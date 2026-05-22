# QabiFly Infrastructure Setup

This directory contains the production-ready Docker Compose configuration for QabiFly infrastructure.

## 📋 Components

- **PostgreSQL 16**: Transactional database with persistent volumes
- **Redis 7**: In-memory cache for OTP caching and Celery task queues
- **Nginx 1.25**: Reverse proxy with SSL support and rate limiting

## 🚀 Quick Start

### 1. Copy Environment Configuration
```bash
cp .env.example .env
# Edit .env with your secure credentials
nano .env
```

**⚠️ SECURITY WARNING**: Change default passwords in `.env` before deploying to production!

### 2. Create Required Directories
```bash
mkdir -p data/{postgres,redis,nginx-logs} nginx/ssl
chmod 700 data
```

### 3. Start Services
```bash
docker-compose up -d
```

### 4. Verify Services
```bash
# Check all containers are running
docker-compose ps

# Check container health
docker-compose ps --services --filter "status=running"

# View logs
docker-compose logs -f
```

## 📊 Service Details

### PostgreSQL
- **Port**: 5432 (customizable via `POSTGRES_PORT`)
- **Volume**: `data/postgres` (persistent)
- **Health Check**: Every 10s
- **Features**: UTF-8 encoding, SSL-ready, extensions for UUID and trigram search

### Redis
- **Port**: 6379 (customizable via `REDIS_PORT`)
- **Volume**: `data/redis` (persistent with AOF)
- **Password**: Required (set via `REDIS_PASSWORD`)
- **Eviction Policy**: allkeys-lru for cache management
- **Max Memory**: 512MB (customizable via `REDIS_MAX_MEMORY`)

### Nginx
- **HTTP Port**: 80 (customizable via `NGINX_HTTP_PORT`)
- **HTTPS Port**: 443 (customizable via `NGINX_HTTPS_PORT`)
- **Features**: Gzip compression, rate limiting, SSL support, security headers
- **Health Endpoint**: `GET http://localhost/health`

## 🔐 Security Features

✅ Custom bridge network (`qabifly_network`) for inter-service communication
✅ Environment variables for sensitive credentials
✅ Resource limits and memory constraints
✅ Health checks for all services
✅ Non-privileged container execution
✅ Persistent volumes with proper permissions
✅ Rate limiting zones (general, auth, api)
✅ Gzip compression enabled
✅ Security headers in Nginx

## 📝 Network Details

- **Network Name**: `qabifly_network`
- **Subnet**: 172.20.0.0/16
- **Driver**: Bridge
- **Service DNS**: `{service_name}:port` (e.g., `postgres:5432`, `redis:6379`)

## 🔧 Adding Microservices

To add your application backend, add to `docker-compose.yml`:

```yaml
  backend:
    build: ./backend
    image: qabifly-backend:latest
    container_name: qabifly-backend
    restart: unless-stopped
    environment:
      DATABASE_URL: postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - qabifly_network
    expose:
      - 8000
```

Then update `nginx/conf.d/default.conf` upstream:
```nginx
upstream qabifly_backend {
    server backend:8000;
}
```

## 📦 Useful Commands

```bash
# View service logs
docker-compose logs -f {service_name}

# Execute command in container
docker-compose exec postgres psql -U qabifly_user -d qabifly

# Connect to Redis
docker-compose exec redis redis-cli -a ${REDIS_PASSWORD}

# Restart services
docker-compose restart

# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Backup PostgreSQL
docker-compose exec postgres pg_dump -U qabifly_user qabifly > backup.sql

# Restore PostgreSQL
docker-compose exec -T postgres psql -U qabifly_user qabifly < backup.sql
```

## 🔍 Database Access

### From Host Machine
```bash
psql -h localhost -U qabifly_user -d qabifly
```

### From Container
```bash
docker-compose exec postgres psql -U qabifly_user -d qabifly
```

## 💾 Backup Strategy

### PostgreSQL Automated Backup
Add a backup service:
```bash
# Create backup directory
mkdir -p data/backups

# Manual backup
docker-compose exec postgres pg_dump -U qabifly_user qabifly | gzip > data/backups/qabifly_$(date +%Y%m%d_%H%M%S).sql.gz
```

## 🚨 Troubleshooting

### PostgreSQL won't start
```bash
docker-compose logs postgres
# Check volume permissions
ls -la data/postgres
```

### Redis connection refused
```bash
# Verify password in .env matches
docker-compose exec redis redis-cli -a ${REDIS_PASSWORD} ping
```

### Nginx health check failing
```bash
docker-compose exec nginx wget -O- http://localhost/health
```

### Port already in use
```bash
# Check what's using the port
sudo lsof -i :5432  # for PostgreSQL
sudo lsof -i :6379  # for Redis
sudo lsof -i :80    # for Nginx
```

## 📚 SSL/TLS Setup

### Self-signed certificates (development)
```bash
mkdir -p nginx/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout nginx/ssl/key.pem \
  -out nginx/ssl/cert.pem
```

### Production certificates (Let's Encrypt)
```bash
# Use Certbot to obtain certificates
certbot certonly --standalone -d your-domain.com
# Copy certificates to nginx/ssl/
```

## 📞 Support & Documentation

For more information:
- PostgreSQL: https://www.postgresql.org/docs/16/
- Redis: https://redis.io/docs/
- Nginx: https://nginx.org/en/docs/
- Docker: https://docs.docker.com/

## 🔄 Version Updates

To update service images:
```bash
docker-compose pull
docker-compose up -d
```

## ⚙️ Performance Tuning

### PostgreSQL
- Increase `shared_buffers` for large datasets
- Adjust `work_mem` for complex queries
- Monitor with `pg_stat_statements`

### Redis
- Monitor memory usage with `INFO memory`
- Adjust `maxmemory` based on workload
- Use key expiration strategies

### Nginx
- Tune `worker_processes` and `worker_connections`
- Enable caching for static assets
- Monitor with Nginx metrics

---

**Last Updated**: May 2026
**QabiFly Version**: 1.0.0
