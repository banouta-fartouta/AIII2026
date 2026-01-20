// Configuration
const API_URL = 'http://localhost:5000/api';

// Variables globales
let currentCvId = null;
let currentJobId = null;
let selectedFile = null;

// INITIALISATION
document.addEventListener('DOMContentLoaded', () => {
    console.log('Application démarrée');
    checkAPIStatus();
    setupEventListeners();
    loadHistory();
});

// VÉRIFICATION API
async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        
        const indicator = document.getElementById('statusIndicator');
        const statusText = document.getElementById('statusText');
        
        if (data.status === 'ok' && data.ollama === 'connected') {
            indicator.classList.add('connected');
            statusText.textContent = 'Système opérationnel';
        } else {
            indicator.classList.add('disconnected');
            statusText.textContent = 'Ollama déconnecté';
        }
    } catch (error) {
        console.error('Erreur de connexion:', error);
        const indicator = document.getElementById('statusIndicator');
        const statusText = document.getElementById('statusText');
        indicator.classList.add('disconnected');
        statusText.textContent = 'Backend déconnecté';
    }
}

// EVENT LISTENERS
function setupEventListeners() {
    document.getElementById('cvFile').addEventListener('change', handleFileSelect);
    document.getElementById('uploadCvBtn').addEventListener('click', uploadCV);
    document.getElementById('saveJobBtn').addEventListener('click', saveJob);
    document.getElementById('generateBtn').addEventListener('click', generateLetter);
    document.getElementById('copyBtn').addEventListener('click', copyLetter);
    document.getElementById('downloadBtn').addEventListener('click', downloadLetter);
    document.getElementById('newLetterBtn').addEventListener('click', resetForm);
}

// GESTION DU CV
function handleFileSelect(event) {
    selectedFile = event.target.files[0];
    if (!selectedFile) return;
    
    const reader = new FileReader();
    reader.onload = (e) => {
        const preview = document.getElementById('cvPreview');
        const content = selectedFile.type === 'text/plain' ? e.target.result : '[Fichier binaire]';
        
        preview.innerHTML = `
            <h3>Fichier: ${selectedFile.name}</h3>
            <pre>${content.substring(0, 300)}...</pre>
        `;
        preview.classList.remove('hidden');
        document.getElementById('uploadCvBtn').classList.remove('hidden');
    };
    
    if (selectedFile.type === 'text/plain') {
        reader.readAsText(selectedFile);
    } else {
        reader.readAsArrayBuffer(selectedFile);
    }
}

async function uploadCV() {
    if (!selectedFile) {
        alert('Aucun fichier');
        return;
    }
    
    const formData = new FormData();
    formData.append('cv_file', selectedFile);
    
    try {
        const response = await fetch(`${API_URL}/upload-cv`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentCvId = data.cv_id;
            document.getElementById('selectedCv').textContent = selectedFile.name;
            alert('CV enregistré!');
            checkGenerationReady();
        } else {
            alert('Erreur: ' + data.error);
        }
    } catch (error) {
        console.error('Erreur upload:', error);
        alert('Erreur de connexion');
    }
}

// GESTION DU JOB
async function saveJob() {
    const description = document.getElementById('jobDescription').value.trim();
    const company = document.getElementById('companyName').value.trim();
    const position = document.getElementById('positionTitle').value.trim();
    
    if (!description) {
        alert('Description obligatoire');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/save-job`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                job_description: description,
                company_name: company,
                position_title: position
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentJobId = data.job_id;
            document.getElementById('selectedJob').textContent = `${company || 'Entreprise'} - ${position || 'Poste'}`;
            alert('Offre enregistrée!');
            checkGenerationReady();
        } else {
            alert('Erreur: ' + data.error);
        }
    } catch (error) {
        console.error('Erreur save job:', error);
        alert('Erreur de connexion');
    }
}

// GÉNÉRATION DE LETTRE
function checkGenerationReady() {
    const generateBtn = document.getElementById('generateBtn');
    if (currentCvId && currentJobId) {
        generateBtn.disabled = false;
    }
}

async function generateLetter() {
    if (!currentCvId || !currentJobId) {
        alert('Uploadez un CV et enregistrez une offre');
        return;
    }
    
    try {
        document.getElementById('loadingSpinner').classList.remove('hidden');
        
        const response = await fetch(`${API_URL}/generate-letter`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                cv_id: currentCvId,
                job_id: currentJobId
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayLetter(data.letter);
            loadHistory();
        } else {
            alert('Erreur: ' + data.error);
        }
    } catch (error) {
        console.error('Erreur génération:', error);
        alert('Erreur de connexion');
    } finally {
        document.getElementById('loadingSpinner').classList.add('hidden');
    }
}

function displayLetter(letter) {
    document.getElementById('generatedLetter').textContent = letter;
    document.getElementById('resultSection').classList.remove('hidden');
    document.getElementById('resultSection').scrollIntoView({ behavior: 'smooth' });
}

// ACTIONS SUR LETTRE
function copyLetter() {
    const letter = document.getElementById('generatedLetter').textContent;
    navigator.clipboard.writeText(letter).then(() => {
        alert('Lettre copiée!');
    });
}

function downloadLetter() {
    const letter = document.getElementById('generatedLetter').textContent;
    const blob = new Blob([letter], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `lettre-motivation-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}

function resetForm() {
    currentCvId = null;
    currentJobId = null;
    selectedFile = null;
    
    document.getElementById('cvFile').value = '';
    document.getElementById('cvPreview').classList.add('hidden');
    document.getElementById('uploadCvBtn').classList.add('hidden');
    document.getElementById('companyName').value = '';
    document.getElementById('positionTitle').value = '';
    document.getElementById('jobDescription').value = '';
    document.getElementById('selectedCv').textContent = 'Aucun';
    document.getElementById('selectedJob').textContent = 'Non';
    document.getElementById('resultSection').classList.add('hidden');
    document.getElementById('generateBtn').disabled = true;
    
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// HISTORIQUE
async function loadHistory() {
    try {
        const response = await fetch(`${API_URL}/my-letters`);
        const data = await response.json();
        
        const historyContainer = document.getElementById('letterHistory');
        
        if (data.letters && data.letters.length > 0) {
            historyContainer.innerHTML = data.letters.map(letter => `
                <div class="history-item" onclick="viewLetter(${letter.id})">
                    <div class="history-header">
                        <span class="history-title">${letter.company_name || 'Entreprise'} - ${letter.position_title || 'Poste'}</span>
                        <span class="history-date">${new Date(letter.created_at).toLocaleDateString('fr-FR')}</span>
                    </div>
                    <div class="history-preview">${letter.generated_letter.substring(0, 100)}...</div>
                </div>
            `).join('');
        } else {
            historyContainer.innerHTML = '<p class="empty-state">Aucune lettre générée</p>';
        }
    } catch (error) {
        console.error('Erreur historique:', error);
    }
}

function viewLetter(letterId) {
    fetch(`${API_URL}/my-letters`)
        .then(res => res.json())
        .then(data => {
            const letter = data.letters.find(l => l.id === letterId);
            if (letter) {
                displayLetter(letter.generated_letter);
            }
        });
}