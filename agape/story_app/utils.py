import os
import tempfile
import uuid
import json
import base64
import logging
import time
from typing import Optional
from django.conf import settings
from google.cloud import storage
from google.cloud import texttospeech
from google.oauth2 import service_account
from django.core.files.uploadedfile import InMemoryUploadedFile, TemporaryUploadedFile

# Configure logging
logger = logging.getLogger(__name__)


class GoogleCloudStorageUploader:
    """Handle file uploads to Google Cloud Storage"""
    
    def __init__(self):
        logger.info("Initializing GoogleCloudStorageUploader")
        self.bucket_name = getattr(settings, 'GCS_BUCKET_NAME', 'your-stories-bucket')
        logger.info(f"GCS Bucket name: {self.bucket_name}")
        self.client = self._get_storage_client()
        self.bucket = self.client.bucket(self.bucket_name)
        logger.info("GoogleCloudStorageUploader initialized successfully")
    
    def _get_storage_client(self):
        """Initialize Google Cloud Storage client with proper credentials"""
        logger.info("Attempting to initialize Google Cloud Storage client")
        
        # Method 1: Use service account file path from environment
        credentials_path = getattr(settings, 'GOOGLE_APPLICATION_CREDENTIALS', None)
        if credentials_path and os.path.exists(credentials_path):
            logger.info(f"Using service account file from path: {credentials_path}")
            return storage.Client.from_service_account_json(credentials_path)
        
        # Method 2: Use service account JSON content from environment
        service_account_json = getattr(settings, 'GOOGLE_SERVICE_ACCOUNT_JSON', None)
        if service_account_json:
            logger.info("Using service account JSON from environment variable")
            try:
                # Decode base64 if it's encoded
                if service_account_json.startswith('ey'):  # Base64 encoded JSON starts with 'ey'
                    logger.info("Detected base64 encoded service account JSON, decoding...")
                    service_account_json = base64.b64decode(service_account_json).decode('utf-8')
                
                # Parse JSON and create credentials
                service_account_info = json.loads(service_account_json)
                logger.info(f"Service account project: {service_account_info.get('project_id', 'Unknown')}")
                logger.info(f"Service account email: {service_account_info.get('client_email', 'Unknown')}")
                credentials = service_account.Credentials.from_service_account_info(service_account_info)
                logger.info("Storage client created successfully with service account credentials")
                return storage.Client(credentials=credentials)
            except Exception as e:
                logger.error(f"Error parsing service account JSON: {e}", exc_info=True)
                print(f"Error parsing service account JSON: {e}")
        
        # Method 3: Use default credentials (if running on GCP or with gcloud auth)
        logger.info("Attempting to use default credentials")
        try:
            client = storage.Client()
            logger.info("Storage client created successfully with default credentials")
            return client
        except Exception as e:
            logger.error(f"Failed to initialize Google Cloud Storage client: {e}", exc_info=True)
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
        logger.info(f"Starting file upload to folder: {folder}")
        
        if not filename:
            # Generate unique filename with original extension
            original_name = getattr(file, 'name', 'file')
            extension = os.path.splitext(original_name)[1]
            filename = f"{uuid.uuid4()}{extension}"
            logger.info(f"Generated filename: {filename}")
        else:
            logger.info(f"Using provided filename: {filename}")
        
        # Ensure folder ends with /
        if not folder.endswith('/'):
            folder += '/'
            
        blob_name = f"{folder}{filename}"
        logger.info(f"Full blob path: {blob_name}")
        blob = self.bucket.blob(blob_name)
        
        # Upload the file
        try:
            if isinstance(file, (InMemoryUploadedFile, TemporaryUploadedFile)):
                logger.info(f"Uploading Django uploaded file (type: {type(file).__name__})")
                file.seek(0)  # Reset file pointer
                blob.upload_from_file(file)
            else:
                # For file paths or file-like objects
                logger.info(f"Uploading file-like object (type: {type(file).__name__})")
                blob.upload_from_file(file)
            
            logger.info(f"File uploaded successfully to: {blob_name}")
        except Exception as e:
            logger.error(f"Failed to upload file to {blob_name}: {e}", exc_info=True)
            raise
        
        # For uniform bucket-level access, files are public by default if bucket is configured properly
        # Try to make public, but don't fail if uniform bucket-level access is enabled
        try:
            blob.make_public()
            logger.info(f"File made public: {blob_name}")
        except Exception as e:
            logger.warning(f"Could not set legacy ACL (uniform bucket-level access may be enabled): {e}")
            print(f"Note: Could not set legacy ACL (uniform bucket-level access may be enabled): {e}")
        
        public_url = blob.public_url
        logger.info(f"File available at: {public_url}")
        return public_url
    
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
    """Generate audio from text using Google Cloud Text-to-Speech API"""
    
    def __init__(self):
        logger.info("Initializing TextToSpeechGenerator")
        self.client = self._get_tts_client()
        logger.info("TTS client initialized, configuring voice and audio settings")
        self.voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name="en-US-Standard-F",  # Standard Female voice (faster, more reliable)
            ssml_gender=texttospeech.SsmlVoiceGender.FEMALE,
        )
        logger.info("Voice configured: en-US-Standard-F (Female)")
        self.audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.0,  # Normal speed
            pitch=0.0,  # Normal pitch
        )
        logger.info("Audio config set: MP3 format, normal speed and pitch")
        logger.info("TextToSpeechGenerator initialized successfully")
    
    def _get_tts_client(self):
        """Initialize Google Cloud Text-to-Speech client with proper credentials"""
        logger.info("Attempting to initialize Google Cloud Text-to-Speech client")
        
        # Use service account JSON content from environment
        service_account_json = getattr(settings, 'GOOGLE_SERVICE_ACCOUNT_JSON', None)
        if service_account_json:
            logger.info("Using service account JSON from environment variable for TTS")
            try:
                # Decode base64 if it's encoded
                if service_account_json.startswith('ey'):
                    logger.info("Detected base64 encoded service account JSON for TTS, decoding...")
                    service_account_json = base64.b64decode(service_account_json).decode('utf-8')
                
                # Parse JSON and create credentials
                service_account_info = json.loads(service_account_json)
                logger.info(f"TTS Service account project: {service_account_info.get('project_id', 'Unknown')}")
                logger.info(f"TTS Service account email: {service_account_info.get('client_email', 'Unknown')}")
                credentials = service_account.Credentials.from_service_account_info(service_account_info)
                logger.info("TTS client created successfully with service account credentials")
                return texttospeech.TextToSpeechClient(credentials=credentials)
            except Exception as e:
                logger.error(f"Error creating TTS client with service account: {e}", exc_info=True)
                print(f"Error creating TTS client with service account: {e}")
        
        # Fallback to default credentials
        logger.info("Attempting to use default credentials for TTS")
        try:
            client = texttospeech.TextToSpeechClient()
            logger.info("TTS client created successfully with default credentials")
            return client
        except Exception as e:
            logger.error(f"Failed to initialize Google TTS client: {e}", exc_info=True)
            raise ValueError(f"Unable to initialize Google TTS client: {e}")
    
    def generate_audio_from_text(self, text: str, filename: Optional[str] = None) -> str:
        """
        Generate audio file from text using Google TTS and upload to GCS
        
        Args:
            text: Text to convert to speech
            filename: Optional filename for the audio file
            
        Returns:
            Public URL of the uploaded audio file on GCS
        """
        logger.info(f"Starting audio generation. Text length: {len(text)} characters")
        
        if not filename:
            filename = f"audio_{uuid.uuid4().hex}.mp3"
            logger.info(f"Generated audio filename: {filename}")
        elif not filename.endswith('.mp3'):
            filename = filename.rsplit('.', 1)[0] + '.mp3'
            logger.info(f"Adjusted filename to MP3: {filename}")
        
        try:
            # Set the text input to be synthesized
            logger.info("Creating synthesis input from text")
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Perform the text-to-speech request with retry logic
            logger.info("Calling Google Cloud TTS API...")
            logger.info(f"Voice: {self.voice.name}, Language: {self.voice.language_code}")
            
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    logger.info(f"TTS API attempt {attempt + 1}/{max_retries}")
                    response = self.client.synthesize_speech(
                        input=synthesis_input,
                        voice=self.voice,
                        audio_config=self.audio_config,
                        timeout=90.0
                    )
                    logger.info(f"TTS API call successful. Audio content size: {len(response.audio_content)} bytes")
                    break
                except Exception as e:
                    if attempt < max_retries - 1:
                        wait_time = 2 ** attempt
                        logger.warning(f"TTS API attempt {attempt + 1} failed: {e}. Retrying in {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        logger.error(f"All TTS API attempts failed: {e}")
                        raise
            
            # Create temporary file for audio
            logger.info("Creating temporary file for audio content")
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
                temp_file.write(response.audio_content)
                temp_path = temp_file.name
            logger.info(f"Temporary audio file created: {temp_path}")
            
            try:
                # Upload to Google Cloud Storage
                logger.info("Uploading audio file to Google Cloud Storage")
                uploader = GoogleCloudStorageUploader()
                with open(temp_path, 'rb') as audio_file:
                    public_url = uploader.upload_audio_file(audio_file, filename)
                
                logger.info(f"Audio file uploaded successfully: {public_url}")
                return public_url
                
            finally:
                # Clean up temporary file
                if os.path.exists(temp_path):
                    logger.info(f"Cleaning up temporary file: {temp_path}")
                    os.unlink(temp_path)
                    logger.info("Temporary file deleted")
                    
        except Exception as e:
            logger.error(f"Failed to generate audio: {e}", exc_info=True)
            raise RuntimeError(f"Failed to generate audio: {e}")
    
    def generate_story_audio(self, story_summary: str, story_title: str) -> str:
        """
        Generate audio for a story's summary
        
        Args:
            story_summary: The story's short summary text
            story_title: The story title (used for filename)
            
        Returns:
            Public URL of the uploaded audio file
        """
        logger.info(f"Generating audio for story: {story_title}")
        logger.info(f"Summary length: {len(story_summary)} characters")
        
        # Create filename based on story title
        safe_title = "".join(c for c in story_title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_').lower()
        filename = f"{safe_title}_audio.mp3"
        logger.info(f"Generated safe filename: {filename}")
        
        result = self.generate_audio_from_text(story_summary, filename)
        logger.info(f"Story audio generation complete for: {story_title}")
        return result


# Utility functions for easy access
def upload_to_gcs(file, folder: str, filename: Optional[str] = None) -> str:
    """Convenience function to upload file to GCS"""
    logger.info(f"upload_to_gcs called: folder={folder}, filename={filename}")
    uploader = GoogleCloudStorageUploader()
    return uploader.upload_file(file, folder, filename)


def generate_audio_from_summary(summary: str, title: str) -> str:
    """Convenience function to generate audio from story summary"""
    logger.info(f"generate_audio_from_summary called for story: {title}")
    logger.info(f"Summary preview: {summary[:100]}..." if len(summary) > 100 else f"Summary: {summary}")
    tts_generator = TextToSpeechGenerator()
    result = tts_generator.generate_story_audio(summary, title)
    logger.info(f"Audio generation completed for: {title}")
    return result