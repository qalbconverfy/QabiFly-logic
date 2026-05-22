#!/bin/bash
# QabiFly Docker Infrastructure Setup Script
# Run this script to initialize and start the QabiFly stack

set -e

echo "======================================"
echo "   QabiFly Docker Infrastructure"
echo "======================================"
echo ""

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose found"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📋 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your credentials:"
    echo "   nano .env"
    echo ""
fi

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/{postgres,redis,nginx-logs}
mkdir -p nginx/ssl
chmod 700 data

echo "✅ Directories created"
echo ""

# Display security reminder
echo "🔐 SECURITY CHECKLIST:"
echo "   ☐ Update POSTGRES_PASSWORD in .env"
echo "   ☐ Update REDIS_PASSWORD in .env"
echo "   ☐ Review .env values before production"
echo "   ☐ Set up SSL certificates in nginx/ssl/"
echo ""

# Build and start containers
echo "🚀 Starting QabiFly infrastructure..."
docker-compose up -d

echo ""
echo "✅ QabiFly infrastructure is starting!"
echo ""

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 5

# Check health
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "🎯 Next Steps:"
echo "   1. Monitor logs: docker-compose logs -f"
echo "   2. Test database: docker-compose exec postgres psql -U qabifly_user -d qabifly"
echo "   3. Test Redis: docker-compose exec redis redis-cli -a \$(grep REDIS_PASSWORD .env | cut -d= -f2) ping"
echo "   4. Test Nginx: curl http://localhost/health"
echo ""
echo "📖 For detailed documentation, see: DOCKER_SETUP.md"
echo ""
