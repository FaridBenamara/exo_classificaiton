"""
Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

# Catégories de tickets
CATEGORIES = [
    "Problème technique informatique",
    "Demande administrative",
    "Problème d'accès / authentification",
    "Demande de support utilisateur",
    "Bug ou dysfonctionnement d'un service"
]

# Niveaux d'urgence
URGENCE_LEVELS = [
    "Anodine",
    "Faible",
    "Modérée",
    "Élevée",
    "Critique"
]

# Scopes pour les APIs Google
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
SHEETS_SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
