# 🚀 Smart Resume Optimizer & Job Matcher

A comprehensive FastAPI backend system for AI-powered resume optimization and job matching. Built with modern Python technologies and production-ready architecture.

## ✨ Features

- **🔐 User Authentication**: JWT-based auth with bcrypt password hashing
- **📄 Resume Processing**: PDF/DOCX upload with intelligent text extraction
- **🎯 ATS Scoring**: 100-point scoring system with detailed breakdown
- **💼 Job Aggregation**: RSS feed scraping from multiple job boards
- **🤖 AI-Powered Matching**: TF-IDF + spaCy for intelligent job-resume matching
- **📧 Email Automation**: SMTP integration for application sending
- **📊 Analytics Dashboard**: Performance tracking and insights
- **🌐 Web Interface**: Bootstrap-powered dashboard
- **📈 Application Tracking**: Complete lifecycle management

## 🛠 Tech Stack

- **Backend**: FastAPI, Python 3.8+
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **ORM**: SQLAlchemy with Alembic migrations
- **Authentication**: JWT tokens with bcrypt
- **AI/ML**: scikit-learn, spaCy, HuggingFace Transformers
- **File Processing**: pdfplumber, python-docx
- **Email**: SMTP with Jinja2 templates
- **Web UI**: Jinja2 templates with Bootstrap

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd job-applier

# Install dependencies
pip install -r requirements.txt

# Download spaCy model (optional but recommended)
python -m spacy download en_core_web_sm
```

### 2. Configuration

```bash
# Copy environment template
cp config.env.example .env

# Edit configuration
nano .env  # Update database URL, email settings, etc.
```

### 3. Run the Application

```bash
# Development mode (with auto-reload)
python run_app.py dev

# Production mode
python run_app.py prod

# Show help
python run_app.py help
```

### 4. Access the Application

- **🏠 Main API**: http://localhost:8000/
- **📚 API Documentation**: http://localhost:8000/docs
- **🎛️ Dashboard**: http://localhost:8000/dashboard
- **❤️ Health Check**: http://localhost:8000/health

## 📖 API Documentation

### Authentication Endpoints

```
POST /api/auth/register     # User registration
POST /api/auth/login        # User login
GET  /api/auth/me          # Get current user profile
PUT  /api/auth/me          # Update user profile
```

### Resume Management

```
POST /api/resumes/upload    # Upload and parse resume
GET  /api/resumes/         # List user resumes
GET  /api/resumes/{id}     # Get specific resume
GET  /api/resumes/{id}/analysis  # Get ATS analysis
POST /api/resumes/{id}/reanalyze # Reanalyze with job context
```

### Job Management

```
POST /api/jobs/scrape      # Scrape jobs from RSS feeds
GET  /api/jobs/           # List available jobs
GET  /api/jobs/{id}       # Get specific job
GET  /api/jobs/match/resume/{id}  # Get job matches for resume
```

### Application Tracking

```
POST /api/applications/    # Create job application
GET  /api/applications/   # List applications
PUT  /api/applications/{id}  # Update application status
POST /api/applications/{id}/send-email  # Send application email
```

### Analytics

```
GET /api/analytics/dashboard     # Dashboard analytics
GET /api/analytics/performance   # Performance metrics
GET /api/analytics/resume-insights  # Resume insights
```

## 🏗️ Project Structure

```
job-applier/
├── app/                    # Main application package
│   ├── controllers/        # API route handlers
│   ├── models/            # Database models
│   ├── services/          # Business logic
│   ├── utils/             # Utility functions
│   ├── middleware/        # Authentication & CORS
│   ├── config.py          # Configuration management
│   ├── database.py        # Database setup
│   └── main.py            # FastAPI application
├── templates/             # Jinja2 HTML templates
├── static/               # CSS, JS, images
├── uploads/              # Resume file storage
├── exports/              # Export file storage
├── requirements.txt      # Python dependencies
├── run_app.py           # Application runner
└── README.md            # This file
```

## 🔧 Configuration

### Environment Variables

```env
# Database
DATABASE_URL=sqlite:///./resume_optimizer.db

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Application
DEBUG=True
UPLOAD_DIR=uploads
EXPORT_DIR=exports
```

### Database Setup

```bash
# For SQLite (default)
# No additional setup required

# For PostgreSQL (production)
# 1. Update DATABASE_URL in .env
# 2. Install PostgreSQL
# 3. Create database
```

## 📊 Usage Examples

### 1. Register and Upload Resume

```python
import requests

# Register user
response = requests.post("http://localhost:8000/api/auth/register", json={
    "email": "user@example.com",
    "password": "password123",
    "full_name": "John Doe"
})

token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Upload resume
files = {"file": open("resume.pdf", "rb")}
response = requests.post(
    "http://localhost:8000/api/resumes/upload",
    files=files,
    headers=headers
)

resume_data = response.json()
print(f"ATS Score: {resume_data['ats_score']}")
```

### 2. Scrape Jobs and Find Matches

```python
# Scrape jobs
requests.post("http://localhost:8000/api/jobs/scrape", headers=headers)

# Find matches
resume_id = 1
response = requests.get(
    f"http://localhost:8000/api/jobs/match/resume/{resume_id}",
    headers=headers
)

matches = response.json()["matches"]
for match in matches[:5]:
    print(f"{match['job']['title']} - Score: {match['match_score']}")
```

## 🔬 Testing

```bash
# Test API endpoints
curl http://localhost:8000/health

# Test with authentication
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

## 🚀 Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "run_app.py", "prod"]
```

### Environment Setup

```bash
# Production environment
export DATABASE_URL="postgresql://user:pass@host:port/db"
export JWT_SECRET_KEY="your-production-secret"
export DEBUG=False

python run_app.py prod
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the API documentation at `/docs`
- Review the health check at `/health`
- Open an issue in the repository

## 🔮 Roadmap

- [ ] Advanced AI models integration
- [ ] Multi-language resume support
- [ ] Enhanced job board integrations
- [ ] Mobile app support
- [ ] Advanced analytics and reporting
- [ ] Team collaboration features

---

**Built with ❤️ using FastAPI and modern Python technologies**