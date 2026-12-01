# OpenCTI Connector – Offensive.Agency

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Connector **EXTERNAL_IMPORT** pour [OpenCTI](https://github.com/OpenCTI-Platform/opencti) qui importe le feed STIX 2.1 public d’[offensive.agency](https://www.offensive.agency).

Le feed recense des adresses IP hébergeant des **consoles d’agents offensifs exposés** (ARTEX, CyberStrikeAI, PentAGI, HexStrike AI, etc.). Chaque IP est représentée par un Indicator lié à un ou plusieurs objets Tool.

## Fonctionnalités

- Import du bundle STIX 2.1 complet (`/api/v1/feeds/stix.json`)
- Planification configurable (par défaut toutes les 24 h)
- Support **ETag** pour éviter les téléchargements inutiles
- Dédoublonnage natif OpenCTI via les STIX IDs (`update=True`)
- Aucune authentification requise sur l’API offensive.agency
- Suivi des works dans l’interface OpenCTI
- Déploiement Docker prêt

## Installation

### Prérequis

- OpenCTI ≥ 6.x
- Un utilisateur dédié dans le groupe **Connectors** avec un token API généré

### Déploiement Docker (recommandé)

1. Clone le repository :

```bash
git clone https://github.com/celuiquelonappelletheo/Opencti-connector-offensive_agency.git
cd Opencti-connector-offensive_agency
```

2. Construis l’image :

```bash
docker build -t opencti/connector-offensive-agency:latest .
```

3. Ajoute le service dans ton `docker-compose.yml` OpenCTI :

```yaml
connector-offensive-agency:
  image: opencti/connector-offensive-agency:latest
  environment:
    - OPENCTI_URL=http://opencti:8080
    - OPENCTI_TOKEN=ChangeMe
    - CONNECTOR_ID=ChangeMe          # UUID v4 unique
    - CONNECTOR_NAME=Offensive.Agency
    - CONNECTOR_SCOPE=identity,tool,indicator,relationship
    - CONNECTOR_LOG_LEVEL=info
    - CONNECTOR_DURATION_PERIOD=P1D  # Toutes les 24h
    - CONNECTOR_CONFIDENCE_LEVEL=60
  restart: unless-stopped
  depends_on:
    - opencti
```

4. Lance le connector :

```bash
docker compose up -d connector-offensive-agency
```

### Lancement manuel

```bash
cd src
pip install -r ../requirements.txt
export OPENCTI_URL=http://localhost:8080
export OPENCTI_TOKEN=your-token
export CONNECTOR_ID=$(uuidgen)
python main.py
```

## Variables d’environnement

| Variable | Obligatoire | Défaut | Description |
|----------|-------------|--------|-------------|
| `OPENCTI_URL` | Oui | - | URL de ton instance OpenCTI |
| `OPENCTI_TOKEN` | Oui | - | Token API de l’utilisateur connector |
| `CONNECTOR_ID` | Oui | - | UUID unique du connector (ne pas changer) |
| `CONNECTOR_NAME` | Non | Offensive.Agency | Nom affiché dans OpenCTI |
| `CONNECTOR_SCOPE` | Non | identity,tool,indicator,relationship | Types d’objets importés |
| `CONNECTOR_LOG_LEVEL` | Non | info | Niveau de log (`debug`, `info`, `warning`, `error`) |
| `CONNECTOR_DURATION_PERIOD` | Non | P1D | Intervalle ISO 8601 (`P1D` = 24h, `PT12H` = 12h) |
| `CONNECTOR_CONFIDENCE_LEVEL` | Non | 60 | Niveau de confiance des objets (0-100) |
| `OFFENSIVE_AGENCY_URL` | Non | https://www.offensive.agency/api/v1/feeds/stix.json | URL du feed STIX |
| `OFFENSIVE_AGENCY_TIMEOUT` | Non | 180 | Timeout en secondes pour le téléchargement |
| `OPENCTI_SSL_VERIFY` | Non | true | Vérification du certificat SSL OpenCTI |

## Dédoublonnage

OpenCTI gère nativement le dédoublonnage grâce aux **STIX IDs déterministes** générés par offensive.agency.

Le connector envoie le bundle avec `update=True` :
- Nouvel objet → création
- Objet existant (même STIX ID) → mise à jour

Aucun doublon n’est créé même en cas de ré-exécution quotidienne.

## Notes

- Les données sont mises à jour une fois par jour côté offensive.agency → un intervalle de **24h** est idéal.
- Le feed exclut déjà les CDN fronts pour limiter les faux positifs.
- Les indicateurs sont de type `anomalous-activity` et portent des labels du type `agent:artex`.

## Licence

MIT
