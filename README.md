# Hybrid Affiliate + MLM Marketing Platform

A comprehensive web application for managing affiliate marketing and multi-level marketing (MLM) operations. Built with FastAPI (Python), React (TypeScript), and Neo4j graph database.

## Features

### User Roles
- **Product Owners**: Register products, set commission rates, pay commissions
- **Marketers (Affiliates)**: Promote products, earn from direct sales and team overrides
- **Buyers**: Purchase products through affiliate links (no registration needed)
- **Platform Admin**: Manage system, handle disputes, ensure compliance

### Core Functionality
- Product listing and approval system
- Affiliate link generation and tracking
- MLM team building (unlimited width, 5-level depth)
- Commission calculation engine
- Earnings transparency dashboard
- Payout processing
- Legal compliance safeguards

## Technology Stack

### Backend
- **FastAPI**: Modern, fast Python web framework
- **SQLAlchemy**: SQL toolkit and ORM
- **Neo4j**: Graph database for MLM tree structure
- **PostgreSQL**: Primary relational database
- **Redis**: Caching and session storage
- **JWT**: Authentication tokens

### Frontend
- **React 18**: Modern React with hooks
- **TypeScript**: Type-safe JavaScript
- **Material-UI**: React component library
- **React Query**: Data fetching and caching
- **React Router**: Client-side routing

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration

## Project Structure

```
affiliate_mlm_platform/
├── backend/
│   ├── app/
│   │   ├── api/api_v1/          # API endpoints
│   │   ├── core/                # Core functionality
│   │   ├── db/                  # Database configuration
│   │   ├── models/              # Database models
│   │   ├── schemas/             # Pydantic schemas
│   │   └── services/            # Business logic
│   ├── main.py                  # FastAPI application
│   └── requirements.txt         # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── hooks/               # Custom React hooks
│   │   ├── services/            # API services
│   │   ├── types/               # TypeScript types
│   │   └── utils/               # Utility functions
│   ├── public/                  # Static assets
│   └── package.json             # Node.js dependencies
├── database/
│   └── init/                    # Database initialization scripts
├── docs/                        # Documentation
├── docker-compose.yml           # Docker Compose configuration
└── README.md                    # This file
```

## Key Discussion Points Implementation

### 1. User Roles ✅
- Implemented with role-based access control (RBAC)
- Different permissions for each user type
- Admin superuser privileges

### 2. Product Listing & Approval ✅
- Product owners can upload products
- Admin approval system
- Commission rate configuration

### 3. Affiliate Link Generation ✅
- Unique affiliate links with embedded tracking
- Link performance analytics
- Custom campaign parameters

### 4. MLM Team Building ✅
- Unlimited direct recruits (width)
- 5-level depth for override commissions
- Automatic relationship creation in Neo4j

### 5. Commission Structure ✅
- Direct sales commissions
- Override commissions by level:
  - Level 1: 5%
  - Level 2: 4%
  - Level 3: 3%
  - Level 4: 2%
  - Level 5: 1%

### 6. Income Types ✅
- Selling Income: Direct commission from sales
- Override Income: Team earnings from downline

### 7. Commission Payment ✅
- Product owners pay all commissions
- Platform fee deducted (5% default)
- Transparent calculation system

### 8. Earnings Dashboard ✅
- Real-time earnings tracking
- Visual team tree representation
- Detailed commission breakdown

### 9. Payout Process ✅
- Automated commission calculations
- Weekly/monthly payout schedule
- Multiple payment methods

### 10. Legal Compliance ✅
- Focus on product sales over recruitment
- Earnings disclaimers
- 5-level depth limit
- KYC for high earners

### 11. Platform Monetization ✅
- Transaction fees (5-10%)
- Premium subscription plans
- Listing fees for product owners

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for development)
- Node.js 18+ (for development)

### Quick Start

1. Clone the repository
```bash
git clone <repository-url>
cd affiliate_mlm_platform
```

2. Create environment files
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

3. Start with Docker Compose
```bash
docker-compose up -d
```

4. Access the application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Development Setup

#### Backend Development
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

#### Frontend Development
```bash
cd frontend
npm install
npm start
```

## API Documentation

The API documentation is automatically generated and available at `/docs` when the backend is running.

### Key Endpoints

- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `GET /api/v1/users/me` - Get current user
- `GET /api/v1/products` - List products
- `POST /api/v1/products` - Create product
- `GET /api/v1/mlm/team/tree` - Get team tree
- `GET /api/v1/commissions` - List commissions
- `POST /api/v1/payouts/request` - Request payout

## Configuration

### Environment Variables

#### Backend (.env)
```
DATABASE_URL=postgresql+asyncpg://affiliate:affiliate123@localhost:5432/affiliate_platform
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=affiliate123
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
```

#### Frontend (.env)
```
REACT_APP_API_URL=http://localhost:8000/api/v1
```

### Platform Settings

Key settings can be configured in `backend/app/core/config.py`:

- `COMMISSION_PLATFORM_FEE`: Platform fee percentage
- `MINIMUM_PAYOUT_THRESHOLD`: Minimum payout amount
- `PAYOUT_FREQUENCY`: Weekly or monthly
- `MLM_MAX_DEPTH`: Maximum MLM depth (default: 5)
- `MLM_OVERRIDE_PERCENTAGES`: Override commission rates

## Database Schema

### Core Tables
- `users`: User accounts and profiles
- `roles`: User role definitions
- `products`: Product listings
- `sales`: Sale transactions
- `commissions`: Commission records
- `payouts`: Payout transactions
- `mlm_relationships`: MLM hierarchy relationships
- `affiliate_links`: Affiliate tracking links

### Graph Database (Neo4j)
- User nodes with relationships
- MLM hierarchy tree structure
- Efficient traversal for override calculations

## Security Features

- JWT-based authentication
- Role-based access control
- Password hashing with bcrypt
- CORS configuration
- Input validation and sanitization
- SQL injection prevention
- XSS protection

## Legal & Compliance

### Anti-Pyramid Scheme Measures
- Focus on product sales
- Real product requirements
- Earnings based on sales, not recruitment
- Transparent income disclosure
- Income disclaimers

### Data Protection
- GDPR compliance ready
- User data encryption
- Secure payment processing
- Audit trails

## Deployment

### Production Deployment
1. Configure production environment variables
2. Set up SSL certificates
3. Configure reverse proxy (nginx)
4. Set up monitoring and logging
5. Configure backup systems
6. Set up CI/CD pipeline

### Scaling Considerations
- Database read replicas
- Redis clustering
- Load balancing
- CDN for static assets
- Horizontal scaling for API servers

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is proprietary software. All rights reserved.

## Support

For support and questions, please contact the development team.

---

**Note**: This is a comprehensive implementation of a hybrid affiliate and MLM marketing platform. The system is designed to be scalable, secure, and compliant with legal requirements. Always consult with legal experts before deploying in production to ensure compliance with local regulations regarding MLM and affiliate marketing.