# Deployment Guide

## Quick Start with Docker Compose

The fastest way to get the platform running is using Docker Compose:

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Manual Deployment

### 1. Database Setup

#### PostgreSQL
```bash
# Create database
createdb affiliate_platform

# Create user
createuser -P affiliate
```

#### Neo4j
```bash
# Download and install Neo4j
# Set initial password to 'affiliate123'
```

#### Redis
```bash
# Start Redis server
redis-server
```

### 2. Backend Deployment

#### Prerequisites
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

#### Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Environment Configuration
```bash
cp .env.example .env
# Edit .env with your configuration
```

#### Database Migration
```bash
alembic upgrade head
```

#### Start Server
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 3. Frontend Deployment

#### Prerequisites
```bash
cd frontend
npm install
```

#### Environment Configuration
```bash
cp .env.example .env
# Edit .env with your API URL
```

#### Build and Start
```bash
npm run build
npm start
```

## Production Considerations

### Security
1. Use strong passwords
2. Enable SSL/TLS
3. Configure firewall rules
4. Regular security updates
5. Monitor access logs

### Performance
1. Use production database
2. Enable Redis clustering
3. Configure load balancing
4. Use CDN for static assets
5. Monitor performance metrics

### Backup
1. Regular database backups
2. File system backups
3. Configuration backups
4. Test restore procedures

### Monitoring
1. Application monitoring
2. Database monitoring
3. Server monitoring
4. Log aggregation
5. Alert systems

## Environment-Specific Configurations

### Development
- Debug mode enabled
- Hot reload enabled
- Verbose logging
- Local databases

### Staging
- Production-like environment
- Test data
- Limited access
- Integration testing

### Production
- Debug mode disabled
- Optimized builds
- Comprehensive monitoring
- Backup systems
- High availability

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check database credentials
   - Verify network connectivity
   - Check firewall settings

2. **Neo4j Connection Failed**
   - Verify Bolt protocol is enabled
   - Check authentication settings
   - Ensure port 7687 is accessible

3. **Redis Connection Failed**
   - Check Redis server status
   - Verify connection string
   - Check authentication if enabled

4. **CORS Errors**
   - Verify frontend URL in backend config
   - Check CORS middleware settings

5. **JWT Authentication Failed**
   - Verify secret key consistency
   - Check token expiration
   - Verify token storage

## Support

For deployment support:
1. Check logs for error details
2. Verify configuration files
3. Test individual components
4. Review network connectivity
5. Check resource utilization