from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
import docx
import io
from database import Database
from ai_service import AIService
from config import Config
from rag_service import RAGService

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialisation
db = Database()
ai_service = AIService()
rag_service = RAGService()

# ========================
# FONCTIONS UTILITAIRES
# ========================

def extract_text_from_pdf(file):
    """Extrait le texte d'un PDF"""
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        print(f"Erreur extraction PDF: {e}")
        return None

def extract_text_from_docx(file):
    """Extrait le texte d'un DOCX"""
    try:
        doc = docx.Document(file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    except Exception as e:
        print(f"Erreur extraction DOCX: {e}")
        return None

def extract_text_from_file(file):
    """Extrait le texte selon le type de fichier"""
    filename = file.filename.lower()
    
    if filename.endswith('.pdf'):
        return extract_text_from_pdf(file)
    elif filename.endswith('.docx'):
        return extract_text_from_docx(file)
    elif filename.endswith('.txt'):
        return file.read().decode('utf-8')
    else:
        return None

# ========================
# ROUTES API
# ========================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Vérifie que l'API fonctionne"""
    ollama_status = ai_service.test_connection()
    return jsonify({
        'status': 'ok',
        'database': 'connected',
        'ollama': 'connected' if ollama_status else 'disconnected'
    })

@app.route('/api/upload-cv', methods=['POST'])
def upload_cv():
    """Upload et stocke un CV avec RAG"""
    try:
        # Récupère le fichier
        if 'cv_file' not in request.files:
            return jsonify({'error': 'Aucun fichier fourni'}), 400
        
        file = request.files['cv_file']
        if file.filename == '':
            return jsonify({'error': 'Nom de fichier vide'}), 400
        
        # Extrait le texte
        cv_text = extract_text_from_file(file)
        if not cv_text:
            return jsonify({'error': 'Impossible d\'extraire le texte'}), 400
        
        # Stocke dans la DB (user_id = 1 pour simplifier)
        query = "INSERT INTO cvs (user_id, cv_text, filename) VALUES (%s, %s, %s)"
        cv_id = db.execute_query(query, (1, cv_text, file.filename))
        
        if cv_id:
            # Ajoute au système RAG
            rag_success = rag_service.add_cv_to_rag(cv_id, cv_text)
            
            return jsonify({
                'success': True,
                'cv_id': cv_id,
                'message': 'CV uploadé avec succès',
                'preview': cv_text[:200] + '...',
                'rag_indexed': rag_success
            })
        else:
            return jsonify({'error': 'Erreur de sauvegarde'}), 500
            
    except Exception as e:
        print(f"Erreur upload CV: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-job', methods=['POST'])
def save_job():
    """Sauvegarde une offre d'emploi avec RAG"""
    try:
        data = request.json
        job_description = data.get('job_description', '')
        company_name = data.get('company_name', '')
        position_title = data.get('position_title', '')
        
        if not job_description:
            return jsonify({'error': 'Description manquante'}), 400
        
        query = """INSERT INTO job_posts (user_id, job_description, company_name, position_title) 
                   VALUES (%s, %s, %s, %s)"""
        job_id = db.execute_query(query, (1, job_description, company_name, position_title))
        
        if job_id:
            # Ajoute au système RAG
            rag_success = rag_service.add_job_to_rag(job_id, job_description)
            
            return jsonify({
                'success': True,
                'job_id': job_id,
                'message': 'Offre enregistrée',
                'rag_indexed': rag_success
            })
        else:
            return jsonify({'error': 'Erreur de sauvegarde'}), 500
            
    except Exception as e:
        print(f"Erreur save job: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-letter', methods=['POST'])
def generate_letter():
    """Génère une lettre de motivation avec RAG"""
    try:
        data = request.json
        cv_id = data.get('cv_id')
        job_id = data.get('job_id')
        
        if not cv_id or not job_id:
            return jsonify({'error': 'CV ou offre manquant'}), 400
        
        # Récupère le CV complet
        cv_query = "SELECT cv_text FROM cvs WHERE id = %s"
        cv_result = db.fetch_query(cv_query, (cv_id,))
        if not cv_result:
            return jsonify({'error': 'CV non trouvé'}), 404
        
        # Récupère l'offre
        job_query = "SELECT job_description, company_name, position_title FROM job_posts WHERE id = %s"
        job_result = db.fetch_query(job_query, (job_id,))
        if not job_result:
            return jsonify({'error': 'Offre non trouvée'}), 404
        
        cv_text = cv_result[0]['cv_text']
        job_description = job_result[0]['job_description']
        company_name = job_result[0]['company_name']
        position_title = job_result[0]['position_title']
        
        # RAG: Trouve les chunks pertinents du CV
        print("Recherche des compétences pertinentes avec RAG...")
        relevant_chunks = rag_service.find_relevant_cv_chunks(
            job_description, cv_id, top_k=3
        )
        
        # Calcule le score de matching
        match_score = rag_service.calculate_match_score(cv_id, job_id)
        print(f"Score de compatibilité: {match_score}%")
        
        # Construit le contexte enrichi
        if relevant_chunks:
            enriched_cv = f"""CV complet:
{cv_text}

POINTS CLÉS PERTINENTS POUR CE POSTE (détectés par IA):
{chr(10).join([f"- {chunk}" for chunk in relevant_chunks])}

Score de compatibilité: {match_score}%
"""
        else:
            enriched_cv = cv_text
        
        # Génère la lettre avec l'IA
        print(f"Génération de la lettre avec RAG (score: {match_score}%)...")
        generated_letter = ai_service.generate_cover_letter(
            enriched_cv, job_description, company_name, position_title
        )
        
        if not generated_letter:
            return jsonify({'error': 'Échec de génération'}), 500
        
        # Sauvegarde la lettre
        letter_query = """INSERT INTO cover_letters (user_id, cv_id, job_post_id, generated_letter) 
                          VALUES (%s, %s, %s, %s)"""
        letter_id = db.execute_query(letter_query, (1, cv_id, job_id, generated_letter))
        
        return jsonify({
            'success': True,
            'letter_id': letter_id,
            'letter': generated_letter,
            'match_score': match_score,
            'relevant_points': len(relevant_chunks)
        })
        
    except Exception as e:
        print(f"Erreur génération: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/my-cvs', methods=['GET'])
def get_my_cvs():
    """Liste les CVs de l'utilisateur"""
    query = "SELECT id, filename, LEFT(cv_text, 100) as preview, uploaded_at FROM cvs WHERE user_id = 1 ORDER BY uploaded_at DESC"
    cvs = db.fetch_query(query)
    return jsonify({'cvs': cvs})

@app.route('/api/my-letters', methods=['GET'])
def get_my_letters():
    """Liste les lettres générées"""
    query = """
        SELECT cl.id, cl.generated_letter, cl.created_at, 
               jp.company_name, jp.position_title, c.filename as cv_filename
        FROM cover_letters cl
        JOIN job_posts jp ON cl.job_post_id = jp.id
        JOIN cvs c ON cl.cv_id = c.id
        WHERE cl.user_id = 1
        ORDER BY cl.created_at DESC
    """
    letters = db.fetch_query(query)
    return jsonify({'letters': letters})

# ========================
# LANCEMENT
# ========================

if __name__ == '__main__':
    print("Démarrage du serveur Flask avec RAG...")
    print("API disponible sur: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)