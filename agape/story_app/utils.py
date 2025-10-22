import os
import tempfile
import uuid
import json
import base64
import time
import random
import logging
from typing import Optional, List
from django.conf import settings
from google.cloud import storage
from google.cloud import texttospeech
from google.oauth2 import service_account
from django.core.files.uploadedfile import InMemoryUploadedFile, TemporaryUploadedFile

# Silence noisy gRPC logs
os.environ.setdefault("GRPC_VERBOSITY", "ERROR")
os.environ.setdefault("GRPC_TRACE", "")

logger = logging.getLogger(__name__)


def _split_text_into_chunks(text: str, max_chars: int = 4500) -> List[str]:
    """
    Split text into chunks <= max_chars trying to break on sentence boundaries.
    Google TTS has a 5000 character limit per request.
    """
    import re
    
    if len(text) <= max_chars:
        return [text]
    
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    chunks = []
    current = ""
    
    for sentence in sentences:
        if len(current) + len(sentence) + 1 <= max_chars:
            current = (current + " " + sentence).strip()
        else:
            if current:
                chunks.append(current)
            if len(sentence) <= max_chars:
                current = sentence
            else:
                # Sentence longer than max_chars -> split by words
                words = sentence.split()
                temp_chunk = ""
                for word in words:
                    if len(temp_chunk) + len(word) + 1 <= max_chars:
                        temp_chunk = (temp_chunk + " " + word).strip()
                    else:
                        if temp_chunk:
                            chunks.append(temp_chunk)
                        temp_chunk = word
                if temp_chunk:
                    current = temp_chunk
                else:
                    current = ""
    
    if current:
        chunks.append(current)
    
    return chunks


