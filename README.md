# 🤖 Job Application AI Assistant

## 📋 Description
Application web intelligente qui génère des lettres de motivation personnalisées en utilisant l'Intelligence Artificielle (RAG + LLM Local).

L'application analyse automatiquement votre CV et l'offre d'emploi pour créer une lettre parfaitement adaptée qui met en avant vos compétences les plus pertinentes.

## ✨ Fonctionnalités Principales

### 1. Analyse Intelligente du CV
- Upload multi-formats (PDF, DOCX, TXT)
- Extraction automatique du texte
- Découpage en chunks sémantiques (RAG)
- Génération d'embeddings vectoriels

### 2. Matching CV/Offre avec RAG
- Analyse sémantique de l'offre d'emploi
- Calcul de similarité cosine
- Extraction des 3 compétences les plus pertinentes
- Score de compatibilité (0-100%)

### 3. Génération de Lettre Personnalisée
- Utilisation d'un LLM local (Ollama - Llama 3.2)
- Prompt enrichi avec les points clés détectés
- Génération en ~30 secondes
- Ton professionnel et engageant

### 4. Historique et Gestion
- Sauvegarde de toutes les lettres générées
- Consultation de l'historique
- Téléchargement en TXT
- Copie rapide dans le presse-papier

## 🛠️ Stack Technique

### Backend
- **Python 3.12** - Langage principal
- **Flask** - Framework web API REST
- **MySQL** - Base de données relationnelle
- **PyPDF2** - Extraction de texte PDF
- **python-docx** - Extraction de texte DOCX

### Intelligence Artificielle
- **Ollama** (Llama 3.2 1B) - Génération de texte
- **Sentence Transformers** (all-MiniLM-L6-v2) - Embeddings
- **ChromaDB** - Vector Database pour stockage des embeddings
- **Architecture RAG** - Retrieval-Augmented Generation

### Frontend
- **HTML5 / CSS3** - Structure et design
- **Vanilla JavaScript** - Logique cliente
- **Fetch API** - Communication avec backend

### Base de Données
- **MySQL** (via XAMPP) - Base relationnelle
  - 4 tables : users, cvs, job_posts, cover_letters
  - Relations avec clés étrangères
- **ChromaDB** - Vector Database
  - Collection cv_embeddings (stockage des chunks de CV)
  - Collection job_embeddings (stockage des offres indexées)
  - Recherche vectorielle optimisée (cosine similarity)

## 🚀 Installation

### Prérequis
- Python 3.9 ou supérieur
- MySQL (XAMPP recommandé)
- Ollama installé
- 2 GB RAM minimum
- 5 GB espace disque (incluant Vector DB)

### Étape 1 : Cloner le projet
```bash
cd C:\Users\[TonNom]\Desktop
git clone [URL] ou décompresser le ZIP
cd JobApplicationAI
```

### Étape 2 : Installer les dépendances Python
```bash
cd backend
pip install -r requirements.txt
```

### Étape 3 : Configurer MySQL
1. Démarrer XAMPP
2. Lancer MySQL (port 3307)
3. Ouvrir phpMyAdmin
4. Importer `database/schema.sql`

### Étape 4 : Installer Ollama et le modèle
```bash
# Télécharger sur https://ollama.ai/download
# Puis :
ollama pull llama3.2:1b
```

### Étape 5 : Lancer l'application
```bash
# Terminal 1 : Backend
cd backend
python app.py

# Terminal 2 : Frontend
# Ouvrir frontend/index.html dans le navigateur
```

## 📖 Guide d'Utilisation

### 1. Upload du CV
- Cliquer sur la zone d'upload
- Sélectionner votre CV (PDF, DOCX ou TXT)
- Vérifier la prévisualisation
- Cliquer "Enregistrer le CV"

### 2. Saisie de l'Offre
- Remplir le nom de l'entreprise
- Renseigner l'intitulé du poste
- Coller la description complète de l'offre
- Cliquer "Enregistrer l'offre"

### 3. Génération
- Le bouton "Générer" s'active automatiquement
- Cliquer dessus
- Patienter 30-60 secondes
- Votre lettre personnalisée s'affiche

### 4. Export
- Copier dans le presse-papier
- Télécharger en fichier TXT
- Consulter l'historique des lettres

## 🏗️ Architecture RAG avec Vector Database

┌─────────────────────────────────────────────────────────┐
│                    USER INTERFACE                        │
│              (HTML/CSS/JavaScript)                       │
└────────────────────┬────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────┐
│                  FLASK API REST                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  /upload-cv    /save-job    /generate-letter    │  │
│  └──────────────────────────────────────────────────┘  │
└───────┬──────────────────┬──────────────────┬──────────┘
│                  │                  │
▼                  ▼                  ▼
┌──────────────┐  ┌─────────────────┐  ┌──────────────┐
│   MySQL DB   │  │   RAG Service   │  │  AI Service  │
│              │  │                 │  │              │
│ - users      │  │ 1. Chunking     │  │ Ollama API   │
│ - cvs        │  │ 2. Embeddings   │  │ (Llama 3.2)  │
│ - job_posts  │  │ 3. Query VDB    │  │              │
│ - letters    │  │ 4. Top-K        │  │ Generate     │
└──────────────┘  └────────┬────────┘  └──────────────┘
│
▼
┌─────────────────┐
│  ChromaDB VDB   │
│  - cv_embeddings│
│  - job_embeddings│
└─────────────────┘

### Flux de Données RAG avec Vector Database

1. **Indexation du CV dans ChromaDB**
   - Découpage en chunks de 200 mots
   - Génération embeddings (384 dimensions)
   - Stockage dans collection `cv_embeddings`

2. **Requête Vectorielle**
   - Génération embedding de l'offre
   - Query ChromaDB avec cosine similarity
   - Extraction top 3 chunks pertinents

3. **Enrichissement du Prompt**