import requests
import json
from config import Config

class AIService:
    def __init__(self):
        self.api_url = Config.OLLAMA_API_URL
        self.model = Config.OLLAMA_MODEL
    
    def generate_cover_letter(self, cv_text, job_description, company_name="", position_title=""):
        """Génère une lettre de motivation avec Ollama"""
        
        # Construction du prompt
        prompt = f"""Tu es un assistant professionnel spécialisé dans la rédaction de lettres de motivation.

Voici le CV du candidat:
{cv_text}

Voici l'offre d'emploi:
Entreprise: {company_name}
Poste: {position_title}
Description: {job_description}

Mission: Rédige une lettre de motivation professionnelle de 250-300 mots qui:
1. Met en avant les compétences du CV pertinentes pour ce poste
2. Montre l'adéquation entre le profil et l'offre
3. Utilise un ton professionnel mais engageant
4. Commence par "Madame, Monsieur,"
5. Se termine par une formule de politesse appropriée

Lettre de motivation:"""

        try:
            # Appel à l'API Ollama
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9
                }
            }
            
            print("🤖 Génération en cours avec Ollama...")
            response = requests.post(self.api_url, json=payload, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '')
                print("✅ Lettre générée avec succès")
                return generated_text
            else:
                print(f"❌ Erreur Ollama: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur de connexion à Ollama: {e}")
            return None
    
    def test_connection(self):
        """Teste la connexion à Ollama"""
        try:
            test_payload = {
                "model": self.model,
                "prompt": "Hello",
                "stream": False
            }
            response = requests.post(self.api_url, json=test_payload, timeout=10)
            return response.status_code == 200
        except:
            return False