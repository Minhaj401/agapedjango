import os
import tempfile
import uuid
import json
import base64
from typing import Optional
from django.conf import settings
from google.cloud import storage
from google.oauth2 import service_account
import pyttsx3
from django.core.files.uploadedfile import InMemoryUploadedFile, TemporaryUploadedFile


class GoogleCloudStorageUploader:
    """Handle file uploads to Google Cloud Storage"""
    
    def __init__(self):
        self.bucket_name = getattr(settings, 'GCS_BUCKET_NAME', 'your-stories-bucket')
        self.client = self._get_storage_client()
        self.bucket = self.client.bucket(self.bucket_name)
    
    def _get_storage_client(self):
        """Initialize Google Cloud Storage client with proper credentials"""
        # Method 1: Use service account file path from environment
        credentials_path = getattr(settings, 'GOOGLE_APPLICATION_CREDENTIALS', None)
        if credentials_path and os.path.exists(credentials_path):
            return storage.Client.from_service_account_json(credentials_path)
        
        # Method 2: Use service account JSON content from environment
        service_account_json = getattr(settings, 'GOOGLE_SERVICE_ACCOUNT_JSON', None)
        if service_account_json:
            try:
                # Decode base64 if it's encoded
                if service_account_json.startswith('ey'):  # Base64 encoded JSON starts with 'ey'
                    service_account_json = base64.b64decode(service_account_json).decode('utf-8')
                
                # Parse JSON and create credentials
                service_account_info = json.loads(service_account_json)
                credentials = service_account.Credentials.from_service_account_info(service_account_info)
                return storage.Client(credentials=credentials)
            except Exception as e:
                print(f"Error parsing service account JSON: {e}")
        
        # Method 3: Use default credentials (if running on GCP or with gcloud auth)
        try:
            return storage.Client()
        except Exception as e:
            raise ValueError(
                f"Unable to initialize Google Cloud Storage client. "
                f"Please check your credentials configuration. Error: {e}"
            )
    
    def upload_file(self, file, folder: str, filename: Optional[str] = None) -> str:
        """
        Upload a file to Google Cloud Storage
        
        Args:
            file: File object to upload
            folder: Folder within the bucket (covers/, files/, audio/)
            filename: Optional custom filename, otherwise generates UUID
            
        Returns:
            Public URL of the uploaded file
        """
        if not filename:
            # Generate unique filename with original extension
            original_name = getattr(file, 'name', 'file')
            extension = os.path.splitext(original_name)[1]
            filename = f"{uuid.uuid4()}{extension}"
        
        # Ensure folder ends with /
        if not folder.endswith('/'):
            folder += '/'
            
        blob_name = f"{folder}{filename}"
        blob = self.bucket.blob(blob_name)
        
        # Upload the file
        if isinstance(file, (InMemoryUploadedFile, TemporaryUploadedFile)):
            file.seek(0)  # Reset file pointer
            blob.upload_from_file(file)
        else:
            # For file paths or file-like objects
            blob.upload_from_file(file)
        
        # For uniform bucket-level access, files are public by default if bucket is configured properly
        # Try to make public, but don't fail if uniform bucket-level access is enabled
        try:
            blob.make_public()
        except Exception as e:
            print(f"Note: Could not set legacy ACL (uniform bucket-level access may be enabled): {e}")
        
        return blob.public_url
    
    def upload_cover_image(self, image_file) -> str:
        """Upload cover image to covers/ folder"""
        return self.upload_file(image_file, 'covers')
    
    def upload_story_file(self, story_file) -> str:
        """Upload story file (PDF/ePub) to files/ folder"""
        return self.upload_file(story_file, 'files')
    
    def upload_audio_file(self, audio_file, filename: Optional[str] = None) -> str:
        """Upload audio file to audio/ folder"""
        return self.upload_file(audio_file, 'audio', filename)


class TextToSpeechGenerator:
    """Generate audio from text using local pyttsx3 library"""
    
    def __init__(self):
        self.engine = pyttsx3.init()
        self._configure_engine()
    
    def _configure_engine(self):
        """Configure TTS engine with preferred settings"""
        # Set speech rate (words per minute) from settings
        tts_rate = getattr(settings, 'TTS_VOICE_RATE', 150)
        self.engine.setProperty('rate', tts_rate)
        
        # Set volume (0.0 to 1.0) from settings
        tts_volume = getattr(settings, 'TTS_VOICE_VOLUME', 0.9)
        self.engine.setProperty('volume', tts_volume)
        
        # Try to set a better voice if available
        voices = self.engine.getProperty('voices')
        if voices:
            # Prefer female voice if available, otherwise use first voice
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
            else:
                self.engine.setProperty('voice', voices[0].id)
    
    def generate_audio_from_text(self, text: str, filename: Optional[str] = None) -> str:
        """
        Generate audio file from text and upload to GCS
        
        Args:
            text: Text to convert to speech
            filename: Optional filename for the audio file
            
        Returns:
            Public URL of the uploaded audio file on GCS
        """
        if not filename:
            filename = f"audio_{uuid.uuid4().hex}.wav"
        elif not filename.endswith('.wav'):
            filename += '.wav'
        
        # Create temporary file for audio
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            temp_path = temp_file.name
        
        try:
            # Generate audio file
            self.engine.save_to_file(text, temp_path)
            self.engine.runAndWait()
            
            # Upload to Google Cloud Storage
            uploader = GoogleCloudStorageUploader()
            with open(temp_path, 'rb') as audio_file:
                public_url = uploader.upload_audio_file(audio_file, filename)
            
            return public_url
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def generate_story_audio(self, story_summary: str, story_title: str) -> str:
        """
        Generate audio for a story's summary
        
        Args:
            story_summary: The story's short summary text
            story_title: The story title (used for filename)
            
        Returns:
            Public URL of the uploaded audio file
        """
        # Create filename based on story title
        safe_title = "".join(c for c in story_title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_').lower()
        filename = f"{safe_title}_audio.wav"
        
        return self.generate_audio_from_text(story_summary, filename)


# Utility functions for easy access
def upload_to_gcs(file, folder: str, filename: Optional[str] = None) -> str:
    """Convenience function to upload file to GCS"""
    uploader = GoogleCloudStorageUploader()
    return uploader.upload_file(file, folder, filename)


def generate_audio_from_summary(summary: str, title: str) -> str:
    """Convenience function to generate audio from story summary"""
    tts_generator = TextToSpeechGenerator()
    return tts_generator.generate_story_audio(summary, title)