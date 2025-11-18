# Système de Classification Automatique de Tickets

Un système intelligent qui lit automatiquement les emails depuis Gmail, les analyse avec l'IA (Groq), et les classe dans Google Sheets par catégorie et niveau d'urgence.

## Architecture

```
Gmail API → Groq LLM → Google Sheets API
```

Le système traite chaque ticket de manière séquentielle :

1. Lecture d'un email depuis Gmail
2. Analyse et classification avec Groq (GPT-OSS-20B)
3. Écriture dans Google Sheets
4. Passage au ticket suivant

## Catégories de tickets

1. Problème technique informatique
2. Demande administrative
3. Problème d'accès / authentification
4. Demande de support utilisateur
5. Bug ou dysfonctionnement d'un service

## Niveaux d'urgence

1. Critique
2. Élevée
3. Modérée
4. Faible
5. Anodine

## Installation

### 1. Prérequis

- Python 3.10 ou supérieur
- Un compte Google (Gmail + Google Sheets)
- Un compte Groq avec une clé API

### 2. Cloner le repository

```bash
git clone https://github.com/votre-username/exo_classification.git
cd exo_classification
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configuration

#### a) Créer le fichier `.env`

Copiez le fichier `env.example` en `.env` et remplissez vos informations :

```bash
cp env.example .env
```

Éditez `.env` :

```env
GOOGLE_SHEET_ID=votre_id_de_sheet
GROQ_API_KEY=votre_cle_groq
```

#### b) Configurer l'API Gmail

1. Allez sur [Google Cloud Console](https://console.cloud.google.com/)
2. Créez un nouveau projet
3. Activez Gmail API et Google Sheets API
4. Créez des credentials OAuth 2.0
5. Téléchargez le fichier JSON et renommez-le `credentials.json`
6. Placez-le à la racine du projet

#### c) Obtenir une clé Groq

1. Créez un compte sur [Groq](https://console.groq.com/)
2. Générez une clé API
3. Ajoutez-la dans le fichier `.env`

#### d) Créer un Google Sheet

1. Créez un nouveau Google Sheet
2. Copiez l'ID depuis l'URL (entre `/d/` et `/edit`)
3. Ajoutez-le dans le fichier `.env`

## Utilisation

### Mode test (1 ticket)

```bash
python main.py --test
```

### Traiter tous les tickets

```bash
python main.py
```

### Traiter un nombre limité de tickets

```bash
python main.py --max-tickets 50
```

### Effacer les données existantes avant de commencer

```bash
python main.py --clear
```

## Structure du projet

```
exo_classification/
├── main.py              # Script principal
├── config.py            # Configuration
├── gmail_client.py      # Client Gmail API
├── ticket_analyzer.py   # Analyseur IA (Groq)
├── sheets_client.py     # Client Google Sheets API
├── requirements.txt     # Dépendances Python
├── .env                 # Variables d'environnement (à créer)
├── .gitignore          # Fichiers ignorés par Git
└── README.md           # Ce fichier
```

## Fonctionnement technique

### Structured Output

Le système utilise le "structured output" de Groq pour garantir des réponses au format JSON strict :

```json
{
  "categorie": "Problème technique informatique",
  "urgence": "Élevée",
  "synthese": "Problème de connexion au serveur depuis ce matin"
}
```

### Gestion des rate limits

Le système gère automatiquement les rate limits de Gmail et Groq :

- Retry automatique avec attente
- Délais configurables entre les requêtes
- Traitement séquentiel pour éviter la surcharge

### Temperature = 0

La température est configurée à 0 pour garantir des résultats déterministes et cohérents.

## Performances

- **Vitesse** : ~2-3 secondes par ticket
- **Précision** : Classification basée sur GPT-OSS-20B
- **Fiabilité** : Retry automatique en cas d'erreur
