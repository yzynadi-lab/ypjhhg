#!/usr/bin/env python3
"""Arma los seis recursos visuales por video y el manifiesto de superposición.

Dos juegos disjuntos de tres fotos que se alternan cada 5 s (14 intervalos),
sin repetir un juego consecutivo. Guarda archivo, página de origen y licencia.
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parent
SRC = RAIZ / "image-search"
PEXELS = "Pexels License (uso libre, comercial, sin atribución obligatoria)"
UNSPLASH = "Unsplash License (uso libre, comercial, sin atribución obligatoria)"

MAPEO = {
    "video-gaslighting-cuenta-1": [
        ("pexels-couple-arguing-tense-conversation-1.jpg", "https://www.pexels.com/photo/a-couple-arguing-5616197/", PEXELS),
        ("pexels-psychology-therapy-session-talkin-1.jpg", "https://www.pexels.com/photo/psychologist-and-patient-talking-6255877/", PEXELS),
        ("unsplash-silhouette-person-window-night--3.jpg", "https://www.pexels.com/photo/silhouette-of-person-standing-near-window-3334070/", PEXELS),
        ("pexels-couple-arguing-tense-conversation-2.jpg", "https://www.pexels.com/photo/man-and-woman-arguing-5617692/", PEXELS),
        ("pexels-psychology-therapy-session-talkin-2.jpg", "https://www.pexels.com/photo/a-man-sitting-on-a-couch-talking-to-a-woman-23495752/", PEXELS),
        ("pexels-psychology-therapy-session-talkin-4.jpg", "https://www.pexels.com/photo/a-woman-sitting-on-a-couch-talking-to-a-man-23496574/", PEXELS),
    ],
    "video-datos-cuenta-2": [
        ("unsplash-space-nebula-galaxy-stars-night-1.jpg", "https://unsplash.com/photos/nebulae-and-stars-illuminate-the-vast-expanse-of-space-W_g46NO0xzM", UNSPLASH),
        ("pexels-milky-way-stars-night-sky-astroph-1.jpg", "https://www.pexels.com/photo/star-filled-night-sky-with-milky-way-40191981/", PEXELS),
        ("pexels-honey-jar-honeycomb-close-up-1.jpg", "https://www.pexels.com/photo/honey-jar-with-honeycomb-design-label-and-honey-dipper-30666803/", PEXELS),
        ("unsplash-space-nebula-galaxy-stars-night-2.jpg", "https://unsplash.com/photos/a-glowing-red-nebula-in-deep-space-with-many-stars-aVqaHb7rNfE", UNSPLASH),
        ("pexels-milky-way-stars-night-sky-astroph-2.jpg", "https://www.pexels.com/photo/landscape-night-sky-with-stars-and-milky-way-13344261/", PEXELS),
        ("pexels-milky-way-stars-night-sky-astroph-3.jpg", "https://www.pexels.com/photo/milky-way-galaxy-during-nighttime-1252890/", PEXELS),
    ],
    "video-cine-culto-cuenta-3": [
        ("pexels-vintage-cinema-projector-film-ree-4.jpg", "https://www.pexels.com/photo/sofas-and-vintage-film-projectors-in-a-room-19374140/", PEXELS),
        ("unsplash-cinema-film-strip-35mm-analog-c-1.jpg", "https://unsplash.com/photos/a-film-strip-sitting-on-top-of-a-table-j8jNI9zDwRw", UNSPLASH),
        ("unsplash-cinema-film-strip-35mm-analog-c-2.jpg", "https://unsplash.com/photos/a-close-up-of-a-film-strip-on-a-white-surface-CLo6bHT0JMU", UNSPLASH),
        ("unsplash-cinema-film-strip-35mm-analog-c-4.jpg", "https://unsplash.com/photos/camera-lenses-film-strips-and-photography-equipment-laid-out-ohuh_Cs4FDs", UNSPLASH),
        ("pexels-vintage-television-retro-tv-scree-2.jpg", "https://www.pexels.com/photo/old-television-5197107/", PEXELS),
        ("pexels-vintage-television-retro-tv-scree-4.jpg", "https://www.pexels.com/photo/retro-tv-with-vhs-6794847/", PEXELS),
    ],
    "video-ia-gratis-cuenta-4": [
        ("pexels-com-photo-laptop-desk-workspace-c-1.jpg", "https://www.pexels.com/photo/modern-workspace-with-laptop-and-code-display-34804001/", PEXELS),
        ("pexels-com-photo-laptop-desk-workspace-c-3.jpg", "https://www.pexels.com/photo/modern-workspace-with-laptop-and-coding-screen-34804019/", PEXELS),
        ("pexels-com-photo-laptop-desk-workspace-c-4.jpg", "https://www.pexels.com/photo/modern-workspace-with-laptop-and-code-display-34804001/", PEXELS),
        ("pexels-com-photo-laptop-desk-workspace-c-5.jpg", "https://www.pexels.com/photo/modern-workspace-with-laptop-and-code-display-34804001/", PEXELS),
        ("pexels-robot-toy-white-background-techno-1.jpg", "https://www.pexels.com/photo/white-robot-toy-on-black-surface-8294594/", PEXELS),
        ("pexels-robot-toy-white-background-techno-3.jpg", "https://www.pexels.com/photo/white-robot-on-white-surface-9026289/", PEXELS),
    ],
    "video-kpop-cuenta-5": [
        ("pexels-photo-music-concert-purple-lights-1.jpg", "https://www.pexels.com/photo/lights-over-band-on-stage-on-concert-15583331/", PEXELS),
        ("pexels-photo-music-concert-purple-lights-3.jpg", "https://www.pexels.com/photo/stage-lights-2263435/", PEXELS),
        ("pexels-photo-music-concert-purple-lights-4.jpg", "https://www.pexels.com/photo/stage-lights-2263435/", PEXELS),
        ("pexels-photo-music-concert-purple-lights-5.jpg", "https://www.pexels.com/photo/lights-over-band-on-stage-on-concert-15583331/", PEXELS),
        ("unsplash-concert-stage-purple-lights-cro-5.jpg", "https://unsplash.com/photos/concert-crowd-with-purple-confetti-3BcNKoySAq0", UNSPLASH),
        ("pexels-microphone-singer-stage-spotlight-1.jpg", "https://www.pexels.com/photo/a-woman-in-black-shirt-standing-in-front-of-the-microphone-with-bright-spotlight-7715788/", PEXELS),
    ],
    "video-caso-real-cuenta-6": [
        ("pexels-snowy-mountains-winter-hikers-ten-1.jpg", "https://www.pexels.com/photo/colourful-tents-in-mountains-during-winter-11179819/", PEXELS),
        ("pexels-snowy-mountains-winter-hikers-ten-2.jpg", "https://www.pexels.com/photo/colourful-tents-in-mountains-during-winter-11179819/", PEXELS),
        ("pexels-mountain-peak-snow-fog-cold-lands-1.jpg", "https://www.pexels.com/photo/photo-of-foggy-mountain-1287367/", PEXELS),
        ("pexels-snowy-mountains-winter-hikers-ten-4.jpg", "https://www.pexels.com/photo/orange-tent-in-a-mountain-valley-in-winter-20809686/", PEXELS),
        ("pexels-snowy-mountains-winter-hikers-ten-5.jpg", "https://www.pexels.com/photo/colourful-tents-in-mountains-during-winter-11179819/", PEXELS),
        ("pexels-mountain-peak-snow-fog-cold-lands-3.jpg", "https://www.pexels.com/photo/fog-over-a-snow-covered-mountain-20902700/", PEXELS),
    ],
    "video-animes-cuenta-7": [
        ("pexels-vintage-television-retro-tv-scree-1.jpg", "https://www.pexels.com/photo/old-television-5197107/", PEXELS),
        ("pexels-vintage-television-retro-tv-scree-2.jpg", "https://www.pexels.com/photo/old-television-5197107/", PEXELS),
        ("pexels-vintage-television-retro-tv-scree-4.jpg", "https://www.pexels.com/photo/retro-tv-with-vhs-6794847/", PEXELS),
        ("pexels-vintage-television-retro-tv-scree-3.jpg", "https://www.pexels.com/photo/a-retro-television-with-flowers-17233395/", PEXELS),
        ("pexels-vintage-television-retro-tv-scree-5.jpg", "https://www.pexels.com/photo/old-television-5197107/", PEXELS),
        ("unsplash-cinema-film-strip-35mm-analog-c-1.jpg", "https://unsplash.com/photos/a-film-strip-sitting-on-top-of-a-table-j8jNI9zDwRw", UNSPLASH),
    ],
}


REEMPLAZOS = {'video-ia-gratis-cuenta-4': {'pexels-com-photo-laptop-desk-workspace-c-1.jpg': ('34803979', 'https://www.pexels.com/photo/modern-workspace-with-laptop-and-code-display-34804001/'), 'pexels-com-photo-laptop-desk-workspace-c-2.jpg': ('34803990', 'https://www.pexels.com/photo/modern-workspace-with-laptop-and-code-display-34804003/'), 'pexels-com-photo-laptop-desk-workspace-c-3.jpg': ('34804003', 'https://www.pexels.com/photo/modern-workspace-with-laptop-and-coding-screen-34804019/'), 'pexels-com-photo-laptop-desk-workspace-c-4.jpg': ('34804000', 'https://www.pexels.com/photo/modern-workspace-with-laptop-and-code-display-34804001/'), 'pexels-com-photo-laptop-desk-workspace-c-5.jpg': ('34803966', 'https://www.pexels.com/photo/modern-workspace-with-laptop-and-code-display-34804001/'), 'pexels-robot-toy-white-background-techno-1.jpg': ('8294597', 'https://www.pexels.com/photo/white-robot-toy-on-black-surface-8294594/'), 'pexels-robot-toy-white-background-techno-3.jpg': ('9028868', 'https://www.pexels.com/photo/white-robot-on-white-surface-9026289/')}, 'video-kpop-cuenta-5': {'pexels-photo-music-concert-purple-lights-1.jpg': ('13608704', 'https://www.pexels.com/photo/lights-over-band-on-stage-on-concert-15583331/'), 'pexels-photo-music-concert-purple-lights-2.jpg': ('35484382', 'https://www.pexels.com/video/vibrant-nighttime-concert-with-purple-lighting-35484382/'), 'pexels-photo-music-concert-purple-lights-3.jpg': ('1387174', 'https://www.pexels.com/photo/stage-lights-2263435/'), 'pexels-photo-music-concert-purple-lights-4.jpg': ('2263436', 'https://www.pexels.com/photo/stage-lights-2263435/'), 'pexels-photo-music-concert-purple-lights-5.jpg': ('2675648', 'https://www.pexels.com/photo/lights-over-band-on-stage-on-concert-15583331/'), 'pexels-microphone-singer-stage-spotlight-1.jpg': ('9419229', 'https://www.pexels.com/photo/a-woman-in-black-shirt-standing-in-front-of-the-microphone-with-bright-spotlight-7715788/')}, 'video-caso-real-cuenta-6': {'pexels-snowy-mountains-winter-hikers-ten-1.jpg': ('10555794', 'https://www.pexels.com/photo/colourful-tents-in-mountains-during-winter-11179819/'), 'pexels-snowy-mountains-winter-hikers-ten-2.jpg': ('11179819', 'https://www.pexels.com/photo/colourful-tents-in-mountains-during-winter-11179819/'), 'pexels-mountain-peak-snow-fog-cold-lands-1.jpg': ('1287367', 'https://www.pexels.com/photo/photo-of-foggy-mountain-1287367/'), 'pexels-snowy-mountains-winter-hikers-ten-4.jpg': ('18604763', 'https://www.pexels.com/photo/orange-tent-in-a-mountain-valley-in-winter-20809686/'), 'pexels-snowy-mountains-winter-hikers-ten-5.jpg': ('34363682', 'https://www.pexels.com/photo/colourful-tents-in-mountains-during-winter-11179819/'), 'pexels-mountain-peak-snow-fog-cold-lands-3.jpg': ('20629886', 'https://www.pexels.com/photo/fog-over-a-snow-covered-mountain-20902700/')}, 'video-animes-cuenta-7': {'pexels-vintage-television-retro-tv-scree-1.jpg': ('6976094', 'https://www.pexels.com/photo/old-television-5197107/'), 'pexels-vintage-television-retro-tv-scree-2.jpg': ('5197107', 'https://www.pexels.com/photo/old-television-5197107/'), 'pexels-vintage-television-retro-tv-scree-4.jpg': ('6794847', 'https://www.pexels.com/photo/retro-tv-with-vhs-6794847/'), 'pexels-vintage-television-retro-tv-scree-3.jpg': ('6976092', 'https://www.pexels.com/photo/a-retro-television-with-flowers-17233395/'), 'pexels-vintage-television-retro-tv-scree-5.jpg': ('8058637', 'https://www.pexels.com/photo/old-television-5197107/')}}


def main():
    serie = json.loads((HERE / "serie.json").read_text(encoding="utf-8"))
    duracion = serie["duracion"]
    intervalos = int(-(-duracion // 5))
    for v in serie["videos"]:
        carpeta = RAIZ / v["carpeta"]
        refs = carpeta / "referencias"
        refs.mkdir(exist_ok=True)
        entradas = MAPEO[v["carpeta"]]
        ajuste = REEMPLAZOS.get(v["carpeta"], {})
        imagenes = []
        for i, (archivo, url, lic) in enumerate(entradas, 1):
            origen = SRC / archivo
            if not origen.is_file():
                raise FileNotFoundError(origen)
            destino = refs / f"{i:02d}.jpg"
            from PIL import Image
            Image.open(origen).convert("RGB").save(destino, quality=92)
            pagina = url
            if archivo in ajuste:
                cdn, pagina = ajuste[archivo]
                url = f"https://images.pexels.com/photos/{cdn}/pexels-photo-{cdn}.jpeg"
            imagenes.append({"archivo": f"referencias/{i:02d}.jpg", "url": url,
                             "licencia": lic, "centrado": [0.5, 0.5],
                             "origen": archivo, "pagina": pagina})
        grupos = []
        for k in range(intervalos):
            base = 0 if k % 2 == 0 else 3
            grupos.append({"imagenes": [dict(x) for x in imagenes[base:base + 3]]})
        (carpeta / "referencias.json").write_text(json.dumps(
            {"duracion": duracion, "grupos": grupos}, ensure_ascii=False, indent=2),
            encoding="utf-8")
        print(v["carpeta"], "->", len(imagenes), "fotos,", len(grupos), "grupos")


if __name__ == "__main__":
    main()
