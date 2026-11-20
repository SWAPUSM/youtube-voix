# youtube-voix

Fabrique gratuitement la voix off des vidéos YouTube avec Kokoro (voix IA open source, licence Apache 2.0).

## Comment ça marche

1. Un script en anglais est déposé dans le dossier `scripts/` (fichier `.txt`).
2. GitHub lance tout seul l'action « Fabriquer la voix ».
3. Quelques minutes plus tard, le fichier MP3 apparaît dans le dossier `audio/`, avec le même nom.

Une ligne vide entre deux paragraphes donne une petite pause dans la voix.

## Refaire un audio ou changer de voix

Onglet **Actions** → **Fabriquer la voix** → **Run workflow**, puis indiquer le nom du script (ex. `test`) et la voix.

Voix conseillées : `am_michael` (par défaut), `am_fenrir`, `af_heart`, `af_bella`.
