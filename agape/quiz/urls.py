from django.urls import path
from .views import QuizAPIView, AnalyzeQuizView

urlpatterns = [
    path('quiz/', QuizAPIView.as_view(), name='quiz-api'),
    path('analyze/', AnalyzeQuizView.as_view(), name='analyze-quiz'),
]
