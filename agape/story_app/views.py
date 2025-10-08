from rest_framework import generics, filters
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from .models import Story
from .serializers import StoryListSerializer, StoryDetailSerializer


class StoryPagination(PageNumberPagination):
    """Custom pagination for Story list view"""
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class StoryListView(generics.ListAPIView):
    """
    List featured stories only with pagination, search, and sorting (read-only)
    """
    queryset = Story.objects.filter(featured=True)
    pagination_class = StoryPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    serializer_class = StoryListSerializer
    
    # Search fields
    search_fields = ['title', 'short_summary']
    
    # Ordering fields
    ordering_fields = ['title', 'created_at']
    ordering = ['-created_at']  # Default ordering
    
    def get_queryset(self):
        """Return only featured stories"""
        return Story.objects.filter(featured=True)
    
    def get_serializer_context(self):
        """Add request to serializer context for URL generation"""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    



class StoryDetailView(generics.RetrieveAPIView):
    """
    Retrieve story by slug (read-only)
    """
    queryset = Story.objects.all()
    lookup_field = 'slug'
    serializer_class = StoryDetailSerializer
    
    def get_serializer_context(self):
        """Add request to serializer context for URL generation"""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    




