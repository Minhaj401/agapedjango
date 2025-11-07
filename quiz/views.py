from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Question, Option, PersonalityTrait, TraitSuggestion, QuizResult
from .serializers import (
    QuestionSerializer, OptionSerializer, PersonalityTraitSerializer,
    TraitSuggestionSerializer, QuizResultSerializer
)

class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer

class OptionViewSet(viewsets.ModelViewSet):
    queryset = Option.objects.all()
    serializer_class = OptionSerializer