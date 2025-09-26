
from django.contrib import admin
from .models import Source, Article, Mention

@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ('name','url','is_active')
    search_fields = ('name','url')

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title','source','published_at','keywords_hit','scraped_at')
    search_fields = ('title','url','content')
    list_filter = ('source','keywords_hit')

@admin.register(Mention)
class MentionAdmin(admin.ModelAdmin):
    list_display = ('article','species_common','place_text','latitude','longitude','confidence')
    search_fields = ('species_common','species_scientific','place_text')
    list_filter = ('confidence',)
