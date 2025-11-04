from flask import Flask, render_template, request, jsonify
import os
from sparkpost import SparkPost

app = Flask(__name__)

@app.after_request
def add_header(response):
    response.cache_control.no_store = True
    response.cache_control.no_cache = True
    response.cache_control.must_revalidate = True
    response.cache_control.max_age = 0
    return response

# La clé API doit être configurée dans les variables d'environnement de Replit
# Allez dans Tools → Secrets et ajoutez : SPARKPOST_API_KEY = votre_clé_ici

def get_recipients():
    """Lire la liste des destinataires depuis le fichier"""
    try:
        with open('recipients.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
            return [line.strip() for line in lines if line.strip() and not line.startswith('#')]
    except FileNotFoundError:
        return []

def get_html_template():
    """Lire le template HTML depuis le fichier"""
    try:
        with open('template.html', 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"📄 Template HTML lu ({len(content)} caractères)")
            print(f"📄 Premiers 100 caractères: {content[:100]}")
            return content
    except FileNotFoundError:
        print("❌ Fichier template.html non trouvé")
        return '<h1>Email depuis Replit</h1><p>Contenu par défaut</p>'
    except Exception as e:
        print(f"❌ Erreur lecture template: {str(e)}")
        return '<h1>Email depuis Replit</h1><p>Contenu par défaut</p>'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send', methods=['POST'])
def send_email():
    try:
        data = request.get_json()
        display_name = data.get('display_name', '')
        from_email = data.get('from')
        reply_to = data.get('reply_to', '')
        subject = data.get('subject')
        
        if not from_email or not subject:
            return jsonify({'success': False, 'error': 'Email d\'envoi et sujet requis'})
        
        recipients = get_recipients()
        if not recipients:
            return jsonify({'success': False, 'error': 'Aucun destinataire trouvé dans recipients.txt'})
        
        html_content = get_html_template()
        
        # OBLIGATOIRE : La clé API doit être dans les variables d'environnement
        api_key = os.getenv('SPARKPOST_API_KEY')
        if not api_key:
            return jsonify({
                'success': False, 
                'error': 'Clé API SparkPost manquante. Configurez SPARKPOST_API_KEY dans Replit → Tools → Secrets'
            })
        
        success_count = 0
        error_count = 0
        
        # Initialiser le client SparkPost
        sp = SparkPost(api_key)
        
        # Formater l'email d'envoi avec le nom d'affichage
        from_field = f'"{display_name}" <{from_email}>' if display_name else from_email
        
        for recipient in recipients:
            try:
                # Préparer les paramètres pour SparkPost
                send_params = {
                    'recipients': [recipient],
                    'html': html_content,
                    'from_email': from_field,
                    'subject': subject,
                    'track_opens': True,
                    'track_clicks': True
                }
                
                # Ajouter reply_to si fourni
                if reply_to:
                    send_params['reply_to'] = reply_to
                
                # Envoyer l'email via SparkPost
                response = sp.transmissions.send(**send_params)
                
                print(f"✅ Email envoyé à {recipient}")
                success_count += 1
                    
            except Exception as e:
                print(f"❌ Erreur pour {recipient}: {str(e)}")
                error_count += 1
        
        message = f"Envoi terminé: {success_count} succès, {error_count} erreurs"
        return jsonify({'success': True, 'message': message})
        
    except Exception as e:
        return jsonify({'success': False, 'error': f'Erreur serveur: {str(e)}'})

if __name__ == '__main__':
    recipients = get_recipients()
    print(f"🚀 Serveur démarré sur Replit")
    print(f"📧 Destinataires: {len(recipients)}")
    
    # Vérifier que la clé API est configurée
    api_key = os.getenv('SPARKPOST_API_KEY')
    if api_key:
        print(f"🔑 Clé API SparkPost: {api_key[:10]}... (configurée)")
    else:
        print("⚠️  ATTENTION: Clé API non configurée!")
        print("   Configurez SPARKPOST_API_KEY dans Replit → Tools → Secrets")
    
    # Configuration spéciale pour Replit
    app.run(host='0.0.0.0', port=5000, debug=False) 