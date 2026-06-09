# 🎨 **Frontend Integration Guide**

## 📋 **Overview**

Your Smart Resume Optimizer backend is now **100% frontend-ready** with a clean, modular architecture and comprehensive API endpoints perfect for any frontend framework.

## 🌐 **API Architecture**

### **Base URL**
```
http://localhost:8000/api/v1
```

### **API Versioning**
- All endpoints are versioned under `/api/v1/`
- Future versions can be added as `/api/v2/` etc.
- Backward compatibility maintained

## 🔌 **CORS Configuration**

### **Development Mode** (Automatic)
The backend automatically allows these frontend development servers:
- **React**: `http://localhost:3000`, `http://localhost:3001`
- **Vue.js**: `http://localhost:8080`, `http://localhost:8081`
- **Angular**: `http://localhost:4200`
- **Vite**: `http://localhost:5173`, `http://localhost:5174`
- **All 127.0.0.1 variants**

### **Production Mode**
Set `CORS_ORIGINS` in your `.env` file:
```bash
CORS_ORIGINS=["https://yourdomain.com", "https://app.yourdomain.com"]
```

## 🛠️ **API Endpoints Overview**

### **Authentication** (`/api/v1/auth`)
```javascript
// Register user
POST /api/v1/auth/register
{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe"
}

// Login user  
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "password123"
}

// Get current user
GET /api/v1/auth/me
Headers: { Authorization: "Bearer <token>" }
```

### **Resumes** (`/api/v1/resumes`)
```javascript
// Upload resume
POST /api/v1/resumes/upload
Content-Type: multipart/form-data
FormData: { file: File }

// Get user resumes
GET /api/v1/resumes
Headers: { Authorization: "Bearer <token>" }

// Get ATS score
GET /api/v1/resumes/{resume_id}/ats-score
Headers: { Authorization: "Bearer <token>" }
```

### **Jobs** (`/api/v1/jobs`)
```javascript
// Search jobs
GET /api/v1/jobs?skip=0&limit=20&search=developer

// Get job details
GET /api/v1/jobs/{job_id}

// Match resume to jobs
POST /api/v1/jobs/match
{
  "resume_id": 1,
  "job_filters": {...}
}
```

### **Applications** (`/api/v1/applications`)
```javascript
// Create application
POST /api/v1/applications
{
  "job_id": 1,
  "resume_id": 1,
  "cover_letter": "Generated letter..."
}

// Get user applications
GET /api/v1/applications
Headers: { Authorization: "Bearer <token>" }
```

### **Analytics** (`/api/v1/analytics`)
```javascript
// Get dashboard data
GET /api/v1/analytics/dashboard
Headers: { Authorization: "Bearer <token>" }

// Get insights
GET /api/v1/analytics/insights
Headers: { Authorization: "Bearer <token>" }
```

## 💻 **Frontend Framework Examples**

### **React with Axios**
```jsx
import axios from 'axios';

const API_BASE = 'http://localhost:8000/api/v1';

// Setup axios instance
const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Example: Login
const login = async (email, password) => {
  const response = await api.post('/auth/login', { email, password });
  localStorage.setItem('token', response.data.access_token);
  return response.data;
};

// Example: Upload resume
const uploadResume = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/resumes/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return response.data;
};
```

### **Vue.js with Fetch**
```javascript
// composables/useApi.js
export const useApi = () => {
  const API_BASE = 'http://localhost:8000/api/v1';
  
  const apiCall = async (endpoint, options = {}) => {
    const token = localStorage.getItem('token');
    const headers = {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers,
    };
    
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }
    
    return response.json();
  };
  
  return { apiCall };
};

// Example usage in component
import { useApi } from '@/composables/useApi';

export default {
  setup() {
    const { apiCall } = useApi();
    
    const login = async (credentials) => {
      const data = await apiCall('/auth/login', {
        method: 'POST',
        body: JSON.stringify(credentials),
      });
      localStorage.setItem('token', data.access_token);
      return data;
    };
    
    return { login };
  }
};
```

