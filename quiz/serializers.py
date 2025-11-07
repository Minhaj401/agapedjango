from rest_framework import serializers
from .models import Question, Option, PersonalityTrait, TraitSuggestion, QuizResult

class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['id', 'question', 'text', 'openness', 'conscientiousness', 
                 'extraversion', 'agreeableness', 'emotional_stability']

class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Question
        fields = ['id', 'text', 'options']