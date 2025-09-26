from django.db import migrations

def create_traits(apps, schema_editor):
    PersonalityTrait = apps.get_model('quiz', 'PersonalityTrait')
    TraitSuggestion = apps.get_model('quiz', 'TraitSuggestion')

    traits_data = [
        {"id": "openness", "name": "Openness to Experience", "description": "Curiosity and creativity.", "suggestions": ["Try new hobbies", "Read diverse books"]},
        {"id": "conscientiousness", "name": "Conscientiousness", "description": "Organization and responsibility.", "suggestions": ["Use planner", "Set goals"]},
        {"id": "extraversion", "name": "Extraversion", "description": "Sociability and energy.", "suggestions": ["Join social groups", "Initiate conversations"]},
        {"id": "agreeableness", "name": "Agreeableness", "description": "Compassion and cooperation.", "suggestions": ["Volunteer", "Practice active listening"]},
        {"id": "emotional_stability", "name": "Emotional Stability", "description": "Resilience and stress management.", "suggestions": ["Practice mindfulness", "Exercise regularly"]},
    ]

    for trait in traits_data:
        t = PersonalityTrait.objects.create(id=trait["id"], name=trait["name"], description=trait["description"])
        TraitSuggestion.objects.create(trait=t, suggestions=trait["suggestions"])

def remove_traits(apps, schema_editor):
    PersonalityTrait = apps.get_model('quiz', 'PersonalityTrait')
    PersonalityTrait.objects.all().delete()

class Migration(migrations.Migration):
    dependencies = [
        ('quiz', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_traits, remove_traits),
    ]