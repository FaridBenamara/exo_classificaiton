"""
Client Google Sheets pour ecrire les resultats
"""
import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import config


class SheetsClient:
    
    def __init__(self, sheet_id):
        self.sheet_id = sheet_id
        self.service = self._authentifier()
    
    def _authentifier(self):
        creds = None
        
        if os.path.exists('token_sheets.json'):
            creds = Credentials.from_authorized_user_file('token_sheets.json', config.SHEETS_SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    raise FileNotFoundError("credentials.json manquant")
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', config.SHEETS_SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open('token_sheets.json', 'w') as token:
                token.write(creds.to_json())
        
        return build('sheets', 'v4', credentials=creds)
    
    def initialiser_structure(self):
        try:
            # Récupérer les onglets existants
            sheet_metadata = self.service.spreadsheets().get(
                spreadsheetId=self.sheet_id
            ).execute()
            
            onglets_existants = [sheet['properties']['title'] 
                                for sheet in sheet_metadata.get('sheets', [])]
            
            # Créer les onglets manquants
            requests = []
            for categorie in config.CATEGORIES:
                if categorie not in onglets_existants:
                    requests.append({
                        'addSheet': {
                            'properties': {
                                'title': categorie
                            }
                        }
                    })
            
            if requests:
                self.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.sheet_id,
                    body={'requests': requests}
                ).execute()
            
            for categorie in config.CATEGORIES:
                self._ajouter_entetes(categorie)
            
        except Exception:
            pass
    
    def _ajouter_entetes(self, nom_onglet):
        entetes = [['Sujet', 'Urgence', 'Synthèse']]
        
        try:
            # Vérifier si les en-têtes existent déjà
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheet_id,
                range=f"{nom_onglet}!A1:C1"
            ).execute()
            
            if not result.get('values'):
                # Ajouter les en-têtes
                self.service.spreadsheets().values().update(
                    spreadsheetId=self.sheet_id,
                    range=f"{nom_onglet}!A1:C1",
                    valueInputOption='RAW',
                    body={'values': entetes}
                ).execute()
                
                # Formater les en-têtes (gras)
                self._formater_entetes(nom_onglet)
                
        except Exception:
            pass
    
    def _formater_entetes(self, nom_onglet):
        try:
            # Récupérer l'ID de l'onglet
            sheet_metadata = self.service.spreadsheets().get(
                spreadsheetId=self.sheet_id
            ).execute()
            
            sheet_id = None
            for sheet in sheet_metadata.get('sheets', []):
                if sheet['properties']['title'] == nom_onglet:
                    sheet_id = sheet['properties']['sheetId']
                    break
            
            if sheet_id is not None:
                requests = [{
                    'repeatCell': {
                        'range': {
                            'sheetId': sheet_id,
                            'startRowIndex': 0,
                            'endRowIndex': 1
                        },
                        'cell': {
                            'userEnteredFormat': {
                                'textFormat': {
                                    'bold': True
                                }
                            }
                        },
                        'fields': 'userEnteredFormat.textFormat.bold'
                    }
                }]
                
                self.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.sheet_id,
                    body={'requests': requests}
                ).execute()
                
        except Exception:
            pass
    
    def effacer_donnees(self, nom_onglet):
        try:
            self.service.spreadsheets().values().clear(
                spreadsheetId=self.sheet_id,
                range=f"{nom_onglet}!A2:Z"
            ).execute()
        except Exception:
            pass
    
    def ecrire_ticket(self, nom_onglet, ticket):
        try:
            # Preparer les donnees
            valeurs = [[ticket['sujet'], ticket['urgence'], ticket['synthese']]]
            
            # Ecrire les donnees
            self.service.spreadsheets().values().append(
                spreadsheetId=self.sheet_id,
                range=f"{nom_onglet}!A2",
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body={'values': valeurs}
            ).execute()
            
        except Exception:
            pass
