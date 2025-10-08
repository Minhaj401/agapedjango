from django.core.management.base import BaseCommand
from story_app.models import Story
from story_app.utils import generate_audio_from_summary


class Command(BaseCommand):
    help = 'Generate audio files for stories that don\'t have them'

    def add_arguments(self, parser):
        parser.add_argument(
            '--all',
            action='store_true',
            help='Regenerate audio for all stories (including those that already have audio)',
        )
        parser.add_argument(
            '--story-id',
            type=int,
            help='Generate audio for a specific story ID',
        )

    def handle(self, *args, **options):
        if options['story_id']:
            # Generate audio for specific story
            try:
                story = Story.objects.get(id=options['story_id'])
                self.generate_audio_for_story(story, force=True)
            except Story.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'Story with ID {options["story_id"]} does not exist')
                )
                return
        else:
            # Generate audio for multiple stories
            if options['all']:
                stories = Story.objects.all()
                self.stdout.write(f'Generating audio for all {stories.count()} stories...')
            else:
                # Filter stories that have either text or short_summary and no audiofile
                from django.db.models import Q
                stories = Story.objects.filter(
                    audiofile__isnull=True
                ).filter(
                    Q(text__isnull=False, text__gt='') | Q(short_summary__isnull=False, short_summary__gt='')
                )
                self.stdout.write(f'Generating audio for {stories.count()} stories without audio...')
            
            success_count = 0
            error_count = 0
            
            for story in stories:
                if self.generate_audio_for_story(story, force=options['all']):
                    success_count += 1
                else:
                    error_count += 1
            
            self.stdout.write(
                self.style.SUCCESS(f'Successfully generated audio for {success_count} stories')
            )
            if error_count > 0:
                self.stdout.write(
                    self.style.WARNING(f'Failed to generate audio for {error_count} stories')
                )

    def generate_audio_for_story(self, story, force=False):
        """Generate audio for a single story"""
        # Prefer full text over short summary for audio generation
        source_text = story.text if story.text else story.short_summary
        if not source_text:
            self.stdout.write(
                self.style.WARNING(f'Skipping "{story.title}" - no text or summary available')
            )
            return False
        
        if story.audiofile and not force:
            self.stdout.write(
                self.style.WARNING(f'Skipping "{story.title}" - already has audio (use --all to regenerate)')
            )
            return False
        
        try:
            self.stdout.write(f'Generating audio for: "{story.title}"')
            story.audiofile = generate_audio_from_summary(source_text, story.title)
            story.save()
            self.stdout.write(
                self.style.SUCCESS(f'✓ Audio generated for "{story.title}"')
            )
            return True
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Error generating audio for "{story.title}": {e}')
            )
            return False