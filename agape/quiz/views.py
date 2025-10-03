from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
import logging
from .models import Question, QuizResult
from .serializers import QuestionSerializer, QuestionWithoutScoresSerializer
from .analysis import analyze_quiz_responses

logger = logging.getLogger(__name__)

class QuizAPIView(APIView):
    """
    Returns all questions with their 4 options without trait scores
    """
    def get(self, request):
        questions = Question.objects.prefetch_related('options').all()
        serializer = QuestionWithoutScoresSerializer(questions, many=True)
        # Log basic request info for observability
        try:
            ip = request.META.get('REMOTE_ADDR') or request.META.get('HTTP_X_FORWARDED_FOR', '')
        except Exception:
            ip = ''
        logger.info("Quiz list requested ip=%s count=%d", ip, len(serializer.data))
        return Response(serializer.data)

class AnalyzeQuizView(APIView):
    """
    Analyzes quiz responses and returns personality traits analysis
    """
    def post(self, request):
        try:
            # Validate request data
            name = request.data.get('name')
            age = request.data.get('age')
            responses = request.data.get('responses')

            if not all([name, age, responses]):
                return Response(
                    {'error': 'name, age and responses are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if not isinstance(responses, list):
                return Response(
                    {'error': 'responses field must be a list'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Get questions and analyze responses
            questions = Question.objects.prefetch_related('options').all()
            result = analyze_quiz_responses(questions, responses)
            
            # Save the quiz result
            quiz_result = QuizResult.objects.create(
                name=name,
                age=age,
                responses=responses,
                traits_analysis=result['traits'],
                dominant_trait=result['dominantTrait'],
                suggestions=result['suggestions']  # Now contains suggestions for least trait
            )
            # Log the successful analysis
            try:
                ip = request.META.get('REMOTE_ADDR') or request.META.get('HTTP_X_FORWARDED_FOR', '')
            except Exception:
                ip = ''
            logger.info("Quiz analyzed name=%s age=%s responses_len=%d dominant=%s ip=%s",
                        name, str(age), len(responses) if isinstance(responses, list) else 0,
                        result.get('dominantTrait'), ip)
            
            return Response(result)
        except Exception as e:
            logger.exception("Error analyzing quiz: %s", e)
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
