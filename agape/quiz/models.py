from django.db import models

# ------------------------
# Immutable personality traits
# ------------------------
class PersonalityTrait(models.Model):
    id = models.SlugField(primary_key=True, editable=False)  # e.g., "openness"
    name = models.CharField(max_length=100, editable=False)
    description = models.TextField(editable=False)

    def __str__(self):
        return self.name

class TraitSuggestion(models.Model):
    trait = models.OneToOneField(PersonalityTrait, on_delete=models.CASCADE, editable=False)
    suggestions = models.JSONField(default=list, editable=False)

    def __str__(self):
        return f"{self.trait.name} Suggestions"

# ------------------------
# Question
# ------------------------
class Question(models.Model):
    text = models.TextField()

    def __str__(self):
        return f"Q{self.id}: {self.text[:50]}"

# ------------------------
# Option (4 per question)
# ------------------------
class Option(models.Model):
    question = models.ForeignKey(Question, related_name="options", on_delete=models.CASCADE)
    text = models.CharField(max_length=255)

    # Scores for all personality traits
    openness = models.PositiveSmallIntegerField(default=0)
    conscientiousness = models.PositiveSmallIntegerField(default=0)
    extraversion = models.PositiveSmallIntegerField(default=0)
    agreeableness = models.PositiveSmallIntegerField(default=0)
    emotional_stability = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return f"{self.question.id}) {self.text[:50]}"

# ------------------------
# Quiz Results
# ------------------------
class QuizResult(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    responses = models.JSONField()
    traits_analysis = models.JSONField()
    dominant_trait = models.CharField(max_length=50)
    suggestions = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name}'s Quiz Result - {self.created_at}"
