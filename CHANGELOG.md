# Changelog

Ce qui change à chaque version, expliqué simplement — pas besoin de lire le
code ou l'historique Git pour savoir si une mise à jour vous concerne.

## [0.1.6] - 2026-12-13

- Quand vous forcez la filtration à la main (depuis l'appli ou le
  coffret), Home Assistant la voyait « arrêtée ». Elle est maintenant bien
  vue « en marche », et la température d'eau est considérée comme fiable
  pendant ce temps, comme lors d'une filtration programmée.

## [0.1.5] - 2026-08-11

- La sonde de température d'eau est placée dans le coffret de traitement,
  pas dans le bassin : filtration coupée, sa lecture dérive et ne
  correspond plus vraiment à l'eau du bassin. Le capteur température eau
  affiche maintenant un attribut `reliable` (fiable ou non), ainsi que la
  dernière valeur et l'heure de la dernière mesure prise pendant que l'eau
  circulait encore.

## [0.1.4] - 2026-08-11

- Les notes de publication (ce que vous lisez ici) sont maintenant écrites à
  la main, en français, plutôt que de simplement renvoyer vers l'historique
  des commits. Aucun changement de fonctionnement de l'intégration elle-même.

## [0.1.3] - 2026-08-11

- Si votre piscine a une sonde de **pH**, de **redox (ORP)** ou de
  **salinité**, ces mesures apparaissent désormais automatiquement en
  complément de l'information « Filtration » dans Home Assistant.
- Si vous n'avez pas ces sondes, rien ne change pour vous — elles
  n'apparaissent que si le coffret confirme qu'elles sont branchées.

## [0.1.2] - 2026-08-11

- Si votre piscine n'a **pas** de spot lumineux, l'intégration ne crée plus
  une entité « Spotlight » inutile qui serait éternellement éteinte dans
  votre tableau de bord.

## [0.1.1] - 2026-08-11

- Corrections techniques pour que l'intégration soit correctement reconnue
  et validée par HACS. Aucun changement visible pour vous.

## [0.1.0] - 2026-08-11

- Première version publique : suivi de la température de l'eau, de la
  température de l'air, de l'état de la filtration (marche/arrêt) et de
  l'état du spot (allumé/éteint), directement dans Home Assistant.
