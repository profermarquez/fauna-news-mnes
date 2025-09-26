
# Fauna News Posadas/Misiones — Django + Fundus (histórico)

Proyecto base en **Django** para monitorear medios locales/regionales de **Posadas / Misiones**,
extraer noticias con posibles **avistamientos de fauna** y exponer resultados vía API.

## Instalación rápida
```bash
cd fauna_news_posadas
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
```

## Fuentes y palabras clave
Editá `fauna_news/settings.py`: `SCRAPER_SOURCES` y `SCRAPER_KEYWORDS`.
O usá env var:
```bash
export DJANGO_SCRAPER_SOURCES_JSON='[{"name":"Mi Medio","url":"https://mimedio.com/"}]'
```

## Ejecutar crawler (histórico)
```bash
# desde 2023-01-01 hasta hoy
python manage.py crawl_news --since 2023-01-01 --mode both --max 4000 --fundus-max 400
```

## API
- `GET /api/articles/?q=puma`
- `GET /api/mentions/?species=yaguareté`
