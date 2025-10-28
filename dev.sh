#!/bin/bash
#
# Brokerage App - Development Helper Script
#
# Usage:
#   source dev.sh          # Activate the script (loads functions into your shell)
#   start-db               # Start PostgreSQL database
#   run-migration          # Run Alembic migrations
#   start-app              # Start FastAPI application
#   stop-all               # Stop all services
#   show-logs              # Show application logs
#   db-shell               # Open PostgreSQL shell
#   help                   # Show this help message
#

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Set PYTHONPATH
export PYTHONPATH=$(pwd)

# Function: Start database
start-db() {
    echo -e "${BLUE}🚀 Starting PostgreSQL database...${NC}"
    docker-compose up -d db

    echo ""
    echo -e "${YELLOW}⏳ Waiting for database to be ready...${NC}"
    sleep 5

    echo ""
    echo -e "${GREEN}✅ Database is ready!${NC}"
    echo ""
    echo "📊 Database connection details:"
    echo "   Host: localhost"
    echo "   Port: 5432"
    echo "   Database: brokerage_db"
    echo "   User: brokerage"
    echo "   Password: brokerage"
}

# Function: Run migration
run-migration() {
    if ! docker ps | grep -q brokerage-db-1; then
        echo -e "${RED}⚠️  Database is not running!${NC}"
        echo "Please run: start-db"
        return 1
    fi

    echo -e "${BLUE}🔄 Running database migration...${NC}"
    uv run alembic upgrade head

    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}✅ Migration completed successfully!${NC}"
    else
        echo ""
        echo -e "${RED}❌ Migration failed!${NC}"
        return 1
    fi
}

# Function: Start application
start-app() {
    if ! docker ps | grep -q brokerage-db-1; then
        echo -e "${RED}⚠️  Database is not running!${NC}"
        echo "Please run: start-db"
        return 1
    fi

    echo -e "${BLUE}🚀 Starting Brokerage API application...${NC}"
    echo ""
    echo "📍 API will be available at: http://localhost:8000"
    echo "📚 Swagger UI: http://localhost:8000/docs"
    echo "📖 ReDoc: http://localhost:8000/redoc"
    echo ""
    echo -e "${YELLOW}Press Ctrl+C to stop the application${NC}"
    echo ""

    uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
}

# Function: Stop all services
stop-all() {
    echo -e "${BLUE}🛑 Stopping all services...${NC}"
    docker-compose down

    # Kill any running uvicorn processes
    pkill -f "uvicorn src.main:app" 2>/dev/null

    echo ""
    echo -e "${GREEN}✅ All services stopped!${NC}"
}

# Function: Reset database (drop and recreate)
reset-db() {
    echo -e "${YELLOW}⚠️  This will delete ALL data in the database!${NC}"
    read -p "Are you sure? (yes/no): " confirm

    if [ "$confirm" != "yes" ]; then
        echo "Cancelled."
        return 0
    fi

    echo -e "${BLUE}🔄 Resetting database...${NC}"

    # Downgrade to base
    PYTHONPATH=$(pwd) uv run alembic downgrade base

    # Upgrade to head
    PYTHONPATH=$(pwd) uv run alembic upgrade head

    echo ""
    echo -e "${GREEN}✅ Database reset complete!${NC}"
}

# Function: Generate new migration
generate-migration() {
    if [ -z "$1" ]; then
        echo -e "${RED}Error: Migration name required${NC}"
        echo "Usage: generate-migration \"migration_name\""
        return 1
    fi

    echo -e "${BLUE}📝 Generating migration: $1${NC}"
    PYTHONPATH=$(pwd) uv run alembic revision --autogenerate -m "$1"
}

# Function: Show help
help() {
    echo -e "${BLUE}Brokerage App - Development Commands${NC}"
    echo "  start-db              Start PostgreSQL database"
    echo "  run-migration         Run database migrations"
    echo "  start-app             Start FastAPI application"
    echo "  reset-db              Reset database (WARNING: deletes all data)"
    echo "  generate-migration    Generate new Alembic migration"
    echo "  stop-all              Stop all services"
}