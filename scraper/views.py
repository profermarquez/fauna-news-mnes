
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .models import Article, Mention

@require_GET
def articles_api(request):
    q = request.GET.get('q')
    qs = Article.objects.all()
    if q:
        qs = qs.filter(title__icontains=q)
    data = [{
        'id': a.id,
        'title': a.title,
        'url': a.url,
        'source': a.source.name,
        'published_at': a.published_at.isoformat() if a.published_at else None,
        'scraped_at': a.scraped_at.isoformat(),
        'keywords_hit': a.keywords_hit,
        'summary': (a.summary[:400] + '…') if len(a.summary or '')>400 else a.summary,
    } for a in qs[:200]]
    return JsonResponse({'results': data})

@require_GET
def mentions_api(request):
    q = request.GET.get('species')
    qs = Mention.objects.select_related('article').all()
    if q:
        qs = qs.filter(species_common__icontains=q)
    data = [{
        'id': m.id,
        'article_id': m.article_id,
        'article_title': m.article.title,
        'article_url': m.article.url,
        'species_common': m.species_common,
        'species_scientific': m.species_scientific,
        'place_text': m.place_text,
        'lat': m.latitude,
        'lon': m.longitude,
        'confidence': m.confidence,
    } for m in qs[:200]]
    return JsonResponse({'results': data})
