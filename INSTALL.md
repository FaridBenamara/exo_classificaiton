# Guide d'installation détaillé

Ce guide vous accompagne pas à pas dans l'installation et la configuration du système de classification de tickets.

## Étape 1 : Prérequis

### Python

Vérifiez que Python 3.10+ est installé :

```bash
python --version
```

Si ce n'est pas le cas, téléchargez-le depuis [python.org](https://www.python.org/downloads/).

### Compte Google

Vous aurez besoin :
- D'un compte Gmail
- D'accès à Google Cloud Console
- De pouvoir créer un Google Sheet

### Compte Groq

Créez un compte gratuit sur [console.groq.com](https://console.groq.com/).

## Étape 2 : Installation du projet

### Cloner le repository

```bash
git clone https://github.com/votre-username/exo_classification.git
cd exo_classification
```

### Installer les dépendances

```bash
pip install -r requirements.txt
```

## Étape 3 : Configuration Google Cloud

### 3.1 Créer un projet

1. Allez sur [Google Cloud Console](https://console.cloud.google.com/)
2. Cliquez sur "Nouveau projet"
3. Donnez un nom à votre projet (ex: "Classification Tickets")
4. Cliquez sur "Créer"

### 3.2 Activer les APIs

1. Dans le menu, allez dans "APIs et services" > "Bibliothèque"
2. Recherchez et activez **Gmail API**
3. Recherchez et activez **Google Sheets API**

### 3.3 Créer des credentials OAuth 2.0

1. Allez dans "APIs et services" > "Identifiants"
2. Cliquez sur "Créer des identifiants" > "ID client OAuth"
3. Configurez l'écran de consentement :
   - Type d'application : Application de bureau
   - Nom : "Classification Tickets"
4. Téléchargez le fichier JSON
5. Renommez-le en `credentials.json`
6. Placez-le à la racine du projet

## Étape 4 : Configuration Groq

### 4.1 Obtenir une clé API

1. Connectez-vous sur [console.groq.com](https://console.groq.com/)
2. Allez dans "API Keys"
3. Cliquez sur "Create API Key"
4. Copiez la clé générée

### 4.2 Vérifier les limites

Par défaut, le plan gratuit offre :
- 1000 requêtes par jour
- Rate limit par minute

## Étape 5 : Créer un Google Sheet

1. Allez sur [Google Sheets](https://sheets.google.com/)
2. Créez un nouveau tableur
3. Copiez l'ID depuis l'URL :
   ```
   https://docs.google.com/spreadsheets/d/[VOTRE_ID_ICI]/edit
   ```

## Étape 6 : Configuration du projet

### 6.1 Créer le fichier .env

```bash
cp env.example .env
```

### 6.2 Éditer le fichier .env

Ouvrez `.env` et remplissez :

```env
GOOGLE_SHEET_ID=copiez_votre_id_ici
GROQ_API_KEY=copiez_votre_cle_ici
```

## Étape 7 : Premier test

### Test avec 1 ticket

```bash
python main.py --test
```

Lors du premier lancement :
1. Une fenêtre de navigateur s'ouvrira
2. Connectez-vous avec votre compte Google
3. Autorisez l'application à accéder à Gmail et Sheets
4. Le système créera automatiquement `token.json` et `token_sheets.json`

### Vérifier le résultat

Ouvrez votre Google Sheet, vous devriez voir :
- 5 onglets (un par catégorie)
- Le ticket test classé dans un onglet
- Les colonnes : Sujet, Urgence, Synthèse

## Étape 8 : Traitement complet

Une fois le test réussi, lancez le traitement complet :

```bash
python main.py
```

Le système va :
1. Récupérer tous les emails de votre boîte
2. Les analyser un par un
3. Les classer dans Google Sheets

## Dépannage

### Erreur "credentials.json manquant"

Assurez-vous que le fichier `credentials.json` est bien à la racine du projet.

### Erreur "Rate limit exceeded"

C'est normal si vous avez fait beaucoup de tests. Attendez quelques minutes.

### Erreur d'authentification

Supprimez les fichiers de token et réessayez :

```bash
rm token.json token_sheets.json
python main.py --test
```

### Le navigateur ne s'ouvre pas

Vérifiez que le port 8080 n'est pas utilisé par une autre application.

## Configuration avancée

### Modifier le délai entre les requêtes

Par défaut : 1 seconde. Pour changer :

```bash
python main.py --delay 2.0
```

### Limiter le nombre de tickets

```bash
python main.py --max-tickets 100
```

### Effacer les données existantes

```bash
python main.py --clear
```

## Prochaines étapes

Une fois l'installation réussie, consultez le [README.md](README.md) pour :
- Comprendre l'architecture
- Explorer les options avancées
- Contribuer au projet

## Support

En cas de problème, ouvrez une issue sur GitHub avec :
- Le message d'erreur complet
- Votre version de Python
- Les étapes que vous avez suivies
