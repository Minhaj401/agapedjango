from typing import Dict, List
from .models import Question, PersonalityTrait, TraitSuggestion

def analyze_quiz_responses(questions: List[Question], responses: List[Dict]) -> Dict:
    # Initialize trait scores
    trait_scores = {trait.id: 0 for trait in PersonalityTrait.objects.all()}

    # Calculate scores for each trait
    for response in responses:
        question = next((q for q in questions if q.id == response['questionId']), None)
        if question:
            selected_option = question.options.all()[response['selectedOptionIndex']]
            trait_scores['openness'] += selected_option.openness
            trait_scores['conscientiousness'] += selected_option.conscientiousness
            trait_scores['extraversion'] += selected_option.extraversion
            trait_scores['agreeableness'] += selected_option.agreeableness
            trait_scores['emotional_stability'] += selected_option.emotional_stability

    # Calculate maximum possible scores
    max_scores = {trait_id: 0 for trait_id in trait_scores.keys()}
    for question in questions:
        options = question.options.all()
        max_scores['openness'] += max(opt.openness for opt in options)
        max_scores['conscientiousness'] += max(opt.conscientiousness for opt in options)
        max_scores['extraversion'] += max(opt.extraversion for opt in options)
        max_scores['agreeableness'] += max(opt.agreeableness for opt in options)
        max_scores['emotional_stability'] += max(opt.emotional_stability for opt in options)

    # Normalize scores (0-100 scale)
    normalized_scores = {}
    for trait_id, score in trait_scores.items():
        if max_scores[trait_id] > 0:
            normalized_scores[trait_id] = round((score / max_scores[trait_id]) * 100)
        else:
            normalized_scores[trait_id] = 0

    # Find dominant and least scored traits
    dominant_trait = max(normalized_scores.items(), key=lambda x: x[1])[0]
    least_trait = min(normalized_scores.items(), key=lambda x: x[1])[0]

    # Get suggestions for least scored trait
    trait_suggestions = TraitSuggestion.objects.get(trait_id=least_trait)

    return {
        'traits': normalized_scores,
        'dominantTrait': dominant_trait,
        'suggestions': trait_suggestions.suggestions  # Contains suggestions for least trait
    }