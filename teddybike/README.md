# Teddy Bike Samui – posts automatiques Instagram + Facebook

Dossier séparé des vidéos YouTube : rien ici ne touche aux robots, scripts ou voix d'Hidden Empires.

## Comment ça marche

1. Chaque dimanche, Claude écrit le fichier de la semaine suivante dans `weeks/AAAA-MM-JJ.json` (date du lundi).
2. Le robot GitHub « Teddy Bike - fabriquer et publier » démarre tout seul :
   voix Fenrir (Kokoro) → photos (site + Pixabay) → Reel animé, carrousel, post du vendredi.
3. Les fichiers vont sur la branche `teddybike-media`, puis sont programmés dans Buffer
   (clé `BUFFER_API_KEY_BIKE_2`) sur Instagram, Facebook et TikTok : Reel le lundi, carrousel le mercredi, 2e Reel le vendredi, à 17 h (Koh Samui).
   **Depuis janvier 2027 (demande de Teddy) : 2 vidéos + 1 carrousel par semaine** → `friday` est un Reel (`"kind": "reel"`).

## Format d'une semaine (`weeks/*.json`)

```
{
 "monday": "2026-12-14",
 "theme": "phrase courte",
 "reel": {"voice": "am_fenrir", "speed": 1.05, "scenes": [...5 scènes...], "caption": "..."},
 "carousel": {"eyebrow","title1","title2","subtitle","vehicles":[3 slugs],"photo"?: "...",
              "slides":[3 à 6 slides], "cta":{"eyebrow","title1","title2","text"}, "caption"},
 "friday": {"kind":"reel", "style", "scenes", "voiceover"?, "caption"}   ← NORMAL depuis 2027 : 2e vidéo (même format que "reel",
            voix ElevenLabs à part, fichier voices/<semaine>-friday.mp3 ; style différent du Reel du lundi)
        ancien format image : {"kind":"pub", "vehicle", "eyebrow", "title1", "title2", "second_price":{"label","value"}, "caption"}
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
**Toutes les photos doivent montrer le VRAI lieu de Koh Samui, vérifié à l'œil.** Plus de Pixabay pour les lieux.
- Photothèque vérifiée : `assets/photos/samui/<lieu>.jpg` → `"site:samui/<lieu>"` (auteurs et licences dans `photo_credits.json`).
  Actuellement (toutes en grand et nettes, déc. 2026) : big-buddha, big-buddha-sea, na-muang-waterfall (verticale), silver-beach, silver-beach-view,
  hin-ta-hin-yai, lamai-beach. Photos moyennes (PAS en plein écran, Teddy veut des photos qui donnent envie) : bophut-boats, maenam-beach.
  Toujours choisir les plus belles photos (ciel bleu, eau turquoise, couleurs) ; sinon parler d'un autre lieu.
- **Images NETTES (Teddy y tient)** : photos en grand (2400 px de haut ou plus). `fetch_places.py` ne garde que les photos de 2400 px de large ou plus,
  et `week=places only=_hd` retélécharge en grand celles de `photo_credits.json`. Une photo petite ou floue ne va jamais en plein écran.
- Sujets hors Samui (pas des lieux) : `assets/photos/thailand/<sujet>.jpg` → `"site:thailand/<sujet>"` (pas d'étiquette de lieu, crédit automatique) :
  `red-white-curb` (gros plan vertical d'un trottoir rouge et blanc, Chiang Mai) et `red-white-curb-street` (rue avec trottoirs rouges et blancs, Nong Khai).
- Nouveau lieu : l'ajouter à `places.json`, lancer le robot avec `week=places` (et `only=<lieux>`), regarder les photos candidates
  (branche `teddybike-candidates`), ne garder QUE celles qui montrent vraiment le lieu, les copier dans `assets/photos/samui/` + `photo_credits.json`.
- Crédit obligatoire (licences CC) : `"footnote": "Photo: Auteur, CC BY-SA 3.0"` sur les slides tip, et « 📷 Auteur (licence, Wikimedia Commons) » dans la légende pour la couverture et le vendredi.
- Si aucune vraie photo du lieu : ne pas parler de ce lieu (choisir un autre spot), plutôt qu'une icône ou une photo approchante.
- Un post déjà publié n'est jamais supprimé ni refait par le robot (sécurité dans `publish.py`).

Icônes : helmet, licence, fuel, sun, rain, phone, pin, star, shield, clock, camera, palm, wave, check, truck, key, car, scooter, money, map, warning, people.

Slides du carrousel : `{"kind":"vehicle","vehicle","name"?,"category"?,"best":[2],"rates":[[label,1-5]×3]}`
ou `{"kind":"tip","icon","title","text","photo"?,"vehicle"?}` (`vehicle` = un véhicule en grand quand le conseil n'a pas de photo de lieu).

Véhicules et prix : voir `vehicles.json` (prix du site teddybikesamui.com).

## Styles de Reel (changer CHAQUE semaine, ne jamais refaire le même style deux semaines de suite)

`"style"` dans `reel` : `"motion"` (animation graphique avec voix, format ci-dessus), `"story"` ou `"timer"`.
Rotation conseillée : story → motion → timer → story… (voir la dernière semaine dans `history.md`).
Varier aussi l'histoire racontée : arrivée à Samui, réserver en 10 s, un spot + un véhicule, comparaison, coulisses de la livraison…

### `"story"` et `"timer"` (fichier `templates/reel2.html`) — sans voix, musique + texte à l'écran
```
"reel": {"style": "story", "bg": "site:samui/silver-beach-view", "scenes": [...6 à 9 scènes...], "caption": "..."}
```
Chaque scène a `"dur"` (secondes, 1.8 à 3.4 ; total 16 à 26 s). Texte à l'écran `"text"` : phrase courte (≤ 34 car.), `*mot*` = italique doré.
Ton « histoire » à la 2e personne, une idée par scène (ex. « You just landed in *Koh Samui.* », « You need a *scooter.* »).
- `photo` : `photo` ("site:samui/<lieu>" uniquement), `text`, `vehicle`? (arrive en glissant), `price`? (texte, ex. "400" = prix de vehicles.json), `place`? (nom du lieu), `zoom`? ("in"/"out").
- `phone` : téléphone en 3D qui fait défiler le VRAI site. `page` (voir liste), `from` / `to` = titre de la page (ex. "How it works") ou nombre de pixels ;
  `text`, `stickers`? [≤ 2 × {text ≤ 18 car., icon, gold?}], `flank`? [2 slugs de véhicules de chaque côté], `chat`? (bulle WhatsApp ≤ 34 car.).
  Plusieurs scènes `phone` à la suite = le téléphone reste et seul l'écran change.
- `phones` : 3 téléphones en éventail, `pages` [3 pages], `text` (final « tout sur une page »).
- `vehicle` : véhicule en vedette, `vehicle`, `name`, `price` (nombre), `eyebrow`, `photo`? (floue derrière), `chips`? [≤ 3 × {text, icon}].
- `end` : dernière scène obligatoire, `text`, `vehicle`? (WhatsApp, site et 4,9 ★ sont ajoutés tout seuls).
Style `"timer"` : fond bleu nuit + chrono en haut (« Book a scooter in 10 s? »). Chaque scène a aussi `"label"` (≤ 24 car.) et `"time"` (secondes affichées au début de la scène),
`"stop": true` = le chrono ne bouge pas pendant la scène, `"done": true` = étiquette en vert. Pas de `text` sur les scènes `phone` (l'étiquette le remplace).

Pages du site disponibles (`assets/site/`, titres dans `site.json`) : `home` (titres : "Browse our vehicles", "Rental without the hassle", "Activities",
"Shooting Range", "Zipline", "Private car island tour", "Motocross tour", "How it works", "Frequent questions", "Travelers love the experience", "Your ride is waiting"),
`scooters`, `cars`, `vehicle-<slug>` (ex. `vehicle-yamaha-nmax-155` ; titres "Conditions & documents", "Book this vehicle").

### Voix off ElevenLabs (recommandé pour tous les styles, demande de Teddy)
Chaque scène a `"say"` (1 ou 2 phrases courtes, anglais simple). Avec l'outil ElevenLabs `creative_generate_speech`
(modèle `eleven_multilingual_v2`, voix Liam `TX3LPaxmHKxFdv7VOQHJ`, 1 seule prise), génère TOUT le texte d'un coup, une phrase de scène par ligne,
puis `creative_get_flow_run_status` donne le lien et les mots. Mets dans `reel` :
`"voiceover": {"url": <download_url>, "url2": <fallback_download_url>, "words": [{"text","start","end"} pour chaque mot de type "word"]}`.
Le robot télécharge le fichier (gardé dans `voices/<semaine>.mp3`), et chaque scène dure le temps de sa phrase (au moins `"dur"`, 2,6 s par défaut).
Le nombre de mots de tous les `say` doit être égal au nombre de mots renvoyés (écrire les nombres en chiffres comme dans le texte envoyé).
Sans `voiceover`, la voix Kokoro du robot est utilisée. Bruitages discrets : la voix passe avant tout.

### Effets (déc. 2026, `templates/fx.js`)
Tous les Reels : photos étalonnées (couleurs chaudes, plus de lumière), grain de film, fuites de lumière, rayons de soleil et poussières lumineuses.
Style story/timer : texte qui monte mot par mot avec soulignement doré, transitions variées (zoom, filé, cercle, glissé, flash), PAS de barres en haut (Teddy n'aime pas),
reflet qui passe sur l'écran du téléphone et sur la pastille de prix. Champ optionnel `"tr"` sur une scène pour forcer sa transition.

## Images (carrousel et vendredi)

La couverture du carrousel montre UN seul véhicule (le 1er de "vehicles"). Les slides véhicule, la couverture, la dernière slide et la pub du vendredi mettent automatiquement une vraie photo de Samui derrière
(elle change chaque semaine, crédit ajouté tout seul). On peut forcer la photo avec `"photo": "site:samui/<lieu>"` sur une slide, la couverture ou la pub.
Les slides tip avec photo sont en plein écran : choisir une photo "site:samui/<lieu>" qui montre vraiment le sujet.

## Règles de contenu

- Anglais simple, ton chaleureux, comme une petite équipe locale.
- Faits autorisés : prix de `vehicles.json` (flyer de déc. 2026 : scooters dès 250 ฿/jour, voitures dès 1 100 ฿/jour ; plus de Suzuki Swift ni de Mazda 2), livraison gratuite (scooters dès 3 jours, voitures dès 4 jours),
  casques et support téléphone offerts, 4,9 sur Google (245+ avis), anglais et français parlés,
  ouvert de 9 h à 19 h, WhatsApp +66 62 418 3134, teddybikesamui.com, activités (motocross, tyrolienne, stand de tir, tour de l'île en voiture).
- Faits du site et du flyer : assistance en moins d'une heure en cas de problème (WhatsApp), paiement à la livraison (cash, PromptPay, Revolut, Wise),
  caution 2 000 ฿ remboursable OU passeport au choix, permis international (catégorie moto pour les scooters) + passeport, véhicules entretenus,
  retrait possible à Bophut. Flyer : Honda Click 160 (400 ฿) et Honda CRF 300 (1 000 ฿) existent aussi, mais pas de photo : les citer seulement dans le texte.
- Trottoirs (vérifié, The Nation / Pattaya Mail) : rouge et blanc = interdit de s'arrêter et de se garer ; jaune et blanc = arrêt rapide seulement, pas de stationnement ;
  noir et blanc = stationnement autorisé. Teddy : sur le rouge et blanc, la police peut bloquer le scooter et il faut payer une amende (ne pas donner de montant).
- Couverture du carrousel : 1 seul véhicule (le 1er de "vehicles"), jamais de véhicules superposés. Pas de barres en haut des Reels.
- Livraison : dire « to your hotel or villa », sans promettre une zone (le flyer dit Bophut, Lamai, Maenam).
- Ne jamais inventer d'autres chiffres, promos ou garanties. Ne jamais dire « pas de caution ».
- Varier les sujets chaque semaine (voir `history.md`) et le type de post du vendredi (pub / paysage).
