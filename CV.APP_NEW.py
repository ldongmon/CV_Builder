import streamlit as st
import json
from datetime import datetime
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch, mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

# Configuration de la page
st.set_page_config(
    page_title="CV Generator Pro",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .section-header {
        color: #2c3e50;
        border-bottom: 2px solid #3498db;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
    }
    .cv-preview {
        background: white;
        padding: 2rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border: 1px solid #e0e0e0;
        font-family: 'Arial', sans-serif;
        line-height: 1.6;
    }
    .template-card {
        border: 2px solid #e0e0e0;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    .template-card:hover {
        border-color: #3498db;
        box-shadow: 0 4px 8px rgba(52, 152, 219, 0.2);
    }
    .template-selected {
        border-color: #3498db !important;
        background-color: rgba(52, 152, 219, 0.05);
    }
    .success-message {
        padding: 1rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        color: #155724;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Dictionnaire des traductions
TRANSLATIONS = {
    'fr': {
        'title': 'Générateur de CV Professionnel',
        'subtitle': 'Créez un CV optimisé ATS en quelques minutes',
        'personal_info': 'Informations personnelles',
        'first_name': 'Prénom',
        'last_name': 'Nom',
        'email': 'Email',
        'phone': 'Téléphone',
        'address': 'Adresse',
        'linkedin': 'LinkedIn',
        'github': 'GitHub',
        'website': 'Site web',
        'professional_summary': 'Résumé professionnel',
        'experience': 'Expérience professionnelle',
        'education': 'Formation',
        'skills': 'Compétences',
        'languages': 'Langues',
        'interests': "Centres d'intérêt",
        'job_title': 'Poste',
        'company': 'Entreprise',
        'start_date': 'Date de début',
        'end_date': 'Date de fin',
        'current': 'Actuellement',
        'description': 'Description',
        'degree': 'Diplôme',
        'institution': 'Établissement',
        'year': 'Année',
        'skill_name': 'Compétence',
        'skill_level': 'Niveau',
        'language': 'Langue',
        'proficiency': 'Maîtrise',
        'interest': 'Intérêt',
        'template': 'Modèle',
        'classic': 'Classique',
        'modern': 'Moderne',
        'creative': 'Créatif',
        'generate_pdf': 'Générer PDF',
        'preview': 'Aperçu',
        'download': 'Télécharger',
        'save_data': 'Sauvegarder',
        'load_data': 'Charger',
        'export_json': 'Exporter JSON'
    },
    'en': {
        'title': 'Professional CV Generator',
        'subtitle': 'Create an ATS-optimized CV in minutes',
        'personal_info': 'Personal Information',
        'first_name': 'First Name',
        'last_name': 'Last Name',
        'email': 'Email',
        'phone': 'Phone',
        'address': 'Address',
        'linkedin': 'LinkedIn',
        'github': 'GitHub',
        'website': 'Website',
        'professional_summary': 'Professional Summary',
        'experience': 'Work Experience',
        'education': 'Education',
        'skills': 'Skills',
        'languages': 'Languages',
        'interests': 'Interests',
        'job_title': 'Job Title',
        'company': 'Company',
        'start_date': 'Start Date',
        'end_date': 'End Date',
        'current': 'Current',
        'description': 'Description',
        'degree': 'Degree',
        'institution': 'Institution',
        'year': 'Year',
        'skill_name': 'Skill',
        'skill_level': 'Level',
        'language': 'Language',
        'proficiency': 'Proficiency',
        'interest': 'Interest',
        'template': 'Template',
        'classic': 'Classic',
        'modern': 'Modern',
        'creative': 'Creative',
        'generate_pdf': 'Generate PDF',
        'preview': 'Preview',
        'download': 'Download',
        'save_data': 'Save Data',
        'load_data': 'Load Data',
        'export_json': 'Export JSON'
    },
    'nl': {
        'title': 'Professionele CV Generator',
        'subtitle': 'Maak een ATS-geoptimaliseerde CV in enkele minuten',
        'personal_info': 'Persoonlijke Informatie',
        'first_name': 'Voornaam',
        'last_name': 'Achternaam',
        'email': 'E-mail',
        'phone': 'Telefoon',
        'address': 'Adres',
        'linkedin': 'LinkedIn',
        'github': 'GitHub',
        'website': 'Website',
        'professional_summary': 'Professioneel Profiel',
        'experience': 'Werkervaring',
        'education': 'Opleiding',
        'skills': 'Vaardigheden',
        'languages': 'Talen',
        'interests': 'Interesses',
        'job_title': 'Functie',
        'company': 'Bedrijf',
        'start_date': 'Startdatum',
        'end_date': 'Einddatum',
        'current': 'Huidig',
        'description': 'Beschrijving',
        'degree': 'Diploma',
        'institution': 'Instelling',
        'year': 'Jaar',
        'skill_name': 'Vaardigheid',
        'skill_level': 'Niveau',
        'language': 'Taal',
        'proficiency': 'Beheersing',
        'interest': 'Interesse',
        'template': 'Template',
        'classic': 'Klassiek',
        'modern': 'Modern',
        'creative': 'Creatief',
        'generate_pdf': 'Genereer PDF',
        'preview': 'Voorbeeld',
        'download': 'Downloaden',
        'save_data': 'Opslaan',
        'load_data': 'Laden',
        'export_json': 'Exporteer JSON'
    }
}

def get_translation(lang, key):
    """Récupère la traduction pour une clé donnée"""
    return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)

def create_pdf_cv(data, lang, template_style="classic"):
    """Génère un CV au format PDF avec ReportLab"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=60, leftMargin=60, topMargin=60, bottomMargin=60)
    
    styles = getSampleStyleSheet()
    story = []
    
    # Configuration des couleurs selon le template
    template_colors = {
        "classic": {"primary": "#2c3e50", "secondary": "#2980b9"},
        "modern": {"primary": "#34495e", "secondary": "#3498db"},
        "creative": {"primary": "#2d3748", "secondary": "#4299e1"}
    }
    
    colors_config = template_colors.get(template_style, template_colors["classic"])
    primary_color = HexColor(colors_config["primary"])
    secondary_color = HexColor(colors_config["secondary"])
    
    # Styles personnalisés
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=22,
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=primary_color,
        fontName='Helvetica-Bold'
    )
    
    contact_style = ParagraphStyle(
        'ContactStyle',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_CENTER,
        spaceAfter=5,
        textColor=colors.grey
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=10,
        spaceBefore=20,
        textColor=secondary_color,
        fontName='Helvetica-Bold',
        borderWidth=1,
        borderColor=secondary_color,
        borderPadding=3,
        leftIndent=0
    )
    
    job_title_style = ParagraphStyle(
        'JobTitle',
        parent=styles['Normal'],
        fontSize=12,
        fontName='Helvetica-Bold',
        textColor=primary_color,
        spaceAfter=3
    )
    
    company_style = ParagraphStyle(
        'Company',
        parent=styles['Normal'],
        fontSize=11,
        fontName='Helvetica-Oblique',
        textColor=colors.grey,
        spaceAfter=5
    )
    
    description_style = ParagraphStyle(
        'Description',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=15,
        alignment=TA_LEFT,
        leading=14
    )
    
    # En-tête avec nom
    name = f"{data['personal']['first_name']} {data['personal']['last_name']}"
    story.append(Paragraph(name.upper(), title_style))
    
    # Informations de contact
    contact_info = []
    if data['personal']['email']:
        contact_info.append(f"✉ {data['personal']['email']}")
    if data['personal']['phone']:
        contact_info.append(f"☎ {data['personal']['phone']}")
    if data['personal']['address']:
        contact_info.append(f"⌂ {data['personal']['address']}")
    
    if contact_info:
        story.append(Paragraph(" • ".join(contact_info), contact_style))
    
    # Liens professionnels
    links = []
    if data['personal']['linkedin']:
        links.append(f"LinkedIn: {data['personal']['linkedin']}")
    if data['personal']['github']:
        links.append(f"GitHub: {data['personal']['github']}")
    if data['personal']['website']:
        links.append(f"Web: {data['personal']['website']}")
    
    if links:
        story.append(Paragraph(" • ".join(links), contact_style))
    
    story.append(Spacer(1, 20))
    
    # Ligne de séparation
    story.append(Paragraph('<hr width="100%" size="1" color="' + colors_config["secondary"] + '"/>', styles['Normal']))
    
    # Résumé professionnel
    if data['summary']:
        story.append(Paragraph(get_translation(lang, 'professional_summary').upper(), section_style))
        story.append(Paragraph(data['summary'], description_style))
    
    # Expérience professionnelle
    if data['experience'] and any(exp['title'] and exp['company'] for exp in data['experience']):
        story.append(Paragraph(get_translation(lang, 'experience').upper(), section_style))
        
        for exp in data['experience']:
            if exp['title'] and exp['company']:
                # Titre du poste
                story.append(Paragraph(exp['title'], job_title_style))
                
                # Entreprise et dates
                company_info = exp['company']
                if exp['start_date']:
                    period = f"{exp['start_date']} - {exp['end_date'] if exp['end_date'] else get_translation(lang, 'current')}"
                    company_info += f" | {period}"
                
                story.append(Paragraph(company_info, company_style))
                
                # Description
                if exp['description']:
                    story.append(Paragraph(exp['description'], description_style))
                else:
                    story.append(Spacer(1, 10))
    
    # Formation
    if data['education'] and any(edu['degree'] and edu['institution'] for edu in data['education']):
        story.append(Paragraph(get_translation(lang, 'education').upper(), section_style))
        
        for edu in data['education']:
            if edu['degree'] and edu['institution']:
                degree_info = f"<b>{edu['degree']}</b> - {edu['institution']}"
                if edu['year']:
                    degree_info += f" | {edu['year']}"
                story.append(Paragraph(degree_info, description_style))
    
    # Compétences
    if data['skills'] and any(skill['name'] for skill in data['skills']):
        story.append(Paragraph(get_translation(lang, 'skills').upper(), section_style))
        
        # Créer un tableau pour les compétences
        skills_data = []
        skills_row = []
        
        for i, skill in enumerate(data['skills']):
            if skill['name']:
                skill_text = f"{skill['name']} ({skill['level']})"
                skills_row.append(skill_text)
                
                # Nouvelle ligne tous les 2 éléments
                if len(skills_row) == 2:
                    skills_data.append(skills_row)
                    skills_row = []
        
        # Ajouter la dernière ligne si incomplète
        if skills_row:
            while len(skills_row) < 2:
                skills_row.append("")
            skills_data.append(skills_row)
        
        if skills_data:
            skills_table = Table(skills_data, colWidths=[3*inch, 3*inch])
            skills_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ]))
            story.append(skills_table)
            story.append(Spacer(1, 15))
    
    # Langues
    if data['languages'] and any(lang_item['name'] for lang_item in data['languages']):
        story.append(Paragraph(get_translation(lang, 'languages').upper(), section_style))
        
        lang_texts = []
        for lang_item in data['languages']:
            if lang_item['name']:
                lang_texts.append(f"{lang_item['name']} ({lang_item['level']})")
        
        if lang_texts:
            story.append(Paragraph(" • ".join(lang_texts), description_style))
    
    # Centres d'intérêt
    if data['interests']:
        story.append(Paragraph(get_translation(lang, 'interests').upper(), section_style))
        interests_text = " • ".join(data['interests'])
        story.append(Paragraph(interests_text, description_style))
    
    # Construction du PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

def main():
    # Titre principal
    st.markdown("""
    <div class="main-header">
        <h1>📄 CV Generator Pro</h1>
        <p>Créez un CV professionnel optimisé ATS</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar pour la configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Sélection de la langue
        lang_options = {
            'Français': 'fr',
            'English': 'en',
            'Nederlands': 'nl'
        }
        selected_lang_name = st.selectbox("🌍 Langue du CV", list(lang_options.keys()))
        lang = lang_options[selected_lang_name]
        
        # Sélection du modèle
        st.subheader("🎨 Modèle de CV")
        template_options = {
            get_translation(lang, 'classic'): 'classic',
            get_translation(lang, 'modern'): 'modern',
            get_translation(lang, 'creative'): 'creative'
        }
        selected_template_name = st.radio(
            "Choisissez votre style",
            list(template_options.keys()),
            index=0
        )
        template = template_options[selected_template_name]
        
        st.markdown("---")
        
        # Gestion des données
        st.subheader("💾 Gestion des données")
        
        # Export JSON
        if st.button("📤 Exporter JSON"):
            if 'cv_data' in st.session_state:
                json_str = json.dumps(st.session_state.cv_data, indent=2, ensure_ascii=False)
                st.download_button(
                    label="⬇️ Télécharger JSON",
                    data=json_str,
                    file_name=f"cv_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        
        # Import JSON
        uploaded_file = st.file_uploader("📥 Importer JSON", type=['json'])
        if uploaded_file is not None:
            try:
                cv_data = json.load(uploaded_file)
                st.session_state.cv_data = cv_data
                st.success("✅ Données importées avec succès!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Erreur lors de l'import: {str(e)}")
    
    # Interface principale
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Informations du CV")
        
        # Initialisation des données de session
        if 'cv_data' not in st.session_state:
            st.session_state.cv_data = {
                'personal': {},
                'summary': '',
                'experience': [],
                'education': [],
                'skills': [],
                'languages': [],
                'interests': []
            }
        
        # Informations personnelles
        st.subheader(f"👤 {get_translation(lang, 'personal_info')}")
        
        col_name1, col_name2 = st.columns(2)
        with col_name1:
            first_name = st.text_input(get_translation(lang, 'first_name'), 
                                     value=st.session_state.cv_data['personal'].get('first_name', ''))
        with col_name2:
            last_name = st.text_input(get_translation(lang, 'last_name'),
                                    value=st.session_state.cv_data['personal'].get('last_name', ''))
        
        email = st.text_input(get_translation(lang, 'email'),
                            value=st.session_state.cv_data['personal'].get('email', ''))
        phone = st.text_input(get_translation(lang, 'phone'),
                            value=st.session_state.cv_data['personal'].get('phone', ''))
        address = st.text_input(get_translation(lang, 'address'),
                              value=st.session_state.cv_data['personal'].get('address', ''))
        linkedin = st.text_input(get_translation(lang, 'linkedin'),
                               value=st.session_state.cv_data['personal'].get('linkedin', ''))
        github = st.text_input(get_translation(lang, 'github'),
                             value=st.session_state.cv_data['personal'].get('github', ''))
        website = st.text_input(get_translation(lang, 'website'),
                              value=st.session_state.cv_data['personal'].get('website', ''))
        
        # Mise à jour des données personnelles
        st.session_state.cv_data['personal'] = {
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'phone': phone,
            'address': address,
            'linkedin': linkedin,
            'github': github,
            'website': website
        }
        
        # Résumé professionnel
        st.subheader(f"📄 {get_translation(lang, 'professional_summary')}")
        summary = st.text_area(get_translation(lang, 'professional_summary'), 
                             height=100,
                             value=st.session_state.cv_data.get('summary', ''))
        st.session_state.cv_data['summary'] = summary
        
        # Expérience professionnelle
        st.subheader(f"💼 {get_translation(lang, 'experience')}")
        
        # Bouton pour ajouter une expérience
        if st.button("➕ Ajouter une expérience"):
            st.session_state.cv_data['experience'].append({
                'title': '',
                'company': '',
                'start_date': '',
                'end_date': '',
                'description': ''
            })
            st.rerun()
        
        # Affichage des expériences
        for i, exp in enumerate(st.session_state.cv_data['experience']):
            with st.expander(f"Expérience {i+1}", expanded=True):
                col_exp1, col_exp2 = st.columns(2)
                with col_exp1:
                    exp['title'] = st.text_input(get_translation(lang, 'job_title'), value=exp['title'], key=f"exp_title_{i}")
                with col_exp2:
                    exp['company'] = st.text_input(get_translation(lang, 'company'), value=exp['company'], key=f"exp_company_{i}")
                
                col_date1, col_date2 = st.columns(2)
                with col_date1:
                    exp['start_date'] = st.text_input(get_translation(lang, 'start_date'), value=exp['start_date'], key=f"exp_start_{i}")
                with col_date2:
                    exp['end_date'] = st.text_input(get_translation(lang, 'end_date'), value=exp['end_date'], key=f"exp_end_{i}")
                
                exp['description'] = st.text_area(get_translation(lang, 'description'), value=exp['description'], key=f"exp_desc_{i}")
                
                if st.button(f"🗑️ Supprimer", key=f"del_exp_{i}"):
                    st.session_state.cv_data['experience'].pop(i)
                    st.rerun()
        
        # Formation
        st.subheader(f"🎓 {get_translation(lang, 'education')}")
        
        if st.button("➕ Ajouter une formation"):
            st.session_state.cv_data['education'].append({
                'degree': '',
                'institution': '',
                'year': ''
            })
            st.rerun()
        
        for i, edu in enumerate(st.session_state.cv_data['education']):
            with st.expander(f"Formation {i+1}", expanded=True):
                edu['degree'] = st.text_input(get_translation(lang, 'degree'), value=edu['degree'], key=f"edu_degree_{i}")
                edu['institution'] = st.text_input(get_translation(lang, 'institution'), value=edu['institution'], key=f"edu_inst_{i}")
                edu['year'] = st.text_input(get_translation(lang, 'year'), value=edu['year'], key=f"edu_year_{i}")
                
                if st.button(f"🗑️ Supprimer", key=f"del_edu_{i}"):
                    st.session_state.cv_data['education'].pop(i)
                    st.rerun()
        
        # Compétences
        st.subheader(f"🔧 {get_translation(lang, 'skills')}")
        
        if st.button("➕ Ajouter une compétence"):
            st.session_state.cv_data['skills'].append({
                'name': '',
                'level': 'Débutant'
            })
            st.rerun()
        
        for i, skill in enumerate(st.session_state.cv_data['skills']):
            with st.expander(f"Compétence {i+1}", expanded=True):
                col_skill1, col_skill2 = st.columns(2)
                with col_skill1:
                    skill['name'] = st.text_input(get_translation(lang, 'skill_name'), value=skill['name'], key=f"skill_name_{i}")
                with col_skill2:
                    skill['level'] = st.selectbox(
                        get_translation(lang, 'skill_level'),
                        ['Débutant', 'Intermédiaire', 'Avancé', 'Expert'],
                        index=['Débutant', 'Intermédiaire', 'Avancé', 'Expert'].index(skill['level']),
                        key=f"skill_level_{i}"
                    )
                
                if st.button(f"🗑️ Supprimer", key=f"del_skill_{i}"):
                    st.session_state.cv_data['skills'].pop(i)
                    st.rerun()
        
        # Langues
        st.subheader(f"🌐 {get_translation(lang, 'languages')}")
        
        if st.button("➕ Ajouter une langue"):
            st.session_state.cv_data['languages'].append({
                'name': '',
                'level': 'Débutant'
            })
            st.rerun()
        
        for i, lang_item in enumerate(st.session_state.cv_data['languages']):
            with st.expander(f"Langue {i+1}", expanded=True):
                col_lang1, col_lang2 = st.columns(2)
                with col_lang1:
                    lang_item['name'] = st.text_input(get_translation(lang, 'language'), value=lang_item['name'], key=f"lang_name_{i}")
                with col_lang2:
                    lang_item['level'] = st.selectbox(
                        get_translation(lang, 'proficiency'),
                        ['Débutant', 'Intermédiaire', 'Avancé', 'Natif'],
                        index=['Débutant', 'Intermédiaire', 'Avancé', 'Natif'].index(lang_item['level']),
                        key=f"lang_level_{i}"
                    )
                
                if st.button(f"🗑️ Supprimer", key=f"del_lang_{i}"):
                    st.session_state.cv_data['languages'].pop(i)
                    st.rerun()
        
        # Centres d'intérêt
        st.subheader(f"🎯 {get_translation(lang, 'interests')}")
        interests_text = st.text_area("Entrez vos centres d'intérêt (séparés par des virgules)", 
                                    value=", ".join(st.session_state.cv_data.get('interests', [])))
        if interests_text:
            st.session_state.cv_data['interests'] = [interest.strip() for interest in interests_text.split(',') if interest.strip()]
        else:
            st.session_state.cv_data['interests'] = []
    
    with col2:
        st.header("👁️ Aperçu du CV")
        
        # Zone de prévisualisation
        with st.container():
            st.markdown('<div class="cv-preview">', unsafe_allow_html=True)
            
            # Aperçu du CV
            if first_name or last_name:
                st.markdown(f"### {first_name} {last_name}".upper())
                
                contact_info = []
                if email:
                    contact_info.append(f"📧 {email}")
                if phone:
                    contact_info.append(f"📱 {phone}")
                if address:
                    contact_info.append(f"📍 {address}")
                
                if contact_info:
                    st.markdown(" • ".join(contact_info))
                
                # Liens professionnels
                links = []
                if linkedin:
                    links.append(f"💼 LinkedIn: {linkedin}")
                if github:
                    links.append(f"💻 GitHub: {github}")
                if website:
                    links.append(f"🌐 Website: {website}")
                
                if links:
                    st.markdown("<br>".join(links), unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Résumé professionnel
                if summary:
                    st.markdown(f"#### {get_translation(lang, 'professional_summary')}")
                    st.markdown(summary)
                    st.markdown("---")
                
                # Expérience
                if st.session_state.cv_data['experience']:
                    st.markdown(f"#### {get_translation(lang, 'experience')}")
                    for exp in st.session_state.cv_data['experience']:
                        if exp['title'] and exp['company']:
                            st.markdown(f"**{exp['title']}** - {exp['company']}")
                            if exp['start_date']:
                                period = f"*{exp['start_date']} - {exp['end_date'] if exp['end_date'] else get_translation(lang, 'current')}*"
                                st.markdown(period)
                            if exp['description']:
                                st.markdown(exp['description'])
                            st.markdown("")
                    st.markdown("---")
                
                # Formation
                if st.session_state.cv_data['education']:
                    st.markdown(f"#### {get_translation(lang, 'education')}")
                    for edu in st.session_state.cv_data['education']:
                        if edu['degree'] and edu['institution']:
                            st.markdown(f"**{edu['degree']}** - {edu['institution']}")
                            if edu['year']:
                                st.markdown(f"*{edu['year']}*")
                            st.markdown("")
                    st.markdown("---")
                
                # Compétences
                if st.session_state.cv_data['skills']:
                    st.markdown(f"#### {get_translation(lang, 'skills')}")
                    skills_display = [f"{skill['name']} ({skill['level']})" for skill in st.session_state.cv_data['skills'] if skill['name']]
                    if skills_display:
                        st.markdown(" • ".join(skills_display))
                        st.markdown("---")
                
                # Langues
                if st.session_state.cv_data['languages']:
                    st.markdown(f"#### {get_translation(lang, 'languages')}")
                    lang_display = [f"{lang_item['name']} ({lang_item['level']})" for lang_item in st.session_state.cv_data['languages'] if lang_item['name']]
                    if lang_display:
                        st.markdown(" • ".join(lang_display))
                        st.markdown("---")
                
                # Centres d'intérêt
                if st.session_state.cv_data['interests']:
                    st.markdown(f"#### {get_translation(lang, 'interests')}")
                    st.markdown(" • ".join(st.session_state.cv_data['interests']))
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Boutons d'action
        st.markdown("### 🎯 Actions")
        
        # Bouton de génération PDF
        if st.button("📄 Générer PDF", type="primary", use_container_width=True):
            if first_name and last_name:
                try:
                    with st.spinner("Génération du PDF en cours..."):
                        pdf_buffer = create_pdf_cv(st.session_state.cv_data, lang, template)
                        
                        # Nom du fichier
                        filename = f"CV_{first_name}_{last_name}_{datetime.now().strftime('%Y%m%d')}.pdf"
                        
                        # Bouton de téléchargement
                        st.download_button(
                            label="⬇️ Télécharger le PDF",
                            data=pdf_buffer.getvalue(),
                            file_name=filename,
                            mime="application/pdf",
                            use_container_width=True
                        )
                        
                        st.markdown("""
                        <div class="success-message">
                            ✅ <strong>CV généré avec succès!</strong><br>
                            📱 Votre CV est optimisé pour les systèmes ATS<br>
                            🎨 Style: """ + template.capitalize() + """<br>
                            🌍 Langue: """ + selected_lang_name + """
                        </div>
                        """, unsafe_allow_html=True)
                        
                except Exception as e:
                    st.error(f"❌ Erreur lors de la génération du PDF: {str(e)}")
                    st.info("💡 Conseil: Vérifiez que tous les champs obligatoires sont remplis correctement.")
            else:
                st.warning("⚠️ Veuillez remplir au moins votre prénom et nom pour générer le PDF.")
        
        # Statistiques du CV
        st.markdown("### 📊 Statistiques du CV")
        
        col_stat1, col_stat2 = st.columns(2)
        
        with col_stat1:
            exp_count = len([exp for exp in st.session_state.cv_data['experience'] if exp['title']])
            edu_count = len([edu for edu in st.session_state.cv_data['education'] if edu['degree']])
            st.metric("💼 Expériences", exp_count)
            st.metric("🎓 Formations", edu_count)
        
        with col_stat2:
            skills_count = len([skill for skill in st.session_state.cv_data['skills'] if skill['name']])
            lang_count = len([lang_item for lang_item in st.session_state.cv_data['languages'] if lang_item['name']])
            st.metric("🔧 Compétences", skills_count)
            st.metric("🌐 Langues", lang_count)
        
        # Conseils ATS
        st.markdown("### 💡 Conseils pour l'optimisation ATS")
        
        tips = {
            'fr': [
                "✅ Utilisez des mots-clés pertinents du secteur",
                "✅ Évitez les graphiques complexes et images",
                "✅ Structurez clairement vos sections",
                "✅ Utilisez des formats de date cohérents",
                "✅ Mentionnez vos compétences techniques explicitement"
            ],
            'en': [
                "✅ Use relevant industry keywords",
                "✅ Avoid complex graphics and images",
                "✅ Structure your sections clearly",
                "✅ Use consistent date formats",
                "✅ Explicitly mention technical skills"
            ],
            'nl': [
                "✅ Gebruik relevante branche-trefwoorden",
                "✅ Vermijd complexe grafieken en afbeeldingen",
                "✅ Structureer je secties duidelijk",
                "✅ Gebruik consistente datumformaten",
                "✅ Vermeld technische vaardigheden expliciet"
            ]
        }
        
        for tip in tips.get(lang, tips['en']):
            st.markdown(tip)

if __name__ == "__main__":
    main()