### **Angular with HttpClient**
```typescript
// services/api.service.ts
import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private apiUrl = 'http://localhost:8000/api/v1';
  
  constructor(private http: HttpClient) {}
  
  private getHeaders(): HttpHeaders {
    const token = localStorage.getItem('token');
    return new HttpHeaders({
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` })
    });
  }
  
  login(credentials: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/auth/login`, credentials);
  }
  
  getResumes(): Observable<any> {
    return this.http.get(`${this.apiUrl}/resumes`, {
      headers: this.getHeaders()
    });
  }
}
```

## 📱 **Mobile Development**

### **React Native**
```javascript
// Same as React example, but ensure you handle CORS properly
const API_BASE = 'http://10.0.2.2:8000/api/v1'; // Android emulator
// const API_BASE = 'http://localhost:8000/api/v1'; // iOS simulator
```

### **Flutter**
```dart
import 'package:http/http.dart' as http;
import 'dart:convert';

class ApiService {
  static const String baseUrl = 'http://10.0.2.2:8000/api/v1';
  
  static Future<Map<String, dynamic>> login(String email, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );
    
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to login');
    }
  }
}
```

## 🔐 **Authentication Flow**

### **1. Register/Login**
```javascript
// Register
const registerUser = async (userData) => {
  const response = await fetch('/api/v1/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(userData)
  });
  return response.json();
};

// Login
const loginUser = async (email, password) => {
  const response = await fetch('/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  const data = await response.json();
  
  // Store token
  localStorage.setItem('token', data.access_token);
  return data;
};
```

### **2. Use Token for Protected Routes**
```javascript
const getProtectedData = async () => {
  const token = localStorage.getItem('token');
  const response = await fetch('/api/v1/resumes', {
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    }
  });
  return response.json();
};
```

## 📤 **File Upload Examples**

### **Resume Upload**
```javascript
const uploadResume = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const token = localStorage.getItem('token');
  const response = await fetch('/api/v1/resumes/upload', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`
      // Don't set Content-Type for FormData
    },
    body: formData
  });
  
  return response.json();
};

// Usage in React
const handleFileUpload = async (event) => {
  const file = event.target.files[0];
  if (file) {
    try {
      const result = await uploadResume(file);
      console.log('Upload successful:', result);
    } catch (error) {
      console.error('Upload failed:', error);
    }
  }
};
```

## 📊 **Real-time Data with WebSockets** (Future Enhancement)

The backend is ready for WebSocket integration:
```javascript
// Future WebSocket endpoint
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  // Handle real-time updates (job matches, application status, etc.)
};
```

## 🎨 **UI/UX Recommendations**

### **Key Features to Implement**
1. **Dashboard**: Show resume scores, application stats, recent activity
2. **Resume Upload**: Drag & drop interface with progress bars
3. **Job Matching**: Cards/list view with match percentages
4. **ATS Scoring**: Visual score display with improvement suggestions
5. **Application Tracking**: Status timeline with email confirmations

### **Responsive Design**
- Mobile-first approach
- Progressive Web App (PWA) capabilities
- Offline functionality for viewing data

## 🔧 **Development Tools**

### **API Testing**
```bash
# Health check
curl http://localhost:8000/health

# API documentation
open http://localhost:8000/docs

# Alternative docs
open http://localhost:8000/redoc
```

### **Environment Setup**
```bash
# Start backend
python main.py

# Backend runs on: http://localhost:8000
# API base: http://localhost:8000/api/v1
# Docs: http://localhost:8000/docs
```

## 🚀 **Production Deployment**

### **Environment Variables**
```bash
# Production .env
ENVIRONMENT=production
DEBUG=False
DATABASE_URL=postgresql://user:pass@host:5432/db
JWT_SECRET_KEY=your-super-secure-64-char-secret
CORS_ORIGINS=["https://yourdomain.com"]
```

### **HTTPS Considerations**
```javascript
// Production API base
const API_BASE = 'https://api.yourdomain.com/api/v1';

// Ensure secure cookie settings
const cookieOptions = {
  secure: true,
  sameSite: 'strict',
  httpOnly: true
};
```

## 📚 **Interactive API Documentation**

Visit these URLs when your backend is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🎯 **Next Steps for Frontend Development**

1. **Choose your framework** (React, Vue, Angular, React Native, Flutter)
2. **Setup CORS** (already configured for development)
3. **Implement authentication** (register, login, token management)
4. **Build core features** (upload, score, match, apply)
5. **Add real-time updates** (WebSocket integration)
6. **Deploy to production** (with proper environment variables)

## ✅ **Backend Status**

Your backend is now **100% frontend-ready** with:
- ✅ **Modular architecture**
- ✅ **RESTful API design**
- ✅ **Comprehensive CORS support**
- ✅ **JWT authentication**
- ✅ **File upload capabilities**
- ✅ **Interactive documentation**
- ✅ **Production-ready configuration**

**🎊 Ready to build amazing frontend experiences!** 🚀
