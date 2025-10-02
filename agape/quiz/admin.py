from django.contrib import admin
from .models import Question, Option, PersonalityTrait, TraitSuggestion, QuizResult

# Customize admin site headers
admin.site.site_header = "Quiz Administration"
admin.site.site_title = "Quiz Admin"
admin.site.index_title = "Quiz Management"

class OptionInline(admin.TabularInline):
    model = Option
    extra = 4
    max_num = 4
    min_num = 4

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [OptionInline]

@admin.register(PersonalityTrait)
class PersonalityTraitAdmin(admin.ModelAdmin):
    readonly_fields = ('id', 'name', 'description')

@admin.register(TraitSuggestion)
class TraitSuggestionAdmin(admin.ModelAdmin):
    readonly_fields = ('trait', 'suggestions')

@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ['name', 'age', 'dominant_trait', 'created_at']
    search_fields = ['name']
    list_filter = ['dominant_trait', 'created_at']
    readonly_fields = ['responses', 'traits_analysis', 'suggestions']
