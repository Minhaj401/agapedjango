from django.contrib import admin
from django.utils.html import format_html
from .models import Story
from .utils import TextToSpeechGenerator


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    """Admin interface for Story model with enhanced functionality"""
    list_display = ['title', 'featured', 'slug', 'has_cover_image', 'has_file', 'has_audio', 'created_at']
    list_filter = ['featured', 'created_at', 'updated_at']
    search_fields = ['title', 'short_summary', 'text', 'slug']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['created_at', 'updated_at', 'cover_image', 'file', 'audiofile', 'view_cover_image', 'view_file_link', 'view_audio_link']
    list_editable = ['featured']
    list_per_page = 20
    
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
    
    def has_cover_image(self, obj):
        """Show if story has cover image"""
        return bool(obj.cover_image)
    has_cover_image.boolean = True
    has_cover_image.short_description = 'Cover'
    
    def has_file(self, obj):
        """Show if story has file"""
        return bool(obj.file)
    has_file.boolean = True
    has_file.short_description = 'File'
    
    def has_audio(self, obj):
        """Show if story has audio"""
        return bool(obj.audiofile)
    has_audio.boolean = True
    has_audio.short_description = 'Audio'
    
    def view_cover_image(self, obj):
        """Display cover image preview"""
        if obj.cover_image:
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" width="100" height="100" style="object-fit: cover;" /></a>',
                obj.cover_image,
                obj.cover_image
            )
        return "No cover image"
    view_cover_image.short_description = 'Cover Preview'
    
    def view_file_link(self, obj):
        """Display file download link"""
        if obj.file:
            return format_html(
                '<a href="{}" target="_blank">Download File</a>',
                obj.file
            )
        return "No file"
    view_file_link.short_description = 'File Link'
    
    def view_audio_link(self, obj):
        """Display audio player"""
        if obj.audiofile:
            return format_html(
                '<audio controls><source src="{}" type="audio/wav">Your browser does not support the audio element.</audio><br><a href="{}" target="_blank">Direct Link</a>',
                obj.audiofile,
                obj.audiofile
            )
        return "No audio"
    view_audio_link.short_description = 'Audio Player'
    
    def get_queryset(self, request):
        """Optimize queryset"""
        return super().get_queryset(request).select_related()
    
    actions = ['make_featured', 'make_not_featured', 'generate_audio_for_selected']
    
    def make_featured(self, request, queryset):
        """Mark selected stories as featured"""
        updated = queryset.update(featured=True)
        self.message_user(request, f'{updated} stories were marked as featured.')
    make_featured.short_description = "Mark selected stories as featured"
    
    def make_not_featured(self, request, queryset):
        """Mark selected stories as not featured"""
        updated = queryset.update(featured=False)
        self.message_user(request, f'{updated} stories were marked as not featured.')
    make_not_featured.short_description = "Remove featured status from selected stories"
    
    def generate_audio_for_selected(self, request, queryset):
        """Generate audio for selected stories that don't have audio"""
        success_count = 0
        error_count = 0
        
        for story in queryset:
            # Prefer full text over short summary for audio generation
            source_text = story.text if story.text else story.short_summary
            if not story.audiofile and source_text:
                try:
                    tts_generator = TextToSpeechGenerator()
                    story.audiofile = tts_generator.generate_story_audio(source_text, story.title)
                    story.save()
                    success_count += 1
                except Exception as e:
                    error_count += 1
                    self.message_user(request, f'Error generating audio for "{story.title}": {e}', level='ERROR')
        
        if success_count > 0:
            self.message_user(request, f'Successfully generated audio for {success_count} stories.')
        if error_count > 0:
            self.message_user(request, f'Failed to generate audio for {error_count} stories.', level='WARNING')
    
    generate_audio_for_selected.short_description = "Generate audio for selected stories"
