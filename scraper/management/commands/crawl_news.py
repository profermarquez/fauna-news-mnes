
from django.core.management.base import BaseCommand
from django.conf import settings
from django.utils import timezone
from datetime import datetime
from urllib.parse import urljoin
import requests
from lxml import etree, html
from readability import Document

from scraper.models import Source, Article, Mention
from scraper.nlp_utils import extract_species_and_places

try:
    from fundus import NewsSource
    from fundus.scraping import create_scraper
except Exception:
    NewsSource = None
    create_scraper = None

KEYWORDS = [k.lower() for k in getattr(settings, 'SCRAPER_KEYWORDS', [])]

def text_hits_keywords(text: str) -> bool:
    low = (text or '').lower()
    return any(k in low for k in KEYWORDS)

def parse_date(dstr):
    if not dstr:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d%z"):
        try:
            return datetime.strptime(dstr, fmt)
        except Exception:
            pass
    try:
        return datetime.fromisoformat(dstr.split('T')[0])
    except Exception:
        return None

def iter_sitemap_urls(base_url, session=None, max_urls=10000):
    session = session or requests.Session()
    root = urljoin(base_url, "/sitemap.xml")
    seen = set([root])
    queue = [root]
    count = 0
    while queue:
        url = queue.pop(0)
        try:
            resp = session.get(url, timeout=15, headers={"User-Agent":"fauna-news-bot/0.1"})
            if resp.status_code != 200 or not resp.content:
                continue
            tree = etree.fromstring(resp.content)
            if tree.tag.endswith('sitemapindex'):
                for sm in tree.findall('.//{*}sitemap'):
                    loc = sm.find('{*}loc')
                    if loc is not None and loc.text:
                        nxt = loc.text.strip()
                        if nxt not in seen:
                            seen.add(nxt)
                            queue.append(nxt)
            else:
                for u in tree.findall('.//{*}url'):
                    loc = u.find('{*}loc')
                    lastmod = u.find('{*}lastmod')
                    if loc is not None and loc.text:
                        yield (loc.text.strip(), lastmod.text.strip() if (lastmod is not None and lastmod.text) else None)
                        count += 1
                        if count >= max_urls:
                            return
        except Exception:
            continue

def fetch_readable(url, session=None):
    session = session or requests.Session()
    try:
        r = session.get(url, timeout=15, headers={"User-Agent":"fauna-news-bot/0.1"})
        if r.status_code != 200:
            return None, None
        doc = Document(r.text)
        title = doc.short_title() or ''
        content_html = doc.summary()
        text = html.fromstring(content_html).text_content()
        return title, text
    except Exception:
        return None, None

class Command(BaseCommand):
    help = "Crawl news sources and ingest sightings. Supports historical range via sitemaps."

    def add_arguments(self, parser):
        parser.add_argument('--since', type=str, help='Fecha inicial (YYYY-MM-DD). Ej: 2023-01-01')
        parser.add_argument('--max', type=int, default=1000, help='Máximo de artículos a intentar por fuente (sitemaps).')
        parser.add_argument('--fundus-max', type=int, default=200, help='Máximo de artículos vía Fundus (recientes).')
        parser.add_argument('--mode', type=str, default='both', choices=['both','sitemap','fundus'], help='Modo de crawling.')

    def handle(self, *args, **opts):
        since_str = opts.get('since')
        since_dt = None
        if since_str:
            try:
                since_dt = datetime.strptime(since_str, "%Y-%m-%d")
            except ValueError:
                self.stdout.write(self.style.ERROR("Formato de --since inválido. Usa YYYY-MM-DD."))
                return

        boot_sources = getattr(settings, 'SCRAPER_SOURCES', [])
        for s in boot_sources:
            Source.objects.get_or_create(name=s['name'], defaults={'url': s['url'], 'is_active': True})

        sources = Source.objects.filter(is_active=True)
        total_new = 0

        for src in sources:
            self.stdout.write(self.style.NOTICE(f"Crawling: {src.name} {src.url}"))

            if opts['mode'] in ('both','fundus') and create_scraper:
                try:
                    ns = NewsSource(src.url)
                    scraper = create_scraper(ns)
                    for a in scraper.crawl(max_articles=opts['fundus-max']):
                        title = getattr(a, 'title', '') or ''
                        url = getattr(a, 'url', None) or ''
                        text = getattr(a, 'text', '') or ''
                        date_publish = getattr(a, 'date_publish', None)
                        if since_dt and date_publish and date_publish.replace(tzinfo=None) < since_dt:
                            continue
                        if not url:
                            continue
                        if not text_hits_keywords(title) and not text_hits_keywords(text):
                            continue
                        obj, created = Article.objects.get_or_create(
                            url=url,
                            defaults={
                                'source': src,
                                'title': (title or '(sin título)')[:500],
                                'content': text[:10000],
                                'summary': text[:600],
                                'published_at': date_publish or timezone.now(),
                                'keywords_hit': True,
                            }
                        )
                        if created:
                            total_new += 1
                            species_list, place = extract_species_and_places(f"{obj.title}\n{obj.content}")
                            for (common, scientific) in species_list:
                                Mention.objects.create(
                                    article=obj,
                                    species_common=common,
                                    species_scientific=scientific,
                                    place_text=place,
                                    confidence=0.6 if common!='fauna' else 0.4
                                )
                    self.stdout.write(self.style.SUCCESS(f"{src.name}: Fundus ok."))
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f"Fundus falló para {src.name}: {e}"))

            if opts['mode'] in ('both','sitemap'):
                try:
                    session = requests.Session()
                    attempted = 0
                    for loc, lastmod in iter_sitemap_urls(src.url, session=session, max_urls=opts['max']):
                        if since_dt:
                            lm = parse_date(lastmod) if lastmod else None
                            if lm and lm < since_dt:
                                continue
                        title, text = fetch_readable(loc, session=session)
                        if not title and not text:
                            continue
                        if not text_hits_keywords(title) and not text_hits_keywords(text):
                            continue

                        obj, created = Article.objects.get_or_create(
                            url=loc,
                            defaults={
                                'source': src,
                                'title': (title or '(sin título)')[:500],
                                'content': (text or '')[:10000],
                                'summary': (text or '')[:600],
                                'published_at': parse_date(lastmod) or timezone.now(),
                                'keywords_hit': True,
                            }
                        )
                        if created:
                            total_new += 1
                            species_list, place = extract_species_and_places(f"{obj.title}\n{obj.content}")
                            for (common, scientific) in species_list:
                                Mention.objects.create(
                                    article=obj,
                                    species_common=common,
                                    species_scientific=scientific,
                                    place_text=place,
                                    confidence=0.6 if common!='fauna' else 0.4
                                )
                        attempted += 1
                        if attempted >= opts['max']:
                            break
                    self.stdout.write(self.style.SUCCESS(f"{src.name}: Sitemap crawl finalizado (intentados {attempted})."))
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Sitemap crawl error {src.name}: {e}"))

        self.stdout.write(self.style.SUCCESS(f"Done. New articles: {total_new}"))
