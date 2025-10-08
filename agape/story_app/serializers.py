from rest_framework import serializers
from django.urls import reverse
from .models import Story


class BaseStorySerializer(serializers.ModelSerializer):
    """Base serializer with common functionality"""
    detail_url = serializers.SerializerMethodField()
    
    def get_detail_url(self, obj):
        """Generate the detail URL with slug"""
        request = self.context.get('request')
        # Try both namespaced and non-namespaced URL names
        for name in ('story-detail', 'story_app:story-detail'):
            try:
                if request:
                    return request.build_absolute_uri(reverse(name, kwargs={'slug': obj.slug}))
                return reverse(name, kwargs={'slug': obj.slug})
            except Exception:
                continue
        # Fallback: construct the path manually
        if request:
            return request.build_absolute_uri(f"/api/stories/{obj.slug}/")
        return f"/api/stories/{obj.slug}/"


class StoryListSerializer(BaseStorySerializer):
    """Lightweight serializer for story list view"""
    
    class Meta:
        model = Story
        fields = [
            'id', 'title', 'short_summary', 'cover_image', 
            'slug', 'detail_url', 'created_at'
        ]


class StoryDetailSerializer(BaseStorySerializer):
    """Detailed serializer for single story view"""
    
    class Meta:
        model = Story
        fields = [
            'id', 'title', 'text', 'cover_image', 'slug',
            'file', 'audiofile', 'detail_url', 'created_at', 'updated_at'
        ]