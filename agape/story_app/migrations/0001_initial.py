from django.db import migrations, models
import django.utils.timezone

class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Story',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('featured', models.BooleanField(default=False)),
                ('short_summary', models.TextField()),
                ('text', models.TextField(blank=True, null=True, help_text='Text content to be converted to audio')),
                ('cover_image_upload', models.ImageField(upload_to='temp/', blank=True, null=True, help_text='Upload cover image')),
                ('story_file_upload', models.FileField(upload_to='temp/', blank=True, null=True, help_text='Upload story file (PDF/ePub)')),
                ('audio_file_upload', models.FileField(upload_to='temp/', blank=True, null=True, help_text='Upload audio file (optional)')),
                ('cover_image', models.URLField(max_length=500, blank=True, null=True, help_text='URL to Google Cloud Storage')),
                ('file', models.URLField(max_length=500, blank=True, null=True, help_text='URL to Google Cloud Storage (PDF/ePub)')),
                ('audiofile', models.URLField(max_length=500, blank=True, null=True, help_text='URL to Google Cloud Storage audio file')),
                ('slug', models.SlugField(unique=True, max_length=200, blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['-created_at'],
                'verbose_name': 'Story',
                'verbose_name_plural': 'Stories',
            },
        ),
    ]
