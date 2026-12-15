LOCATION_OPTIONS = {
    "Dakar": {
        "Dakar": (
            "Plateau", "Médina", "Fann-Point E-Amitié", "Gueule Tapée-Fass-Colobane",
            "Grand Dakar", "Biscuiterie", "HLM", "Liberté", "Mermoz-Sacré-Cœur",
            "Ouakam", "Ngor", "Yoff", "Grand Yoff", "Parcelles Assainies",
            "Hann Bel-Air", "Patte d'Oie", "Dieuppeul-Derklé", "Cambérène",
        ),
        "Pikine": (
            "Pikine Est", "Pikine Ouest", "Pikine Nord", "Guinaw Rails Nord",
            "Guinaw Rails Sud", "Dalifort", "Thiaroye", "Yeumbeul",
        ),
        "Guédiawaye": (
            "Golf Sud", "Sam Notaire", "Wakhinane Nimzatt", "Médina Gounass",
            "Ndiarème Limamoulaye",
        ),
        "Rufisque": (
            "Rufisque Est", "Rufisque Ouest", "Rufisque Nord", "Diokoul",
            "Keury Souf", "Arafat",
        ),
        "Autre ville": (),
    },
    "Diourbel": {
        "Diourbel": ("Keur Cheikh Ibra", "Keur Goumack", "Médinatoul", "Ndindy"),
        "Mbacké": ("Centre-ville", "Gare", "Marché central"),
        "Touba": ("Darou Khoudoss", "Guédé", "Ndamatou", "Mbacké Bari", "Dianatou Mahwa"),
        "Autre ville": (),
    },
    "Fatick": {
        "Fatick": ("Centre-ville", "Médina", "Diarère", "Ndiaye-Ndiaye"),
        "Foundiougne": ("Centre-ville", "Escales", "Gare"),
        "Gossas": ("Centre-ville", "Médina", "Marché central"),
        "Autre ville": (),
    },
    "Kaffrine": {
        "Kaffrine": ("Centre-ville", "Diamaguène", "Escales", "Médina"),
        "Birkelane": ("Centre-ville", "Médina", "Marché central"),
        "Koungheul": ("Centre-ville", "Médina", "Gare"),
        "Autre ville": (),
    },
    "Kaolack": {
        "Kaolack": ("Médina Baye", "Léona", "Kasnack", "Sara", "Ndorong", "Bongré"),
        "Nioro du Rip": ("Centre-ville", "Médina", "Gare"),
        "Guinguinéo": ("Centre-ville", "Médina", "Marché central"),
        "Autre ville": (),
    },
    "Kédougou": {
        "Kédougou": ("Centre-ville", "Dandémayo", "Médina", "Gare"),
        "Salémata": ("Centre-ville", "Médina", "Marché central"),
        "Saraya": ("Centre-ville", "Médina", "Gare"),
        "Autre ville": (),
    },
    "Kolda": {
        "Kolda": ("Sikilo", "Saré Kémo", "Doumassou", "Bantaguel", "Saré Moussa"),
        "Vélingara": ("Centre-ville", "Médina", "Gare"),
        "Médina Yoro Foulah": ("Centre-ville", "Médina", "Marché central"),
        "Autre ville": (),
    },
    "Louga": {
        "Louga": ("Artillerie", "Keur Serigne Louga", "Santhiaba", "Montagne"),
        "Linguère": ("Centre-ville", "Médina", "Gare"),
        "Kébémer": ("Centre-ville", "Médina", "Marché central"),
        "Autre ville": (),
    },
    "Matam": {
        "Matam": ("Centre-ville", "Gourel Serigne", "Médina", "Gare"),
        "Ourossogui": ("Centre-ville", "Médina", "Gare"),
        "Kanel": ("Centre-ville", "Médina", "Marché central"),
        "Autre ville": (),
    },
    "Saint-Louis": {
        "Saint-Louis": ("Guet Ndar", "Sor", "Balacoss", "Ndiolofène", "Léona", "Pikine"),
        "Dagana": ("Centre-ville", "Médina", "Gare"),
        "Podor": ("Centre-ville", "Médina", "Gare"),
        "Autre ville": (),
    },
    "Sédhiou": {
        "Sédhiou": ("Centre-ville", "Santassou", "Médina", "Gare"),
        "Bounkiling": ("Centre-ville", "Médina", "Marché central"),
        "Goudomp": ("Centre-ville", "Médina", "Gare"),
        "Autre ville": (),
    },
    "Tambacounda": {
        "Tambacounda": ("Plateau", "Pont", "Gourel Diadié", "Abattoirs", "Dépôt"),
        "Bakel": ("Centre-ville", "Médina", "Gare"),
        "Goudiry": ("Centre-ville", "Médina", "Marché central"),
        "Autre ville": (),
    },
    "Thiès": {
        "Thiès": ("Grand-Thiès", "Médina Fall", "Randoulène", "Mbour 1", "Mbour 2", "Keur Issa"),
        "Mbour": ("Médine", "Tefess", "Thiocé Est", "Thiocé Ouest", "Zone Sonatel"),
        "Tivaouane": ("Centre-ville", "Médina", "Gare"),
        "Autre ville": (),
    },
    "Ziguinchor": {
        "Ziguinchor": ("Boucotte", "Santhiaba", "Kandé", "Tilène", "Goumel", "Lyndiane"),
        "Bignona": ("Centre-ville", "Médina", "Gare"),
        "Oussouye": ("Centre-ville", "Médina", "Marché central"),
        "Autre ville": (),
    },
}

CITY_REGIONS = {
    city: region
    for region, cities in LOCATION_OPTIONS.items()
    for city in cities
    if city != "Autre ville"
}

CITY_NEIGHBORHOODS = {
    city: neighborhoods
    for cities in LOCATION_OPTIONS.values()
    for city, neighborhoods in cities.items()
    if city != "Autre ville"
}


def region_for_city(city: str | None) -> str | None:
    if not city:
        return None
    return CITY_REGIONS.get(city)


def location_options_by_city() -> dict[str, tuple[str, ...]]:
    return CITY_NEIGHBORHOODS.copy()


def city_belongs_to_region(region: str | None, city: str | None) -> bool:
    if not region or not city or region not in LOCATION_OPTIONS:
        return False
    return city == "Autre ville" or region_for_city(city) in (None, region)


def neighborhoods_for(region: str | None, city: str | None) -> tuple[str, ...]:
    if not region or not city:
        return ()
    return LOCATION_OPTIONS.get(region, {}).get(city, ())


def neighborhoods_for_city(city: str | None) -> tuple[str, ...]:
    if not city:
        return ()
    return CITY_NEIGHBORHOODS.get(city, ())
