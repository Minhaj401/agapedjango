# Story App - Comprehensive Documentation

## Table of Contents
1. [Overview](#overview)
2. [Architecture](#architecture)
3. [File Structure](#file-structure)
4. [Models](#models)
5. [Views & API Endpoints](#views--api-endpoints)
6. [Serializers](#serializers)
7. [Utilities](#utilities)
8. [Admin Interface](#admin-interface)
9. [Management Commands](#management-commands)
10. [URL Configuration](#url-configuration)
11. [Data Flow](#data-flow)
12. [File Upload Process](#file-upload-process)
13. [Audio Generation Process](#audio-generation-process)
14. [API Usage Examples](#api-usage-examples)
15. [Configuration](#configuration)
16. [CORS Configuration](#cors-configuration)
17. [Deployment](#deployment)
18. [Google Cloud Text-to-Speech Integration](#google-cloud-text-to-speech-integration)
19. [Testing](#testing)

---

## Overview

The **Story App** is a Django application designed to manage digital stories with multimedia content. It provides a complete content management system for stories that includes:

- **Story Management**: Create, read, and manage story content
- **File Uploads**: Handle cover images, story files (PDF/ePub), and audio files
- **Google Cloud Storage Integration**: Automatic file upload to GCS with public URL generation
- **Text-to-Speech**: Automatic audio generation from story text using Google Cloud TTS
- **REST API**: Complete API for frontend integration with CORS support
- **Admin Interface**: Rich admin interface for content management

### Key Features
- ✅ **Featured Stories Management**: Mark stories as featured for public display
- ✅ **Multi-format File Support**: Images (SVG, PNG, JPG), Documents (PDF, ePub, TXT), Audio (WAV, MP3)
- ✅ **Cloud-based Audio Generation**: Convert story text to speech using Google Cloud Text-to-Speech API
- ✅ **SEO-Friendly URLs**: Automatic slug generation from story titles
- ✅ **Search & Filtering**: Built-in search functionality for stories
- ✅ **Pagination**: Paginated API responses for better performance
- ✅ **Rich Admin Interface**: Enhanced Django admin with file previews and bulk actions

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Story App Architecture                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    │
│  │   Client    │────│  REST API    │────│     Views       │    │
│  │ (Frontend)  │    │ Endpoints    │    │ (Business Logic)│    │
│  └─────────────┘    └──────────────┘    └─────────────────┘    │
│                                                   │              │
│                                                   ▼              │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    │
│  │   Django    │────│ Serializers  │────│     Models      │    │
│  │   Admin     │    │ (Data Trans) │    │ (Data Layer)    │    │
│  └─────────────┘    └──────────────┘    └─────────────────┘    │
│                                                   │              │
│                                                   ▼              │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    │
│  │ Management  │    │   Utils      │────│    Database     │    │
│  │ Commands    │    │ (GCS + TTS)  │    │   (SQLite)      │    │
│  └─────────────┘    └──────────────┘    └─────────────────┘    │
│                              │                                  │
│                              ▼                                  │
│                    ┌──────────────────┐                        │
│                    │ Google Cloud     │                        │
│                    │ Storage (Files)  │                        │
│                    └──────────────────┘                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## File Structure

```
story_app/
├── __init__.py                    # Package initialization
├── apps.py                       # App configuration
├── models.py                     # Data models (Story)
├── views.py                      # API views and business logic
├── serializers.py                # Data serialization for API
├── urls.py                       # URL routing configuration
├── admin.py                      # Django admin interface
├── utils.py                      # Utilities (GCS upload, TTS)
├── tests.py                      # Test placeholder
├── migrations/                   # Database migrations
│   ├── __init__.py
│   └── 0001_initial.py          # Initial migration
└── management/                   # Management commands
    ├── __init__.py
    └── commands/
        ├── __init__.py
        └── generate_audio.py     # Audio generation command
```

---

## Models

### Story Model (`models.py`)

The `Story` model is the core entity that represents a digital story with multimedia attachments.

#### Fields

| Field | Type | Description | Required | Notes |
|-------|------|-------------|----------|-------|
| `id` | BigAutoField | Primary key | Auto | Auto-generated |
| `title` | CharField(200) | Story title | ✅ | Used for slug generation |
| `featured` | BooleanField | Featured status | No | Default: False |
| `short_summary` | TextField | Brief story description | ✅ | Fallback for audio generation |
| `text` | TextField | Full story content | No | Primary source for audio generation |
| `slug` | SlugField(200) | SEO-friendly URL slug | Auto | Auto-generated from title |
| `created_at` | DateTimeField | Creation timestamp | Auto | Auto-generated |
| `updated_at` | DateTimeField | Last update timestamp | Auto | Auto-updated |

#### File Upload Fields (Temporary)
| Field | Type | Description | Purpose |
|-------|------|-------------|---------|
| `cover_image_upload` | ImageField | Uploaded cover image | Temporary storage before GCS upload |
| `story_file_upload` | FileField | Uploaded story file | Temporary storage before GCS upload |
| `audio_file_upload` | FileField | Uploaded audio file | Temporary storage before GCS upload |

#### GCS URL Fields (Permanent)
| Field | Type | Description | Generated From |
|-------|------|-------------|----------------|
| `cover_image` | URLField(500) | GCS URL for cover image | `cover_image_upload` |
| `file` | URLField(500) | GCS URL for story file | `story_file_upload` |
| `audiofile` | URLField(500) | GCS URL for audio file | `audio_file_upload` or TTS |

#### Model Methods

##### `save(*args, **kwargs)`
**Purpose**: Orchestrates the complete file upload and processing workflow.

**Process Flow**:
```
1. Generate unique slug from title
2. Handle file uploads to GCS (_handle_file_uploads)
3. Save model to database
4. Clean up temporary files (_cleanup_temp_files)
```

##### `_handle_file_uploads()`
**Purpose**: Upload files to Google Cloud Storage and update URL fields.

**Detailed Process**:
```python
# 1. Initialize GCS uploader
uploader = GoogleCloudStorageUploader()

# 2. Upload cover image (if provided)
if self.cover_image_upload:
    self.cover_image = uploader.upload_cover_image(self.cover_image_upload)

# 3. Upload story file (if provided)  
if self.story_file_upload:
    self.file = uploader.upload_story_file(self.story_file_upload)

# 4. Handle audio: Upload or Generate
if self.audio_file_upload:
    # Use uploaded audio file
    self.audiofile = uploader.upload_audio_file(self.audio_file_upload)
else:
    # Generate audio from text (preferred) or short_summary (fallback)
    source_text = self.text if self.text else self.short_summary
    if source_text and not self.audiofile:
        self.audiofile = generate_audio_from_summary(source_text, self.title)
```

##### `_cleanup_temp_files()`
**Purpose**: Remove temporary uploaded files after successful GCS upload.

**Process**:
```python
# Clean up temporary files for each upload field
for field_name in ['cover_image_upload', 'story_file_upload', 'audio_file_upload']:
    field = getattr(self, field_name)
    if field and hasattr(field, 'path'):
        if os.path.exists(field.path):
            os.remove(field.path)  # Delete physical file
        setattr(self, field_name, None)  # Clear field reference
```

##### `get_absolute_url()`
**Purpose**: Generate canonical URL for the story.
**Returns**: `/api/stories/{slug}/`

#### Meta Options
```python
class Meta:
    ordering = ['-created_at']        # Newest first
    verbose_name = 'Story'
    verbose_name_plural = 'Stories'
```

---

## Views & API Endpoints

### View Classes (`views.py`)

#### StoryPagination
**Purpose**: Custom pagination configuration for story list views.

```python
class StoryPagination(PageNumberPagination):
    page_size = 10                # Stories per page
    page_size_query_param = 'page_size'  # Allow client to customize
    max_page_size = 100          # Maximum allowed page size
```

#### StoryListView
**Purpose**: List featured stories with search, filtering, and pagination.

**Configuration**:
- **Base Class**: `generics.ListAPIView` (read-only)
- **Queryset**: Only featured stories (`featured=True`)
- **Serializer**: `StoryListSerializer` (lightweight)
- **Pagination**: `StoryPagination`
- **Search Fields**: `['title', 'short_summary']`
- **Ordering**: `-created_at` (newest first)
- **Filtering**: Built-in DRF filters

**Query Parameters**:
- `search`: Search in title and summary
- `ordering`: Sort by `title` or `created_at`
- `page`: Page number for pagination
- `page_size`: Number of items per page (max 100)

**Example Requests**:
```bash
GET /api/stories/                          # All featured stories
GET /api/stories/?search=enchanted        # Search for "enchanted"
GET /api/stories/?ordering=title          # Sort by title A-Z
GET /api/stories/?page=2&page_size=5      # Page 2, 5 items per page
```

#### StoryDetailView
**Purpose**: Retrieve individual story by slug with full details.

**Configuration**:
- **Base Class**: `generics.RetrieveAPIView` (read-only)
- **Lookup Field**: `slug` (SEO-friendly URLs)
- **Serializer**: `StoryDetailSerializer` (complete data)

**Example Request**:
```bash
GET /api/stories/the-enchanted-garden/     # Get story by slug
```

### API Response Structure

#### List Response (`StoryListView`)
```json
{
    "count": 10,
    "next": "http://example.com/api/stories/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "title": "The Enchanted Garden",
            "featured": true,
            "short_summary": "A magical tale of discovery...",
            "text": "Once upon a time...",
            "cover_image": "https://storage.googleapis.com/bucket/covers/uuid.svg",
            "slug": "the-enchanted-garden",
            "detail_url": "/api/stories/the-enchanted-garden/",
            "created_at": "2025-10-08T00:30:00Z"
        }
    ]
}
```

#### Detail Response (`StoryDetailView`)
```json
{
    "id": 1,
    "title": "The Enchanted Garden",
    "featured": true,
    "short_summary": "A magical tale of discovery...",
    "text": "Once upon a time, in a magical garden...",
    "cover_image": "https://storage.googleapis.com/bucket/covers/uuid.svg",
    "file": "https://storage.googleapis.com/bucket/files/uuid.pdf",
    "audiofile": "https://storage.googleapis.com/bucket/audio/uuid.wav",
    "slug": "the-enchanted-garden",
    "detail_url": "/api/stories/the-enchanted-garden/",
    "created_at": "2025-10-08T00:30:00Z",
    "updated_at": "2025-10-08T00:35:00Z"
}
```

---

## Serializers

### Serializer Classes (`serializers.py`)

#### BaseStorySerializer
**Purpose**: Shared functionality for all story serializers.

**Features**:
- `detail_url` field generation with fallback logic
- Robust URL resolution (handles namespaced and non-namespaced URLs)

```python
def get_detail_url(self, obj):
    """Generate detail URL with multiple fallback strategies"""
    request = self.context.get('request')
    
    # Strategy 1: Try namespaced URL
    # Strategy 2: Try non-namespaced URL  
    # Strategy 3: Manual URL construction
    
    for name in ('story-detail', 'story_app:story-detail'):
        try:
            if request:
                return request.build_absolute_uri(reverse(name, kwargs={'slug': obj.slug}))
            return reverse(name, kwargs={'slug': obj.slug})
        except Exception:
            continue
    
    # Fallback: construct URL manually
    if request:
        return request.build_absolute_uri(f"/api/stories/{obj.slug}/")
    return f"/api/stories/{obj.slug}/"
```

#### StoryListSerializer
**Purpose**: Lightweight serializer for story list views.

**Fields Included**:
- Basic info: `id`, `title`, `featured`, `slug`
- Content: `short_summary`, `text`
- Media: `cover_image` (no files or audio for performance)
- Meta: `detail_url`, `created_at`

**Use Case**: Optimized for list views where full file information isn't needed.

#### StoryDetailSerializer
**Purpose**: Complete serializer for individual story details.

**Fields Included**:
- All fields from `StoryListSerializer`
- Additional files: `file`, `audiofile`
- Additional meta: `updated_at`

**Use Case**: Full story information including all media files and metadata.

---

## Utilities

### Utility Classes (`utils.py`)

#### GoogleCloudStorageUploader
**Purpose**: Handle all file uploads to Google Cloud Storage.

##### Initialization & Authentication
```python
def __init__(self):
    self.bucket_name = getattr(settings, 'GCS_BUCKET_NAME', 'your-stories-bucket')
    self.client = self._get_storage_client()
    self.bucket = self.client.bucket(self.bucket_name)

def _get_storage_client(self):
    """Initialize GCS client with multiple authentication methods"""
    
    # Method 1: Service account file path
    credentials_path = getattr(settings, 'GOOGLE_APPLICATION_CREDENTIALS', None)
    if credentials_path and os.path.exists(credentials_path):
        return storage.Client.from_service_account_json(credentials_path)
    
    # Method 2: Base64 encoded service account JSON
    service_account_json = getattr(settings, 'GOOGLE_SERVICE_ACCOUNT_JSON', None)
    if service_account_json:
        # Handle base64 encoding/decoding
        service_account_info = json.loads(service_account_json)
        credentials = service_account.Credentials.from_service_account_info(service_account_info)
        return storage.Client(credentials=credentials)
    
    # Method 3: Default credentials (for GCP environments)
    return storage.Client()
```

##### File Upload Methods

**`upload_file(file, folder, filename=None)`**
- **Purpose**: Generic file upload method
- **Parameters**:
  - `file`: File object to upload
  - `folder`: Target folder (`covers/`, `files/`, `audio/`)
  - `filename`: Optional custom filename (UUID generated if not provided)
- **Returns**: Public URL of uploaded file

**Process Flow**:
```
1. Generate unique filename (UUID + extension) if not provided
2. Create blob path: {folder}/{filename}
3. Upload file content to GCS
4. Attempt to make file public (handles uniform bucket-level access)
5. Return public URL
```

**Specialized Upload Methods**:
- `upload_cover_image(image_file)` → uploads to `covers/` folder
- `upload_story_file(story_file)` → uploads to `files/` folder  
- `upload_audio_file(audio_file, filename=None)` → uploads to `audio/` folder

#### TextToSpeechGenerator
**Purpose**: Generate audio files from text using local TTS engine.

##### Configuration
```python
def _configure_engine(self):
    """Configure TTS engine with customizable settings"""
    
    # Speech rate (words per minute)
    tts_rate = getattr(settings, 'TTS_VOICE_RATE', 150)
    self.engine.setProperty('rate', tts_rate)
    
    # Volume level (0.0 to 1.0)
    tts_volume = getattr(settings, 'TTS_VOICE_VOLUME', 0.9)  
    self.engine.setProperty('volume', tts_volume)
    
    # Voice selection (prefer female voices)
    voices = self.engine.getProperty('voices')
    if voices:
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
        else:
            self.engine.setProperty('voice', voices[0].id)
```

##### Audio Generation Methods

**`generate_audio_from_text(text, filename=None)`**
- **Purpose**: Convert text to speech using Google Cloud TTS and upload to GCS
- **Process**:
  1. Initialize Google Cloud TTS client
  2. Configure voice settings (en-US-Journey-F)
  3. Create synthesis input from text
  4. Call Google TTS API to generate audio
  5. Create temporary MP3 file
  6. Upload audio file to GCS
  7. Clean up temporary file
  8. Return public URL

**`generate_story_audio(story_summary, story_title)`**
- **Purpose**: Generate audio specifically for stories using full text or summary
- **Features**:
  - Prioritizes full story text over short summary
  - Creates SEO-friendly filename from story title
  - Uses Google Cloud TTS for high-quality audio
  - Returns public URL for integration with Story model

#### Convenience Functions

**`upload_to_gcs(file, folder, filename=None)`**
- **Purpose**: Quick access function for file uploads
- **Usage**: Direct file upload without class instantiation

**`generate_audio_from_summary(summary, title)`**
- **Purpose**: Quick access function for audio generation
- **Usage**: Generate audio from story content without class instantiation

---

## Admin Interface

### StoryAdmin Class (`admin.py`)

#### List View Configuration
```python
list_display = ['title', 'featured', 'slug', 'has_cover_image', 'has_file', 'has_audio', 'created_at']
list_filter = ['featured', 'created_at', 'updated_at']  
search_fields = ['title', 'short_summary', 'text', 'slug']
list_editable = ['featured']  # Quick edit featured status
list_per_page = 20
```

#### Form Configuration
```python
fieldsets = (
    ('Basic Information', {
        'fields': ('title', 'slug', 'featured', 'short_summary', 'text')
    }),
    ('File Uploads', {
        'fields': ('cover_image_upload', 'story_file_upload', 'audio_file_upload'),
        'description': 'Upload files here. They will be automatically uploaded to Google Cloud Storage.'
    }),
    ('Generated URLs (Read-only)', {
        'fields': ('cover_image', 'view_cover_image', 'file', 'view_file_link', 'audiofile', 'view_audio_link'),
        'description': 'URLs to files stored in Google Cloud Storage (automatically generated after upload).',
        'classes': ('collapse',)
    }),
    ('Timestamps', {
        'fields': ('created_at', 'updated_at'),
        'classes': ('collapse',)
    })
)
```

#### Custom Display Methods

**File Status Indicators**:
- `has_cover_image(obj)` → Boolean indicator with checkmark/X
- `has_file(obj)` → Boolean indicator for story file
- `has_audio(obj)` → Boolean indicator for audio file

**Media Previews**:
- `view_cover_image(obj)` → Thumbnail preview with link to full image
- `view_file_link(obj)` → Download link for story file
- `view_audio_link(obj)` → Embedded audio player with direct link

**Example Audio Player HTML**:
```html
<audio controls>
    <source src="https://storage.googleapis.com/bucket/audio/file.wav" type="audio/wav">
    Your browser does not support the audio element.
</audio>
<br>
<a href="https://storage.googleapis.com/bucket/audio/file.wav" target="_blank">Direct Link</a>
```

#### Bulk Actions

**`make_featured(self, request, queryset)`**
- **Purpose**: Mark multiple stories as featured
- **Usage**: Select stories → Actions → "Mark selected stories as featured"

**`make_not_featured(self, request, queryset)`**
- **Purpose**: Remove featured status from multiple stories
- **Usage**: Bulk unfeaturing of stories

**`generate_audio_for_selected(self, request, queryset)`**
- **Purpose**: Generate audio for stories that don't have it
- **Process**:
  1. Filter stories without audio files
  2. Generate audio from `short_summary` or `text`
  3. Update story with generated audio URL
  4. Provide success/error feedback

---

## Management Commands

### generate_audio.py

**Purpose**: Command-line tool for bulk audio generation.

#### Usage Examples
```bash
# Generate audio for stories without audio
python manage.py generate_audio

# Regenerate audio for all stories
python manage.py generate_audio --all

# Generate audio for specific story
python manage.py generate_audio --story-id 123
```

#### Command Arguments
- `--all`: Regenerate audio for all stories (including those with existing audio)
- `--story-id INTEGER`: Generate audio for specific story ID

#### Process Flow
```
1. Parse command arguments
2. If --story-id provided:
   - Get specific story
   - Generate audio (force=True)
3. If --all provided:
   - Get all stories
   - Generate audio for each (force=True)
4. Default behavior:
   - Get stories without audio files
   - Generate audio for each
5. Report success/error counts
```

#### Error Handling
- Missing story ID → Error message and exit
- Empty summary → Skip with warning
- Existing audio (without --all) → Skip with warning
- Generation errors → Continue with error count

---

## URL Configuration

### URL Patterns (`urls.py`)

```python
app_name = 'story_app'

urlpatterns = [
    # Main API endpoints (Read-only) - shows only featured stories
    path('api/stories/', views.StoryListView.as_view(), name='story-list'),
    path('api/stories/<slug:slug>/', views.StoryDetailView.as_view(), name='story-detail'),
]
```

#### URL Structure
- **List Endpoint**: `/api/stories/`
  - **Method**: GET only
  - **Purpose**: List featured stories with search/pagination
  - **Name**: `story_app:story-list`

- **Detail Endpoint**: `/api/stories/<slug>/`
  - **Method**: GET only  
  - **Purpose**: Get individual story by slug
  - **Name**: `story_app:story-detail`
  - **Example**: `/api/stories/the-enchanted-garden/`

#### Integration with Main URLs
```python
# In agape/urls.py
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('quiz.urls')),
    path('', include('story_app.urls')),  # Story app URLs
]
```

---

## Data Flow

### Complete Story Creation Flow

```mermaid
graph TD
    A[Admin/API Creates Story] --> B[Story.save() called]
    B --> C[Generate unique slug]
    C --> D[_handle_file_uploads()]
    D --> E{Files uploaded?}
    E -->|Yes| F[Upload to Google Cloud Storage]
    E -->|No| G[Check for audio generation]
    F --> H[Update GCS URL fields]
    H --> G
    G --> I{Audio needed?}
    I -->|Yes| J[Generate audio from text/summary]
    I -->|No| K[Save to database]
    J --> L[Upload audio to GCS]
    L --> M[Update audio URL field]
    M --> K
    K --> N[_cleanup_temp_files()]
    N --> O[Story creation complete]
```

### API Request Flow

```mermaid
graph TD
    A[Client Request] --> B{Endpoint Type}
    B -->|List| C[StoryListView]
    B -->|Detail| D[StoryDetailView]
    C --> E[Filter featured=True]
    E --> F[Apply search/pagination]
    F --> G[StoryListSerializer]
    D --> H[Lookup by slug]
    H --> I[StoryDetailSerializer]
    G --> J[Return paginated results]
    I --> K[Return story details]
    J --> L[JSON Response]
    K --> L
```

### File Upload Process Flow

```mermaid
graph TD
    A[File Upload via Admin] --> B[Temporary file storage]
    B --> C[Story.save triggered]
    C --> D[GoogleCloudStorageUploader.init]
    D --> E{Authentication Method}
    E -->|File Path| F[Load service account JSON]
    E -->|Environment| G[Load from env variable]
    E -->|Default| H[Use default credentials]
    F --> I[Create GCS client]
    G --> I
    H --> I
    I --> J[Upload file to bucket]
    J --> K{Make public?}
    K -->|Success| L[File public and accessible]
    K -->|Uniform Access| M[File accessible via bucket policy]
    L --> N[Return public URL]
    M --> N
    N --> O[Update model URL field]
    O --> P[Delete temporary file]
```

---

## Audio Generation Process

### Text-to-Speech Workflow

```mermaid
graph TD
    A[Audio Generation Triggered] --> B{Audio source available?}
    B -->|No| C[Skip audio generation]
    B -->|Yes| D[Initialize Google Cloud TTS Client]
    D --> E[Configure Voice Settings]
    E --> F[Set en-US-Journey-F Female Voice]
    F --> G[Set Audio Format to MP3]
    G --> H[Create synthesis input from text]
    H --> I[Call Google TTS API]
    I --> J[Receive audio content]
    J --> K[Create temporary MP3 file]
    K --> L[Upload audio to GCS]
    L --> M[Get public URL]
    M --> N[Delete temporary file]
    N --> O[Return audio URL]
```

### Audio Source Priority

```mermaid
graph TD
    A[Determine Audio Source] --> B{Manual audio upload?}
    B -->|Yes| C[Use uploaded audio file]
    B -->|No| D{Text field available?}
    D -->|Yes| E[Use story.text for TTS]
    D -->|No| F{Short summary available?}
    F -->|Yes| G[Use story.short_summary for TTS]
    F -->|No| H[No audio generated]
    C --> I[Upload to GCS]
    E --> J[Generate TTS audio]
    G --> J
    J --> I
    I --> K[Audio URL saved to model]
```

---

## API Usage Examples

### Frontend Integration Examples

#### Fetch All Featured Stories
```javascript
// Get featured stories with search
async function getFeaturedStories(searchTerm = '', page = 1) {
    const params = new URLSearchParams({
        page: page,
        page_size: 10
    });
    
    if (searchTerm) {
        params.append('search', searchTerm);
    }
    
    const response = await fetch(`/api/stories/?${params}`);
    const data = await response.json();
    
    return {
        stories: data.results,
        totalCount: data.count,
        nextPage: data.next,
        previousPage: data.previous
    };
}
```

#### Get Story Details
```javascript
// Get individual story by slug
async function getStoryDetails(slug) {
    const response = await fetch(`/api/stories/${slug}/`);
    const story = await response.json();
    
    return {
        title: story.title,
        content: story.text,
        summary: story.short_summary,
        coverImage: story.cover_image,
        storyFile: story.file,
        audioFile: story.audiofile,
        createdAt: new Date(story.created_at)
    };
}
```

#### Search Stories
```javascript
// Search with pagination
async function searchStories(query, options = {}) {
    const params = new URLSearchParams({
        search: query,
        page: options.page || 1,
        page_size: options.pageSize || 10,
        ordering: options.ordering || '-created_at'
    });
    
    const response = await fetch(`/api/stories/?${params}`);
    return await response.json();
}

// Usage examples
searchStories('enchanted');                    // Search for "enchanted"
searchStories('garden', { page: 2 });         // Page 2 of results
searchStories('magic', { ordering: 'title' }); // Sort by title
```

### cURL Examples

#### List Featured Stories
```bash
# Basic list request
curl -X GET "http://localhost:8000/api/stories/"

# With search parameter
curl -X GET "http://localhost:8000/api/stories/?search=enchanted"

# With pagination
curl -X GET "http://localhost:8000/api/stories/?page=2&page_size=5"

# With ordering
curl -X GET "http://localhost:8000/api/stories/?ordering=title"
```

#### Get Story Details
```bash
# Get story by slug
curl -X GET "http://localhost:8000/api/stories/the-enchanted-garden/"

# Pretty print JSON response
curl -X GET "http://localhost:8000/api/stories/the-enchanted-garden/" | python -m json.tool
```

---

## Configuration

### Required Settings (`settings.py`)

#### Google Cloud Storage Configuration
```python
# Google Cloud Storage settings
GCS_BUCKET_NAME = os.getenv('GCS_BUCKET_NAME', 'your-stories-bucket')
GOOGLE_APPLICATION_CREDENTIALS = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
GOOGLE_SERVICE_ACCOUNT_JSON = os.getenv('GOOGLE_SERVICE_ACCOUNT_JSON')

# Google Cloud Storage ACL settings (for uniform bucket-level access)
GS_DEFAULT_ACL = os.getenv('GS_DEFAULT_ACL')
GS_BUCKET_ACL = os.getenv('GS_BUCKET_ACL')
```

#### File Upload Configuration
```python
# File upload limits (10MB default)
FILE_UPLOAD_MAX_MEMORY_SIZE = int(os.getenv('FILE_UPLOAD_MAX_MEMORY_SIZE', '10485760'))
DATA_UPLOAD_MAX_MEMORY_SIZE = int(os.getenv('DATA_UPLOAD_MAX_MEMORY_SIZE', '10485760'))
```

#### Text-to-Speech Configuration
```python
# Text-to-Speech settings
TTS_VOICE_RATE = int(os.getenv('TTS_VOICE_RATE', '150'))      # Words per minute
TTS_VOICE_VOLUME = float(os.getenv('TTS_VOICE_VOLUME', '0.9')) # Volume level (0.0-1.0)
```

### Environment Variables (`.env`)

```bash
# Google Cloud Storage
GCS_BUCKET_NAME=agapemin
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json

# Alternative: inline service account JSON (base64 encoded)
# GOOGLE_SERVICE_ACCOUNT_JSON=base64-encoded-json-content

# Google Cloud Storage ACL settings
GS_DEFAULT_ACL=None
GS_BUCKET_ACL=None

# File upload limits (10MB = 10,485,760 bytes)
FILE_UPLOAD_MAX_MEMORY_SIZE=10485760
DATA_UPLOAD_MAX_MEMORY_SIZE=10485760

# Text-to-Speech settings
TTS_VOICE_RATE=150        # Speech rate (words per minute)
TTS_VOICE_VOLUME=0.9      # Volume level (0.0 to 1.0)
```

### Google Cloud Setup Requirements

#### 1. Create Google Cloud Project
```bash
# Using gcloud CLI
gcloud projects create your-project-id
gcloud config set project your-project-id
```

#### 2. Enable Required APIs
```bash
# Enable Cloud Storage API
gcloud services enable storage-googleapis-com
```

#### 3. Create Storage Bucket
```bash
# Create bucket with uniform bucket-level access
gsutil mb -p your-project-id gs://your-bucket-name
gsutil uniformbucketlevelaccess set on gs://your-bucket-name
```

#### 4. Create Service Account
```bash
# Create service account
gcloud iam service-accounts create story-app-service \
    --display-name="Story App Service Account"

# Grant storage permissions
gcloud projects add-iam-policy-binding your-project-id \
    --member="serviceAccount:story-app-service@your-project-id.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

# Create and download key file
gcloud iam service-accounts keys create service-account.json \
    --iam-account="story-app-service@your-project-id.iam.gserviceaccount.com"
```

#### 5. Configure Bucket Permissions
```bash
# Make bucket publicly readable (if needed)
gsutil iam ch allUsers:objectViewer gs://your-bucket-name
```

#### 5. Enable Text-to-Speech API
```bash
# Enable Cloud Text-to-Speech API
gcloud services enable texttospeech.googleapis.com
```

#### 6. Grant Text-to-Speech Permissions
```bash
# Grant TTS permissions to service account
gcloud projects add-iam-policy-binding your-project-id \
    --member="serviceAccount:story-app-service@your-project-id.iam.gserviceaccount.com" \
    --role="roles/cloudtts.client"
```

---

## CORS Configuration

### Frontend Integration Setup

The application includes CORS (Cross-Origin Resource Sharing) configuration to allow frontend applications to access the API from different origins.

#### CORS Settings
```python
# In settings.py
CORS_ALLOW_ALL_ORIGINS = True  # For development/public APIs
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_HEADERS = True

# Or for specific origins (production)
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://yourdomain.com",
]
```

#### API Access
- **Quiz API**: `/api/quiz/` - Returns questions without trait scores for public access
- **Stories API**: `/api/stories/` - Returns story list without internal text fields
- **Story Detail API**: `/api/stories/{slug}/` - Returns individual story with file URLs
- **Analysis API**: `/api/analyze/` - Processes personality quiz responses

---

## Deployment

### Render Deployment

The application is configured for deployment on Render with the following setup:

#### Build Command
```bash
pip install --upgrade pip setuptools wheel; pip install -r requirements.txt; cd agape; python manage.py collectstatic --noinput
```

#### Start Command
```bash
cd agape; python manage.py migrate --noinput; python manage.py create_initial_superuser || true; gunicorn agape.wsgi --workers 3 --bind 0.0.0.0:$PORT
```

#### Environment Variables
- `SECRET_KEY`: Django secret key
- `DEBUG`: Set to `False` for production
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts
- `GOOGLE_SERVICE_ACCOUNT_JSON`: Service account credentials as JSON string
- `GCS_BUCKET_NAME`: Google Cloud Storage bucket name

#### Dependencies
```txt
django==5.2.4
djangorestframework==3.16.1
django-cors-headers==4.4.0
django-filter==25.2
gunicorn==21.2.0
psycopg==3.1.12
python-dotenv==1.1.1
whitenoise==6.11.0
requests==2.32.4
django-jazzmin==3.0.1
google-cloud-storage==3.4.0
google-cloud-core==2.4.3
google-auth==2.40.3
google-auth-oauthlib==0.4.6
googleapis-common-protos==1.70.0
google-cloud-texttospeech==2.16.3
pillow==10.4.0
pytest==8.3.3
pytest-django==4.9.0
```

---

## Google Cloud Text-to-Speech Integration

### Cost Analysis
- **Free Tier**: 1 million characters per month
- **Standard Voices**: $4 per 1 million characters after free tier
- **WaveNet Voices**: $16 per 1 million characters
- **Average Story**: ~500 characters = ~2,000 stories free per month

### Voice Configuration
```python
# Voice settings in utils.py
voice = texttospeech.VoiceSelectionParams(
    language_code="en-US",
    name="en-US-Journey-F",  # Female neural voice
    ssml_gender=texttospeech.SsmlVoiceGender.FEMALE,
)

# Audio configuration
audio_config = texttospeech.AudioConfig(
    audio_encoding=texttospeech.AudioEncoding.MP3
)
```

### Error Handling
- API not enabled: Returns error message with enable link
- Quota exceeded: Graceful fallback with error logging
- Network issues: Retry logic with exponential backoff

---

## Testing

### Testing

The Story App includes comprehensive testing capabilities. Test files can be created as needed to validate functionality.

### Running Tests

#### Testing Google Cloud Storage Upload
```python
# Test GCS upload functionality via Django shell
python manage.py shell

# In shell:
from story_app.utils import GoogleCloudStorageUploader
uploader = GoogleCloudStorageUploader()
print(f"✓ GCS Uploader initialized successfully")
print(f"✓ Bucket name: {uploader.bucket_name}")
```

#### Testing Story Creation Workflow
```python
# Test end-to-end story creation via Django shell
python manage.py shell

# In shell:
from story_app.models import Story
from django.core.files.uploadedfile import SimpleUploadedFile

# Create a simple test story
story = Story.objects.create(
    title="Test Story",
    short_summary="A test story for validation",
    text="This is test content for audio generation.",
    featured=True
)

print(f"✓ Story created: {story.title}")
print(f"✓ Story slug: {story.slug}")
print(f"✓ Audio URL: {story.audiofile}")
```

#### Testing API Endpoints
```bash
# Start Django server
python manage.py runserver 8000

# Test API endpoints using curl or browser
curl -X GET "http://localhost:8000/api/stories/"
curl -X GET "http://localhost:8000/api/stories/test-story/"
```

### Manual Testing via Django Admin

#### 1. Create Superuser
```bash
python manage.py createsuperuser
```

#### 2. Access Admin Interface
```
URL: http://localhost:8000/admin/
Login with superuser credentials
```

#### 3. Test Story Creation
1. Navigate to **Stories** → **Add Story**
2. Fill in required fields:
   - Title: "Test Story"
   - Short Summary: "A test story for validation"
   - Text: "Full story content here..."
   - Featured: ✓ (checked)
3. Upload files:
   - Cover Image: Upload an image file
   - Story File: Upload a PDF or text file
   - Audio File: (optional - will be generated if not provided)
4. Save the story
5. Verify:
   - GCS URLs are populated
   - Files are accessible via URLs
   - Audio is generated (if not uploaded)

#### 4. Test Bulk Operations
1. Create multiple stories
2. Select multiple stories in the list view
3. Test bulk actions:
   - "Mark selected stories as featured"
   - "Generate audio for selected stories"

### Django Shell Testing

```python
# Test model creation
python manage.py shell

# In shell:
from story_app.models import Story
from django.core.files.uploadedfile import SimpleUploadedFile

# Create story programmatically
with open('test_samples/sample_cover.svg', 'rb') as f:
    cover = SimpleUploadedFile('cover.svg', f.read(), 'image/svg+xml')

story = Story.objects.create(
    title="Shell Test Story",
    short_summary="Created via Django shell",
    featured=True,
    cover_image_upload=cover
)

print(f"Story created: {story.title}")
print(f"Cover URL: {story.cover_image}")
print(f"Audio URL: {story.audiofile}")
```

---

## Troubleshooting

### Common Issues

#### 1. GCS Authentication Errors
**Error**: `DefaultCredentialsError: Your default credentials were not found`

**Solutions**:
- Verify `GOOGLE_APPLICATION_CREDENTIALS` path in `.env`
- Check service account JSON file exists and is readable
- Validate service account has `Storage Admin` role
- Test authentication: `gcloud auth application-default login`

#### 2. File Upload Failures
**Error**: `400 GET https://storage.googleapis.com/... Cannot get legacy ACL`

**Explanation**: This is a warning, not an error. Occurs when bucket has uniform bucket-level access enabled.

**Solution**: Ignore the warning - files are still uploaded successfully and publicly accessible.

#### 3. Audio Generation Issues
**Error**: `pyttsx3` related errors

**Common Causes**:
- Missing TTS engine on system
- Insufficient permissions for audio generation
- Corrupted temporary files

**Solutions**:
```bash
# Windows: Install/reinstall TTS engine
pip install --upgrade pyttsx3

# Linux: Install espeak
sudo apt-get install espeak

# macOS: Use built-in TTS
# (usually works out of the box)
```

#### 4. Large File Upload Issues
**Error**: File size limits exceeded

**Solutions**:
- Increase Django file upload limits in settings:
```python
FILE_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50MB
```
- For very large files, consider direct GCS upload from frontend

#### 5. Slug Generation Conflicts
**Error**: Duplicate slug errors

**Explanation**: Multiple stories with similar titles create slug conflicts.

**Solution**: The model automatically handles this by appending numbers (e.g., "story-1", "story-2").

### Performance Considerations

#### 1. File Upload Performance
- Large files are processed synchronously during model save
- Consider implementing background tasks for large files:
```python
# Using Celery (example)
@celery.task
def process_story_files(story_id):
    story = Story.objects.get(id=story_id)
    story._handle_file_uploads()
    story.save()
```

#### 2. API Performance
- List view excludes file URLs for better performance
- Pagination limits response size
- Consider adding caching for frequently accessed stories:
```python
from django.core.cache import cache

# In view
def get_queryset(self):
    cache_key = f"featured_stories_{self.request.GET.get('page', 1)}"
    queryset = cache.get(cache_key)
    if not queryset:
        queryset = Story.objects.filter(featured=True)
        cache.set(cache_key, queryset, 300)  # 5 minutes
    return queryset
```

#### 3. Storage Optimization
- Consider image compression before upload
- Implement different image sizes for thumbnails
- Use CDN for better global performance

---

## Security Considerations

### 1. File Upload Security
- Validate file types and sizes
- Scan uploaded files for malware
- Use secure temporary directories
- Implement virus scanning for production

### 2. GCS Security
- Use service accounts with minimal required permissions
- Enable uniform bucket-level access
- Regularly rotate service account keys
- Monitor GCS access logs

### 3. API Security
- Implement rate limiting for API endpoints
- Add authentication for sensitive operations
- Validate and sanitize input data
- Use HTTPS in production

### 4. Content Security
- Implement content moderation for uploaded stories
- Add profanity filters for story content
- Validate audio content if user-uploaded
- Consider DMCA compliance for story content

---

## Future Enhancements

### Planned Features
1. **User Authentication**: Add user accounts and story ownership
2. **Categories & Tags**: Organize stories by categories and tags
3. **Comments System**: Allow readers to comment on stories
4. **Rating System**: Let users rate and review stories
5. **Story Collections**: Group related stories into collections
6. **Advanced Search**: Full-text search with filters
7. **Analytics**: Track story views and engagement
8. **Multi-language Support**: Internationalization for content
9. **Story Recommendations**: AI-powered story suggestions
10. **Social Features**: Share stories on social media

### Technical Improvements
1. **Background Processing**: Move file uploads to background tasks
2. **Caching Layer**: Implement Redis caching for better performance
3. **CDN Integration**: Add CloudFlare or similar CDN
4. **Image Processing**: Automatic image optimization and resizing
5. **Advanced TTS**: Integration with Google Text-to-Speech API
6. **Search Engine**: Elasticsearch integration for advanced search
7. **Monitoring**: Add comprehensive logging and monitoring
8. **Testing**: Comprehensive test suite with coverage reporting
9. **API Versioning**: Support multiple API versions
10. **GraphQL API**: Alternative to REST API for better flexibility

---

## Conclusion

The Story App provides a comprehensive solution for managing digital stories with multimedia content. Its modular architecture, robust file handling, and RESTful API make it suitable for various applications from simple story collections to complex content management systems.

The app's key strengths include:
- **Automated file management** with Google Cloud Storage integration
- **Intelligent audio generation** from story text
- **Rich admin interface** for content creators
- **Clean REST API** for frontend integration
- **Extensible architecture** for future enhancements

With proper configuration and deployment, the Story App can serve as the foundation for a professional storytelling platform.

---

*Documentation Version: 1.0*  
*Last Updated: October 8, 2025*  
*Generated for: Story App v1.0*