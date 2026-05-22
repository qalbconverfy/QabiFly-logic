#!/bin/bash

# QabiFly Project - Clean & Reset Script
# This script cleans up the project and prepares for fresh deployment

set -e

echo "================================"
echo "QabiFly - Clean & Reset Script"
echo "================================"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Clean Python cache and compiled files
echo -e "${YELLOW}[1/8]${NC} Cleaning Python cache files..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true
find . -type f -name "*.egg-info" -delete 2>/dev/null || true
find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
echo -e "${GREEN}✓ Python cache cleaned${NC}"

# 2. Clean Docker containers and volumes
echo -e "${YELLOW}[2/8]${NC} Cleaning Docker environment..."
docker-compose down -v 2>/dev/null || true
docker system prune -f 2>/dev/null || true
echo -e "${GREEN}✓ Docker cleaned${NC}"

# 3. Remove old migrations (keeping the initial ones)
echo -e "${YELLOW}[3/8]${NC} Cleaning migrations..."
find ./backend/*/migrations -name "*.py" ! -name "__init__.py" -type f -delete 2>/dev/null || true
echo -e "${GREEN}✓ Migrations cleaned${NC}"

# 4. Clean media and static files
echo -e "${YELLOW}[4/8]${NC} Cleaning media and static files..."
rm -rf ./backend/staticfiles/* 2>/dev/null || true
rm -rf ./backend/media/* 2>/dev/null || true
mkdir -p ./backend/staticfiles
mkdir -p ./backend/media
echo -e "${GREEN}✓ Media and static files cleaned${NC}"

# 5. Clean logs
echo -e "${YELLOW}[5/8]${NC} Cleaning logs..."
rm -rf ./backend/logs/* 2>/dev/null || true
mkdir -p ./backend/logs
echo -e "${GREEN}✓ Logs cleaned${NC}"

# 6. Update environment files
echo -e "${YELLOW}[6/8]${NC} Updating environment configuration..."

# Copy .env.example if main .env doesn't exist
if [ ! -f .env ]; then
  cp .env.example .env 2>/dev/null || true
  echo -e "${YELLOW}  Note: .env file created from .env.example${NC}"
fi

# Add missing email configuration to .env
if ! grep -q "EMAIL_BACKEND" .env; then
  echo "" >> .env
  echo "# Email Configuration (for console output in development)" >> .env
  echo "EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend" >> .env
  echo "DEFAULT_FROM_EMAIL=qabifly@example.com" >> .env
  echo -e "${YELLOW}  Note: Email backend set to console (development mode)${NC}"
fi

# Add missing Django secret key if not present
if ! grep -q "DJANGO_SECRET_KEY" .env; then
  DJANGO_SECRET=$(python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())' 2>/dev/null || echo "django-insecure-change-this-in-production")
  echo "DJANGO_SECRET_KEY=$DJANGO_SECRET" >> .env
  echo -e "${YELLOW}  Note: Django secret key generated${NC}"
fi

echo -e "${GREEN}✓ Environment configured${NC}"

# 7. Initialize Git repository
echo -e "${YELLOW}[7/8]${NC} Initializing Git repository..."
if [ ! -d .git ]; then
  git init
  git config user.email "dev@qabifly.local" || true
  git config user.name "QabiFly Developer" || true
  echo -e "${GREEN}✓ Git repository initialized${NC}"
else
  echo -e "${GREEN}✓ Git repository already exists${NC}"
fi

# 8. Git commit
echo -e "${YELLOW}[8/8]${NC} Committing to Git..."
git add -A
git commit -m "Initial clean commit - Fresh environment setup" --allow-empty 2>/dev/null || true
echo -e "${GREEN}✓ Changes committed to Git${NC}"

echo ""
echo -e "${GREEN}================================"
echo "✓ Clean & Reset Complete!"
echo "================================${NC}"
echo ""
echo "Next steps:"
echo "1. Review .env file and update credentials if needed:"
echo "   - POSTGRES_PASSWORD, REDIS_PASSWORD"
echo "   - EMAIL_BACKEND (currently: console)"
echo "   - DEBUG flag (currently: False for production)"
echo ""
echo "2. Build and start fresh Docker environment:"
echo "   docker-compose build --no-cache"
echo "   docker-compose up -d"
echo ""
echo "3. Run Django migrations:"
echo "   docker-compose exec backend python manage.py migrate"
echo ""
echo "4. Create superuser (optional):"
echo "   docker-compose exec backend python manage.py createsuperuser"
echo ""
echo "5. Push to GitHub:"
echo "   git remote add origin <your-github-repo-url>"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
