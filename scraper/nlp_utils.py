
import re

SPECIES_KEYWORDS = [
    ('yaguareté', 'Panthera onca'),
    ('puma', 'Puma concolor'),
    ('carpincho', 'Hydrochoerus hydrochaeris'),
    ('yarará', 'Bothrops spp.'),
    ('yacaré', 'Caiman yacare'),
    ('ocelote', 'Leopardus pardalis'),
    ('zorro', 'Lycalopex spp.'),
    ('aguará', 'Chrysocyon brachyurus'),
    ('mono', 'Primates spp.'),
    ('lechuza', 'Tytonidae/Strigidae'),
]

PLACES_REGEX = re.compile(r'(Posadas|Garup[aá]|Candelaria|Ober[aá]|Eldorado|Puerto Iguaz[uú]|Andresito|Ap[oó]stoles|San Vicente|Arist[oó]bulo del Valle|Montecarlo|Misiones)', re.IGNORECASE)

def extract_species_and_places(text: str):
    """Very simple keyword-based extractor (replace with spaCy if needed)."""
    found_species = []
    lower = (text or '').lower()
    for common, scientific in SPECIES_KEYWORDS:
        if common in lower:
            found_species.append((common, scientific))
    m = PLACES_REGEX.search(text or '')
    place = m.group(0) if m else ''
    if not found_species:
        found_species = [('fauna', '')]
    return found_species, place
