from django.db import models
from django.utils.text import slugify
from django.urls import reverse


class Story(models.Model):
    title = models.CharField(max_length=200)
    featured = models.BooleanField(default=False)
    short_summary = models.TextField()
    # New free-form text field whose content will be converted to audio
    text = models.TextField(blank=True, null=True, help_text="Text content to be converted to audio")
    
    # File upload fields (temporary, for admin interface)
    cover_image_upload = models.ImageField(upload_to='temp/', blank=True, null=True, help_text="Upload cover image")
    story_file_upload = models.FileField(upload_to='temp/', blank=True, null=True, help_text="Upload story file (PDF/ePub)")
    audio_file_upload = models.FileField(upload_to='temp/', blank=True, null=True, help_text="Upload audio file (optional)")
    
    # URLs to files stored in GCS (populated automatically after upload)
    cover_image = models.URLField(max_length=500, blank=True, null=True, help_text="URL to Google Cloud Storage")
    file = models.URLField(max_length=500, blank=True, null=True, help_text="URL to Google Cloud Storage (PDF/ePub)")
    audiofile = models.URLField(max_length=500, blank=True, null=True, help_text="URL to Google Cloud Storage audio file")
    
    slug = models.SlugField(unique=True, max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Story'
        verbose_name_plural = 'Stories'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # Generate slug if not provided
        if not self.slug:
            self.slug = slugify(self.title)
            # Ensure uniqueness
            counter = 1
            original_slug = self.slug
            while Story.objects.filter(slug=self.slug).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        
        # Handle file uploads to GCS
        self._handle_file_uploads()
        
        super().save(*args, **kwargs)
        
        # Clean up temporary files after saving
        self._cleanup_temp_files()
    
    def _handle_file_uploads(self):
        """Upload files to Google Cloud Storage and update URL fields"""
        from .utils import GoogleCloudStorageUploader, TextToSpeechGenerator
        
        try:
            uploader = GoogleCloudStorageUploader()
            
            # Upload cover image
            if self.cover_image_upload:
                self.cover_image = uploader.upload_cover_image(self.cover_image_upload)
            
            # Upload story file
            if self.story_file_upload:
                self.file = uploader.upload_story_file(self.story_file_upload)
            
            # Upload audio file or generate from `text` (preferred) or fallback to short_summary
            if self.audio_file_upload:
                self.audiofile = uploader.upload_audio_file(self.audio_file_upload)
            else:
                # Prefer `text` field for audio generation; fall back to `short_summary` if `text` is empty
                source_text = self.text if self.text else self.short_summary
                if source_text and not self.audiofile:
                    try:
                        tts_generator = TextToSpeechGenerator()
                        self.audiofile = tts_generator.generate_story_audio(source_text, self.title)
                    except Exception as e:
                        pass  # Error already logged by TTS generator
                    
        except Exception as e:
            pass  # Error already logged by uploader
    
    def _cleanup_temp_files(self):
        """Clean up temporary uploaded files"""
        import os
        
        for field_name in ['cover_image_upload', 'story_file_upload', 'audio_file_upload']:
            field = getattr(self, field_name)
            if field and hasattr(field, 'path'):
                try:
                    if os.path.exists(field.path):
                        os.remove(field.path)
                    # Clear the field
                    setattr(self, field_name, None)
                except Exception:
                    pass

    def get_absolute_url(self):
        return reverse('story-detail', kwargs={'slug': self.slug})
