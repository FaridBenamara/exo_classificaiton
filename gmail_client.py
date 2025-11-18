"""
Client Gmail pour recuperer les emails
"""
import base64
import os
import time
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import config


class GmailClient:
    
    def __init__(self):
        self.service = self._authentifier()
    
    def _authentifier(self):
        creds = None
        
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', config.GMAIL_SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    raise FileNotFoundError("credentials.json manquant")
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', config.GMAIL_SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        return build('gmail', 'v1', credentials=creds)
    
    def recuperer_liste_messages(self, max_messages=None):
        max_retries = 3
        
        for tentative in range(max_retries):
            try:
                if max_messages:
                    results = self.service.users().messages().list(
                        userId='me',
                        maxResults=max_messages
                    ).execute()
                else:
                    results = self.service.users().messages().list(
                        userId='me',
                        maxResults=500
                    ).execute()
                
                messages = results.get('messages', [])
                return [msg['id'] for msg in messages]
                
            except HttpError as e:
                if e.resp.status == 429 and tentative < max_retries - 1:
                    time.sleep(60)
                else:
                    raise
        
        return []
    
    def recuperer_email(self, message_id):
        max_retries = 3
        
        for tentative in range(max_retries):
            try:
                message = self.service.users().messages().get(
                    userId='me',
                    id=message_id,
                    format='full'
                ).execute()
                
                # Extraire le sujet
                headers = message['payload']['headers']
                sujet = ''
                for header in headers:
                    if header['name'] == 'Subject':
                        sujet = header['value']
                        break
                
                # Extraire le contenu
                contenu = self._extraire_contenu(message['payload'])
                
                return {
                    'id': message_id,
                    'sujet': sujet,
                    'contenu': contenu
                }
                
            except HttpError as e:
                if e.resp.status == 429:
                    if tentative < max_retries - 1:
                        wait_time = 2
                        time.sleep(wait_time)
                    else:
                        return None
                else:
                    return None
            except Exception:
                return None
        
        return None
    
    def _extraire_contenu(self, payload):
        contenu = ''
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        contenu += base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                elif part['mimeType'] == 'text/html':
                    data = part['body'].get('data', '')
                    if data and not contenu:
                        contenu += base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                elif 'parts' in part:
                    contenu += self._extraire_contenu(part)
        else:
            data = payload['body'].get('data', '')
            if data:
                contenu += base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        
        return contenu
