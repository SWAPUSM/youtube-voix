# Teddy Bike Samui – posts automatiques Instagram + Facebook

Dossier séparé des vidéos YouTube : rien ici ne touche aux robots, scripts ou voix d'Hidden Empires.

## Comment ça marche

1. Chaque dimanche, Claude écrit le fichier de la semaine suivante dans `weeks/AAAA-MM-JJ.json` (date du lundi).
2. Le robot GitHub « Teddy Bike - fabriquer et publier » démarre tout seul :
   voix Fenrir (Kokoro) → photos (site + Pixabay) → Reel animé, carrousel, post du vendredi.
3. Les fichiers vont sur la branche `teddybike-media`, puis sont programmés dans Buffer
   (clé `BUFFER_API_KEY_BIKE_2`) sur Instagram, Facebook et TikTok : Reel le lundi, carrousel le mercredi, post le vendredi, à 17 h (Koh Samui).

## Format d'une semaine (`weeks/*.json`)

```
{
 "monday": "2026-12-14",
 "theme": "phrase courte",
 "reel": {"voice": "am_fenrir", "speed": 1.05, "scenes": [...5 scènes...], "caption": "..."},
 "carousel": {"eyebrow","title1","title2","subtitle","vehicles":[3 slugs],"photo"?: "...",
              "slides":[3 à 6 slides], "cta":{"eyebrow","title1","title2","text"}, "caption"},
 "friday": {"kind":"pub", "vehicle", "eyebrow", "title1", "title2", "second_price":{"label","value"}, "caption"}
        ou {"kind":"paysage", "photo", "eyebrow", "title1", "title2", "text", "offers":[2 textes courts], "caption"}
}
```

Chaque scène du Reel a `"say"` : 2 phrases courtes lues par la voix (anglais), `**mot**` = mot en doré dans les sous-titres.
Types de scènes : la 1re est toujours `hook`, la dernière toujours `cta`. Entre les deux, 3 scènes parmi :

- `hook` : photo, line1 (MAJUSCULES, ≤10 car.), line2 (≤16 car.), badge_big (1-2 car.), badge_small, tag
- `icon` : num ("01"), icon, title1, title2, vehicle (slug, optionnel), badge [petit, GRAND, texte] (optionnel)
- `card` : chip, title1, title2, card_title, stamp (≤14 car.), note (optionnel), icon
- `map` : chip, title1, title2, legend1, legend2, labels [4 noms : nord, est, sud, ouest] (optionnel), zone (false pour enlever le cercle rouge)
- `list` : chip, title1, title2, items [3 × {icon, text ≤ 28 car.}]
- `stats` : chip, title1, title2, vehicle, stats [3 × {value, suffix, label, decimals}]
- `cta` : title1, title2, vehicle, price_value, price_label

Photos : `"site:motocross-tour"`, `"site:private-car-island-tour"`, `"site:zipline"`, `"site:shooting-range"`, `"site:scooters"`, `"site:cars"`
ou `"pixabay:mots clés en anglais"` (ex. `"pixabay:koh samui beach"`).
**Toutes les photos doivent être prises à Koh Samui.** Les requêtes Pixabay commencent toujours par `koh samui` (ex. `"pixabay:koh samui waterfall"`) ;
le robot ne garde que les photos dont les tags contiennent « samui » et tous les mots cherchés. Sinon il met une photo du site
(ou l'icône pour une slide « tip »). Pas de photos génériques (« tropical rain », « beach »…).

Icônes : helmet, licence, fuel, sun, rain, phone, pin, star, shield, clock, camera, palm, wave, check, truck, key, car, scooter, money, map, warning, people.

Slides du carrousel : `{"kind":"vehicle","vehicle","name"?,"category"?,"best":[2],"rates":[[label,1-5]×3]}`
ou `{"kind":"tip","icon","title","text","photo"?}`.

Véhicules et prix : voir `vehicles.json` (prix du site teddybikesamui.com).

## Règles de contenu

- Anglais simple, ton chaleureux, comme une petite équipe locale.
- Faits autorisés : prix de `vehicles.json`, livraison gratuite (scooters dès 3 jours, voitures dès 4 jours),
  casques et support téléphone offerts, 4,9 sur Google (245+ avis), anglais et français parlés,
  ouvert de 9 h à 19 h, WhatsApp +66 62 418 3134, teddybikesamui.com, activités (motocross, tyrolienne, stand de tir, tour de l'île en voiture).
- Ne jamais inventer d'autres chiffres, promos ou garanties. Ne jamais dire « pas de caution ».
- Varier les sujets chaque semaine (voir `history.md`) et le type de post du vendredi (pub / paysage).
