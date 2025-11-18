"""
Classification automatique des tickets
Gmail -> Groq -> Google Sheets
"""
import sys
import time
import argparse
from gmail_client import GmailClient
from ticket_analyzer import TicketAnalyzer
from sheets_client import SheetsClient
import config


def main():
    # Arguments en ligne de commande
    parser = argparse.ArgumentParser(
        description='Systeme de classification automatique de tickets'
    )
    parser.add_argument(
        '--max-tickets',
        type=int,
        default=None,
        help='Nombre maximum de tickets a traiter'
    )
    parser.add_argument(
        '--clear',
        action='store_true',
        help='Effacer les donnees existantes avant de commencer'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Mode test avec 1 ticket'
    )
    
    args = parser.parse_args()
    
    # Mode test
    if args.test:
        args.max_tickets = 1
        print("MODE TEST - 1 ticket\n")
    
    try:
        # Initialisation
        gmail = GmailClient()
        analyzer = TicketAnalyzer()
        sheets = SheetsClient(config.GOOGLE_SHEET_ID)
        
        sheets.initialiser_structure()
        
        if args.clear:
            for categorie in config.CATEGORIES:
                sheets.effacer_donnees(categorie)
        
        # Recuperer la liste des messages
        message_ids = gmail.recuperer_liste_messages(max_messages=args.max_tickets)
        
        if not message_ids:
            return
        
        print(f"\n{len(message_ids)} tickets a traiter\n")
        
        # Statistiques
        stats = {cat: [] for cat in config.CATEGORIES}
        temps_debut = time.time()
        tickets_traites = 0
        
        # Traiter chaque message
        for i, msg_id in enumerate(message_ids, 1):
            try:
                email = gmail.recuperer_email(msg_id)
                if not email:
                    continue
                
                resultat = analyzer.analyser_ticket(email['sujet'], email['contenu'])
                
                ticket_data = {
                    'sujet': email['sujet'],
                    'urgence': resultat['urgence'],
                    'synthese': resultat['synthese']
                }
                
                sheets.ecrire_ticket(resultat['categorie'], ticket_data)
                stats[resultat['categorie']].append(ticket_data)
                tickets_traites += 1
                
                print(f"[{i}/{len(message_ids)}] {resultat['categorie']} - {resultat['urgence']}")
                
                if i < len(message_ids):
                    time.sleep(1)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[{i}/{len(message_ids)}] Erreur: {e}")
                continue
        
        # Resume
        temps_total = time.time() - temps_debut
        print(f"\n{tickets_traites}/{len(message_ids)} tickets traites en {temps_total:.0f}s")
        
        # Stats par categorie
        for categorie, tickets in stats.items():
            if tickets:
                print(f"  {categorie}: {len(tickets)}")
        
        print(f"\nhttps://docs.google.com/spreadsheets/d/{config.GOOGLE_SHEET_ID}")
        
    except FileNotFoundError as e:
        print(f"Erreur: {e}")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\nInterrompu")
        sys.exit(0)
    
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
