"""Generate independent Russian and Ukrainian reader samples."""

from pilot_cyrillic import DIR, WORDS
from proof_greek import proof

if __name__ == "__main__":
    proof(
        DIR,
        "Russian",
        "ru",
        WORDS["ru"],
        "моё дело, мой дом, мир, река, море, мост, текст.",
    )
    proof(
        DIR,
        "Ukrainian",
        "uk",
        WORDS["uk"],
        "місто Київ, мій дім, моя мова, її місто, сім’я.",
    )