def _synthesize_with_retry(client, synthesis_input, voice, audio_config,
                           max_retries: int = 5, base_backoff: float = 1.0,
                           max_backoff: float = 32.0):
    """
    Call Google TTS synthesize_speech with exponential backoff retry.
    """
    attempt = 0
    last_exception = None
    
    while attempt < max_retries:
        try:
            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            return response
        except Exception as exc:
            last_exception = exc
            attempt += 1
            
            if attempt >= max_retries:
                logger.error(f"TTS synthesis failed after {max_retries} attempts: {exc}")
                raise
            
            # Exponential backoff with jitter
            sleep_time = min(max_backoff, base_backoff * (2 ** (attempt - 1)))
            jitter = random.uniform(0.5, 1.5)
            sleep_time = sleep_time * jitter
            
            logger.warning(
                f"TTS attempt {attempt}/{max_retries} failed: {exc}. "
                f"Retrying in {sleep_time:.2f}s..."
            )
            time.sleep(sleep_time)
    
    raise last_exception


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
    """Generate audio from text using Google Cloud Text-to-Speech API"""
    
    def __init__(self):
        self.client = self._get_tts_client()
        self.voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name="en-US-Journey-F",  # Female voice
            ssml_gender=texttospeech.SsmlVoiceGender.FEMALE,
        )
        self.audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.0,  # Normal speed
            pitch=0.0,  # Normal pitch
        )
    
    def _get_tts_client(self):
        """Initialize Google Cloud Text-to-Speech client with proper credentials"""
        # Use service account JSON content from environment
        service_account_json = getattr(settings, 'GOOGLE_SERVICE_ACCOUNT_JSON', None)
        if service_account_json:
            try:
                # Decode base64 if it's encoded
                if service_account_json.startswith('ey'):
                    service_account_json = base64.b64decode(service_account_json).decode('utf-8')
                
                # Parse JSON and create credentials
                service_account_info = json.loads(service_account_json)
                credentials = service_account.Credentials.from_service_account_info(service_account_info)
                return texttospeech.TextToSpeechClient(credentials=credentials)
            except Exception as e:
                print(f"Error creating TTS client with service account: {e}")
        
        # Fallback to default credentials
        try:
            return texttospeech.TextToSpeechClient()
        except Exception as e:
            raise ValueError(f"Unable to initialize Google TTS client: {e}")
    
    def generate_audio_from_text(self, text: str, filename: Optional[str] = None) -> str:
        """
        Generate audio file from text using Google TTS and upload to GCS
        Supports long text by chunking into smaller segments.
        
        Args:
            text: Text to convert to speech
            filename: Optional filename for the audio file
            
        Returns:
            Public URL of the uploaded audio file on GCS
        """
        if not filename:
            filename = f"audio_{uuid.uuid4().hex}.mp3"
        elif not filename.endswith('.mp3'):
            filename = filename.rsplit('.', 1)[0] + '.mp3'
        
        try:
            # Check if text needs chunking (Google TTS limit is 5000 chars)
            if len(text) > 4500:
                logger.info(f"Text is {len(text)} chars, splitting into chunks for TTS generation")
                return self._generate_chunked_audio(text, filename)
            else:
                return self._generate_single_audio(text, filename)
                
        except Exception as e:
            logger.exception(f"Failed to generate audio: {e}")
            raise RuntimeError(f"Failed to generate audio: {e}")
    
    def _generate_single_audio(self, text: str, filename: str) -> str:
        """Generate audio for text that fits in one TTS request."""
        try:
            # Set the text input to be synthesized
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Perform the text-to-speech request with retry
            response = _synthesize_with_retry(
                self.client,
                synthesis_input,
                self.voice,
                self.audio_config
            )
            
            # Create temporary file for audio
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
                temp_file.write(response.audio_content)
                temp_path = temp_file.name
            
            try:
                # Upload to Google Cloud Storage
                uploader = GoogleCloudStorageUploader()
                with open(temp_path, 'rb') as audio_file:
                    public_url = uploader.upload_audio_file(audio_file, filename)
                
                logger.info(f"Audio generated successfully: {filename}")
                return public_url
                
            finally:
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
        except Exception as e:
            raise RuntimeError(f"Failed to generate single audio: {e}")
    
    def _generate_chunked_audio(self, text: str, filename: str) -> str:
        """Generate audio for long text by splitting into chunks."""
        chunks = _split_text_into_chunks(text, max_chars=4500)
        logger.info(f"Split text into {len(chunks)} chunks for TTS generation")
        
        # Generate audio for each chunk
        segment_files = []
        try:
            for idx, chunk in enumerate(chunks, start=1):
                logger.info(f"Generating TTS for chunk {idx}/{len(chunks)} ({len(chunk)} chars)...")
                
                synthesis_input = texttospeech.SynthesisInput(text=chunk)
                
                # Generate with retry
                response = _synthesize_with_retry(
                    self.client,
                    synthesis_input,
                    self.voice,
                    self.audio_config
                )
                
                # Save segment to temporary file
                segment_file = tempfile.NamedTemporaryFile(delete=False, suffix=f'_segment_{idx}.mp3')
                segment_file.write(response.audio_content)
                segment_file.close()
                segment_files.append(segment_file.name)
                
                logger.info(f"Generated segment {idx}/{len(chunks)}: {len(response.audio_content)} bytes")
            
            # Combine segments
            combined_path = self._combine_audio_segments(segment_files)
            
            try:
                # Upload to Google Cloud Storage
                uploader = GoogleCloudStorageUploader()
                with open(combined_path, 'rb') as audio_file:
                    public_url = uploader.upload_audio_file(audio_file, filename)
                
                logger.info(f"Chunked audio uploaded successfully: {filename}")
                return public_url
                
            finally:
                # Clean up combined file
                if os.path.exists(combined_path):
                    os.unlink(combined_path)
                    
        finally:
            # Clean up segment files
            for segment_file in segment_files:
                try:
                    if os.path.exists(segment_file):
                        os.unlink(segment_file)
                except Exception as e:
                    logger.warning(f"Could not delete temp file {segment_file}: {e}")
    
    def _combine_audio_segments(self, segment_files: List[str]) -> str:
        """Combine multiple MP3 files into one."""
        try:
            # Try using pydub for proper MP3 concatenation
            from pydub import AudioSegment
            
            logger.info(f"Combining {len(segment_files)} audio segments using pydub...")
            combined = AudioSegment.empty()
            
            for segment_file in segment_files:
                audio = AudioSegment.from_mp3(segment_file)
                combined += audio
            
            # Export combined audio
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            combined.export(temp_file.name, format="mp3")
            temp_file.close()
            
            logger.info(f"Successfully combined audio segments using pydub")
            return temp_file.name
            
        except ImportError:
            # Fallback: naive byte concatenation (works for most MP3s)
            logger.warning("pydub not available, using fallback concatenation method")
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            
            for segment_file in segment_files:
                with open(segment_file, 'rb') as f:
                    temp_file.write(f.read())
            
            temp_file.close()
            logger.info(f"Combined {len(segment_files)} segments using byte concatenation")
            return temp_file.name
    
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
        filename = f"{safe_title}_audio.mp3"
        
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