"""
Analyse des tickets avec Groq
"""
import json
import re
import time
import groq
from groq import Groq
import config


class TicketAnalyzer:
    
    def __init__(self):
        if not config.GROQ_API_KEY:
            raise ValueError("Cle API Groq manquante")
        
        self.client = Groq(api_key=config.GROQ_API_KEY)
        self.schema = self._creer_schema()
    
    def _creer_schema(self):
        return {
            "type": "json_schema",
            "json_schema": {
                "name": "ticket_classification",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "categorie": {
                            "type": "string",
                            "enum": config.CATEGORIES
                        },
                        "urgence": {
                            "type": "string",
                            "enum": config.URGENCE_LEVELS
                        },
                        "synthese": {
                            "type": "string",
                            "description": "Resume court du ticket entre 100 et 150 caracteres"
                        }
                    },
                    "required": ["categorie", "urgence", "synthese"],
                    "additionalProperties": False
                }
            }
        }
    
    def analyser_ticket(self, sujet, contenu):
        prompt = self._creer_prompt(sujet, contenu)
        
        max_tentatives = 3
        
        for tentative in range(max_tentatives):
            try:
                response = self.client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "system",
                            "content": self._get_system_prompt()
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0,
                    max_tokens=200,
                    response_format=self.schema
                )
                
                # Parser la reponse JSON
                contenu_reponse = response.choices[0].message.content
                data = json.loads(contenu_reponse)
                
                return {
                    'categorie': data['categorie'],
                    'urgence': data['urgence'],
                    'synthese': data['synthese']
                }
                
            except groq.RateLimitError as e:
                if tentative < max_tentatives - 1:
                    temps_attente = 65
                    try:
                        match = re.search(r'try again in ([\d.]+)s', str(e))
                        if match:
                            temps_attente = float(match.group(1)) + 3
                    except:
                        pass
                    time.sleep(temps_attente)
                else:
                    raise
            
            except Exception:
                if tentative < max_tentatives - 1:
                    time.sleep(2)
                else:
                    return {
                        'categorie': 'Demande de support utilisateur',
                        'urgence': 'Faible',
                        'synthese': f"Erreur: {sujet[:100]}"
                    }
    
    def _get_system_prompt(self):
        return """Tu es un assistant qui classifie les tickets de support informatique.

Categorise chaque ticket dans une de ces categories:
- Probleme technique informatique
- Demande administrative
- Probleme d'acces / authentification
- Demande de support utilisateur
- Bug ou dysfonctionnement d'un service

Evalue l'urgence reelle basee sur l'impact, pas sur le ton:
- Anodine
- Faible
- Moderee
- Elevee
- Critique

Cree un resume clair entre 100 et 150 caracteres."""
    
    def _creer_prompt(self, sujet, contenu):
        contenu_propre = self._nettoyer_texte(contenu[:800])
        
        return f"""Sujet: {sujet}

Contenu: {contenu_propre}

Classifie ce ticket."""
    
    def _nettoyer_texte(self, texte):
        texte = re.sub(r'<[^>]+>', '', texte)
        texte = re.sub(r'http[s]?://[^\s]+', '[URL]', texte)
        texte = re.sub(r'\S+@\S+', '[EMAIL]', texte)
        texte = re.sub(r'\s+', ' ', texte)
        return texte.strip()
