# Agape Django - Personality Quiz & Story Platform

A comprehensive Django application that combines personality assessment with interactive storytelling, featuring Google Cloud integration for file storage and text-to-speech capabilities.

## 🚀 Features

- **Personality Quiz System**: Big Five personality assessment with trait analysis
- **Story Management Platform**: Rich story content with multimedia support
- **Google Cloud Integration**: Cloud storage and text-to-speech services
- **REST API**: Complete API for frontend integration with CORS support
- **Admin Interface**: Enhanced Django admin with bulk operations
- **Audio Generation**: Automatic conversion of story text to speech using Google Cloud TTS

## 🛠️ Tech Stack

- **Backend**: Django 5.2.4, Django REST Framework
- **Database**: PostgreSQL (production) / SQLite (development)
- **Cloud Services**: Google Cloud Storage, Google Cloud Text-to-Speech
- **Deployment**: Render (free tier)
- **Frontend Integration**: CORS-enabled API for React/Vue/Angular apps

## 📋 Quick Start

### Prerequisites

- Python 3.13+
- Google Cloud Project with Storage and Text-to-Speech APIs enabled
- PostgreSQL (for production)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Minhaj401/agapedjango.git
   cd agapedjango/agape
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment setup**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Database migration**
   ```bash
   python manage.py migrate
   python manage.py create_initial_superuser
   ```

5. **Run development server**
   ```bash
   python manage.py runserver
   ```

## 🔧 Configuration

### Environment Variables

```env
# Database
POSTGRES_DB=agapedb
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# Django
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# CORS
CORS_ALLOW_ALL_ORIGINS=True  # For development
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Google Cloud
GCS_BUCKET_NAME=your-bucket-name
GOOGLE_SERVICE_ACCOUNT_JSON={"type": "service_account", ...}
```

### Google Cloud Setup

1. **Enable APIs**
   ```bash
   gcloud services enable storage-googleapis-com
   gcloud services enable texttospeech.googleapis.com
   ```

2. **Create storage bucket**
   ```bash
   gsutil mb gs://your-bucket-name
   gsutil uniformbucketlevelaccess set on gs://your-bucket-name
   ```

3. **Service account permissions**
   ```bash
   gcloud projects add-iam-policy-binding your-project-id \
     --member="serviceAccount:your-service-account@your-project-id.iam.gserviceaccount.com" \
     --role="roles/storage.objectAdmin"
   
   gcloud projects add-iam-policy-binding your-project-id \
     --member="serviceAccount:your-service-account@your-project-id.iam.gserviceaccount.com" \
     --role="roles/cloudtts.client"
   ```

## 🌐 API Endpoints

| Endpoint | Method | Description | Authentication |
|----------|--------|-------------|----------------|
| `/api/quiz/` | GET | Get personality quiz questions | None |
| `/api/analyze/` | POST | Submit quiz responses for analysis | None |
| `/api/stories/` | GET | List featured stories | None |
| `/api/stories/{slug}/` | GET | Get story details | None |
| `/admin/` | GET/POST | Django admin interface | Admin login |

### Example API Usage

```javascript
// Fetch personality quiz
const quiz = await fetch('/api/quiz/').then(r => r.json());

// Submit quiz responses
const analysis = await fetch('/api/analyze/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ responses: [1, 2, 3, 4, 5] })
}).then(r => r.json());

// Get stories
const stories = await fetch('/api/stories/').then(r => r.json());
```

## 📱 Frontend Integration

The API is CORS-enabled for frontend framework integration:

```javascript
// React example
useEffect(() => {
  fetch('http://your-api-domain.com/api/stories/')
    .then(response => response.json())
    .then(data => setStories(data.results));
}, []);
```

## 🎯 Key Features

### Personality Assessment
- **Big Five Model**: Openness, Conscientiousness, Extraversion, Agreeableness, Emotional Stability
- **Intelligent Analysis**: Personalized suggestions based on lowest-scoring traits
- **API Integration**: Clean JSON responses for frontend consumption

### Story Platform
- **Rich Content**: Full text stories with cover images and downloadable files
- **Audio Generation**: Automatic text-to-speech using Google Cloud TTS
- **File Management**: Automatic cloud storage with CDN delivery
- **Search & Filter**: Built-in search and pagination

### Cloud Integration
- **Google Cloud Storage**: Automatic file uploads with public URLs
- **Text-to-Speech**: High-quality audio generation with neural voices
- **Cost-Effective**: Free tier covers ~2,000 story audio generations monthly

## 🚀 Deployment

### Render Deployment

1. **Build Command**:
   ```bash
   pip install --upgrade pip setuptools wheel; pip install -r requirements.txt; cd agape; python manage.py collectstatic --noinput
   ```

2. **Start Command**:
   ```bash
   cd agape; python manage.py migrate --noinput; python manage.py create_initial_superuser || true; gunicorn agape.wsgi --workers 3 --bind 0.0.0.0:$PORT
   ```

3. **Environment Variables**: Set all required environment variables in Render dashboard

## 📚 Documentation

Detailed documentation is available in [`documentation.md`](./documentation.md), covering:

- Complete API reference
- Database models and relationships
- File upload workflows
- Audio generation process
- Admin interface guide
- Testing procedures

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Test specific functionality
python manage.py shell
>>> from story_app.utils import GoogleCloudStorageUploader
>>> uploader = GoogleCloudStorageUploader()
>>> print("✓ GCS connection successful")
```

## 📝 Management Commands

```bash
# Generate audio for stories without audio files
python manage.py generate_audio

# Generate audio for all stories (regenerate existing)
python manage.py generate_audio --all

# Generate audio for specific story
python manage.py generate_audio --story-id 1
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
- Check the [documentation](./documentation.md)
- Open an issue on GitHub
- Review Google Cloud setup requirements

## 🔄 Recent Updates

- ✅ Migrated from pyttsx3 to Google Cloud Text-to-Speech for production compatibility
- ✅ Enhanced audio generation to use full story text instead of summaries
- ✅ Added comprehensive CORS configuration for frontend integration
- ✅ Optimized API responses to exclude sensitive internal data
- ✅ Updated deployment configuration for Render free tier