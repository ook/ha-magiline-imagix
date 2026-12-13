# Magiline iMagix — Home Assistant

Intégration *non officielle* pour les coffrets de piscine **Magiline iMagix**
(contrôleur local sur Raspberry Pi, exposant une API HTTP locale sans
authentification sur le port `11000`).

> **Non affilié à Piscines Magiline.** J’aime profondément ma piscine Magiline
> et le système iMagix et son appli sont très chouette, mais… pas d’exposition 
> officielle des données, ce qui me rend très tristre pour des données
> existantes que je produis, qui sont déjà collectées et que je ne peux pas
> récupérer directement. Je n’ai trouvé aucune documentation officielle et 
> Magiline n’a pas annoncé d’évolution dans ce sens: cette intégration a été 
> construite par rétro-ingénierie «soft» de l'API locale du coffret.
> Elle peut donc casser à tout moment si Magiline change les API du firmware.

## Ce que fait cette intégration

Lecture seule (polling HTTP local, par défaut toutes les 60s) :

| Entité | Description |
|---|---|
| `sensor.piscine_imagix_temperature_eau` | Température de l'eau (°C) |
| `sensor.piscine_imagix_temperature_air` | Température de l'air (°C) |
| `binary_sensor.piscine_imagix_filtration` | Filtration en marche (programmée ou forcée à la main) |
| `binary_sensor.piscine_imagix_spotlight` | Spotlight allumé |

**À savoir sur la température de l'eau** : la sonde est placée dans le
coffret de traitement, pas dans le bassin. Filtration coupée, plus d'eau ne
circule devant la sonde — la valeur dérive alors avec la température du
coffret (soleil le jour, refroidissement la nuit) et ne reflète plus le
bassin. Le `sensor` température eau expose donc trois attributs pour s'en
rendre compte :

- `reliable` : `true` si la filtration tourne (donc l'eau circule devant la
  sonde), `false` sinon
- `last_reliable_value` : la dernière valeur mesurée pendant que l'eau
  circulait
- `last_reliable_at` : son horodatage

La valeur affichée par le capteur reste toujours la mesure brute et
instantanée — rien n'est masqué ou remplacé — mais ces attributs permettent
de savoir quand s'y fier, par exemple dans une carte ou une automatisation.

L'entité spotlight n'est créée **que si votre coffret déclare un spotlight
présent** (`spotlight.presence` dans l'API). Pas d'entité fantôme si vous
n'en avez pas.

Le `binary_sensor` spotlight expose aussi deux attributs, décodés depuis la
programmation du coffret :

- `mode` : `auto` (programmé), `forced_off` ou `forced_on`
- `ranges` : plages horaires programmées, ex. `["20:00-21:45", "23:00-23:45"]`

Le `binary_sensor` filtration expose en attributs les mesures de qualité
d'eau **si la sonde correspondante est physiquement présente**
(`pool.inputs.probePh`/`probeOrp`/`probeSalinity` dans l'API — sur
beaucoup d'installations, dont la mienne, aucune de ces sondes n'est
câblée, et ces champs valent `0` en permanence dans l'API sans que ce soit
une vraie mesure) :

- `ph` : pH de l'eau, si sonde présente
- `orp` : potentiel redox en mV, si sonde présente
- `salinity` : salinité en g/L, si sonde présente

Chaque attribut n'apparaît que si sa sonde est détectée — pas de valeur à
`0` trompeuse si vous n'avez pas l'équipement.

## Ce que ne fait PAS cette intégration

**Pas de contrôle (allumer/éteindre le spot, forcer la filtration, etc.).**
Je n’ai pas réussi (pour l’instant) à modifier l’état des composants comme
existants (`POST /api/v1/pool/{id}/spotlight`, `/filtration`, ...), 
vraisemblablement parce que le coffret ignore les commandes tant que son 
**mode local** (fonction de secours du boîtier) n’est pas actif. À 
occasion je tenterais en passant dans ce mode local.

## Prérequis

- Le coffret iMagix doit être joignable en HTTP depuis Home Assistant (même
  réseau local). Notez son adresse IP (visible sur votre box internet, ou
  dans les réglages réseau de l'app Magiline).
- **Aucune authentification n'est requise** — c’est discutable, mais pas
  infamant. Gardez ce port interne à votre réseau : ne le redirigez pas 
  vers internet (des données personnelles sont lisible dessus).

## Installation

### Via HACS (recommandé)

1. HACS → menu ⋮ → **Dépôts personnalisés** → ajoutez l'URL de ce dépôt,
   catégorie **Intégration**.
2. Recherchez « Magiline iMagix » dans HACS et installez.
3. Redémarrez Home Assistant.
4. **Paramètres → Appareils et services → Ajouter une intégration** →
   « Magiline iMagix » → saisissez l'adresse IP du coffret.

### Installation manuelle

1. Copiez `custom_components/magiline_imagix` dans le dossier
   `custom_components` de votre config Home Assistant.
2. Redémarrez Home Assistant.
3. Ajoutez l'intégration comme ci-dessus.

## Configuration

Tout se fait depuis l'interface (config flow) : adresse IP, port (11000 par
défaut). L'intervalle de rafraîchissement se change ensuite depuis les
options de l'intégration.

## Contribuer

Cette intégration ne couvre que ce qui a pu être vérifié sur une seule
installation. Le contrôleur expose beaucoup plus de données (pH, ORP,
chauffage, traitement, alarmes, programmes de filtration...) que je n'utilise
pas actuellement dans l'intégration — les PR pour ajouter des capteurs
supplémentaires sont bienvenues, à condition de rester en lecture seule tant
que la fiabilité de l'écriture n'est pas mieux comprise.

**Avant d'ajouter un accessoire optionnel** (chauffage, traitement, volet,
accessoires génériques, pompes secondaires...) : vérifiez s'il existe un
champ `presence` associé dans l'API (ex. `state.spotlight.presence`,
`state.heater.presence`) et ne créez l'entité que si `presence == true`
(voir `presence_fn` dans `binary_sensor.py`). Beaucoup de ces champs sont
`false` sur la plupart des installations — les exposer sans ce filtre crée
des entités fantômes pour les utilisateurs qui n'ont pas l'accessoire.

**Avant de bumper `version` dans `manifest.json`** : ajoutez une section
correspondante dans [`CHANGELOG.md`](CHANGELOG.md) (`## [x.y.z] - AAAA-MM-JJ`),
écrite simplement, pour quelqu'un qui ne lit pas le code. La release GitHub
automatique va chercher cette section pour écrire ses notes de publication —
sans elle, le workflow de release échoue volontairement plutôt que de
publier une release sans description.

## Auteur

[Thomas Lecavelier](https://github.com/ook) ([@ook](https://github.com/ook))

## Licence

MIT — voir [LICENSE](LICENSE). Réutilisation libre, à condition de conserver
la notice de copyright ci-dessus dans toute copie du code.

## Garantie

Comme le veut la clause standard de la licence MIT :

> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

Autrement dit : ce code est fourni sans la moindre garantie, à utiliser à vos
risques et périls.
