
from django.db import models

class Source(models.Model):
    name = models.CharField(max_length=200, unique=True)
    url = models.URLField(unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Article(models.Model):
    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name='articles')
    title = models.CharField(max_length=500)
    url = models.URLField(unique=True)
    published_at = models.DateTimeField(null=True, blank=True)
    scraped_at = models.DateTimeField(auto_now_add=True)
    summary = models.TextField(blank=True)
    content = models.TextField(blank=True)
    language = models.CharField(max_length=16, default='es')
    keywords_hit = models.BooleanField(default=False)

    class Meta:
        ordering = ['-published_at', '-scraped_at']

    def __str__(self):
        return self.title

class Mention(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='mentions')
    species_common = models.CharField(max_length=200, blank=True)
    species_scientific = models.CharField(max_length=200, blank=True)
    place_text = models.CharField(max_length=300, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    confidence = models.FloatField(default=0.5)

    def __str__(self):
        return f"Mention({self.species_common or 'unknown'}) in {self.place_text or 'unknown'}"
