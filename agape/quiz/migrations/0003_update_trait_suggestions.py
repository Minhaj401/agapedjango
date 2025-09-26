from django.db import migrations

def update_suggestions(apps, schema_editor):
    TraitSuggestion = apps.get_model('quiz', 'TraitSuggestion')
    PersonalityTrait = apps.get_model('quiz', 'PersonalityTrait')

    suggestions_data = {
        'openness': [
            'Try new activities or hobbies regularly',
            'Read diverse genres of books or articles',
            'Engage in creative activities',
            'Travel to new places when possible',
            'Learn about different cultures and perspectives'
        ],
        'conscientiousness': [
            'Develop a daily routine and stick to it',
            'Break large tasks into smaller, manageable steps',
            'Use planning tools and calendars',
            'Set specific, measurable goals',
            'Practice time management techniques'
        ],
        'extraversion': [
            'Join social groups or clubs aligned with your interests',
            'Practice initiating conversations',
            'Participate in group activities',
            'Balance social time with alone time',
            'Take small steps to be more outgoing'
        ],
        'agreeableness': [
            'Practice active listening skills',
            'Volunteer for community service',
            'Show empathy in daily interactions',
            'Practice conflict resolution skills',
            'Express gratitude regularly'
        ],
        'emotional_stability': [
            'Develop stress management techniques',
            'Practice mindfulness or meditation',
            'Maintain a regular exercise routine',
            'Keep a mood journal',
            'Learn relaxation techniques'
        ]
    }

    for trait_id, suggestions in suggestions_data.items():
        trait = PersonalityTrait.objects.get(id=trait_id)
        suggestion_obj = TraitSuggestion.objects.get(trait=trait)
        suggestion_obj.suggestions = suggestions
        suggestion_obj.save()

def revert_suggestions(apps, schema_editor):
    # We can revert to original suggestions if needed
    pass

class Migration(migrations.Migration):
    dependencies = [
        ('quiz', '0002_create_personality_traits'),
    ]

    operations = [
        migrations.RunPython(update_suggestions, revert_suggestions),
    ]