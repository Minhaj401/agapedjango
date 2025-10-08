app_name = 'story_app'

from django.urls import path
from . import views

# URL patterns for the Story app
urlpatterns = [
    # Main API endpoints (Read-only) - shows only featured stories
    path('api/stories/', views.StoryListView.as_view(), name='story-list'),
    path('api/stories/<slug:slug>/', views.StoryDetailView.as_view(), name='story-detail'),
]