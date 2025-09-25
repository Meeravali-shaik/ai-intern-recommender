from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_babel import Babel, gettext as _, get_locale as fb_get_locale
import json
import os
import re
import app as matcher

app = Flask(__name__)
app.secret_key = "dev-secret"

# --- Babel / i18n setup ---
app.config['BABEL_DEFAULT_LOCALE'] = 'en'
app.config['BABEL_TRANSLATION_DIRECTORIES'] = os.path.join(os.path.dirname(__file__), 'translations')
babel = Babel(app)

# supported languages from the attachment
SUPPORTED_LANGUAGES = {
    'en': 'English', 'hi': 'Hindi', 'ta': 'Tamil', 'bn': 'Bengali', 'gu': 'Gujarati', 'kn': 'Kannada',
    'ml': 'Malayalam', 'mr': 'Marathi', 'or': 'Oriya', 'pa': 'Punjabi', 'te': 'Telugu', 'as': 'Assamese'
}


def _get_locale():
    # precedence: query ?lang=xx -> session -> accept_languages
    q = request.args.get('lang')
    if q and q in SUPPORTED_LANGUAGES:
        session['lang'] = q
        return q
    if 'lang' in session:
        return session.get('lang')
    return request.accept_languages.best_match(list(SUPPORTED_LANGUAGES.keys())) or 'en'

# Register locale selector in a way compatible with multiple Flask-Babel versions
try:
    # older flask-babel exposes decorator `localeselector`
    if hasattr(babel, 'localeselector'):
        babel.localeselector(_get_locale)
    elif hasattr(babel, 'locale_selector'):
        # some versions expose `locale_selector` as a registration helper
        babel.locale_selector(_get_locale)
    elif hasattr(babel, 'locale_selector_func'):
        # alternate attribute name
        babel.locale_selector_func = _get_locale
    else:
        # last resort: do nothing and rely on default locale
        pass
except Exception:
    # if registration fails, continue without crashing (app will use default locale)
    pass


    @app.context_processor
    def inject_locale():
        try:
            loc = str(fb_get_locale())
        except Exception:
            loc = 'en'
        return dict(current_locale=loc)

DATA_FILE = os.path.join(os.path.dirname(__file__), "internships.json")
ALLOWED_EXTENSIONS = {"txt", "pdf"}
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def load_internships():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # flatten structure: allow both single internship objects and sector->opportunities lists
    out = []
    for item in raw:
        if isinstance(item, dict) and "opportunities" in item:
            sector = item.get("sector")
            for opp in item.get("opportunities", []):
                opp_copy = dict(opp)
                if sector:
                    opp_copy.setdefault("sector", sector)
                out.append(opp_copy)
        else:
            # assume it's a single internship dict
            out.append(item)
    return out


def allowed_file(filename: str):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_keywords(student_text: str):
    # simple keywords extraction: alphanumeric tokens longer than 2 chars
    tokens = re.findall(r"\b[a-zA-Z0-9+-]{3,}\b", student_text.lower())
    # return top unique tokens preserving order
    seen = set()
    out = []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out[:40]


@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    student_text = ""
    only_pm = False
    upload_filename = None
    # derive dynamic options from internships
    internships_all = load_internships()
    # collect unique skills and sectors
    # Provide curated option lists (override deriving from internships)
    # Highest qualification options: include class levels and common degrees
    degree_options = [
        "5th Class","6th Class","7th Class","8th Class","9th Class","10th Class","12th / Higher Secondary",
        "Diploma","B.Sc","B.Com","B.A","B.E / B.Tech","BCA","BBA","M.Sc","M.Tech","MBA","MS","PhD","Other"
    ]
    specialization_options = [
        "Computer Science", "AI/ML", "Data Science", "Electronics", "Finance", "Marketing", "Civil", "Mechanical", "HR", "Other"
    ]

    # Skills: core IT + sector-specific grouped (we'll expose as a single flat list for simplicity)
    core_it_skills = [
        "Python","Java","C++","SQL","HTML/CSS/JavaScript","Flask","Firebase","TensorFlow","Power BI","Git/GitHub",
        "Google Maps API","Vercel","Linux","Cybersecurity Tools","Machine Learning Algorithms","Data Visualization",
        "AWS","Azure","GCP"
    ]
    sector_specific_skills = [
        # Healthcare
        "EHR","Medical Imaging Analysis","Health Data Analytics","HIPAA Tools",
        # Infrastructure
        "AutoCAD","BIM","Primavera","GIS Mapping",
        # Retail
        "POS Systems","Inventory Management","CRM Platforms","E-commerce APIs",
        # Media
        "Video Editing","LMS","Animation Software","AR/VR Development",
        # Automotive
        "CAN Protocols","Embedded Systems","Vehicle Diagnostics","MATLAB/Simulink",
        # Telecom
        "Network Configuration","VoIP","Telecom Billing",
        # ... other sector skill placeholders
    ]
    skill_set = core_it_skills + sector_specific_skills
    sector_set = [
        "Retail & Consumer Durables","Sports","Telecom","Textile Manufacturing","Travel & Hospitality",
        "Healthcare","Housing","Infrastructure & Construction","IT and Software Development","Leather and Products",
        "Manufacturing & Industrial","Media, Entertainment & Education","Metals & Mining","Oil, Gas & Energy",
        "Pharmaceutical","Agriculture and Allied","Automotive","Aviation & Defence","Banking & Financial Services",
        "Cement & Building Materials","Chemical Industry","Consulting Services","Diversified Conglomerates",
        "FMCG (Fast-Moving Consumer Goods)","Gems & Jewellery"
    ]
    certifications_suggestions = ["AWS", "Azure", "Google Data Analytics", "Coursera ML", "PMP", "Scrum Master", "Tableau"]
    career_goal_options = [
        # Retail & Consumer Durables
        "Market Research Intern","Supply Chain Analyst","Retail Operations Assistant",
        # Sports
        "Sports Analytics Intern","Event Coordination Assistant","Digital Marketing for Sports Brands",
        # Telecom
        "Network Operations Support","Customer Experience Analyst","Data Analytics Intern",
        # Textile
        "Production Planning Intern","Quality Control Assistant","Sustainability Research Intern",
        # Travel & Hospitality
        "Guest Relations Intern","Travel Planning Assistant","Hospitality Operations Intern",
        # Healthcare
        "Health Data Analyst","Hospital Administration Intern","Public Health Outreach Assistant",
        # Housing
        "Urban Planning Intern","Affordable Housing Research Assistant","GIS Mapping Intern",
        # Infrastructure & Construction
        "Site Management Intern","CAD Design Assistant","Project Documentation Analyst",
        # IT and Software Development
        "Python Developer Intern","Web Development Assistant","AI/ML Model Tester",
        # Leather and Products
        "Product Design Intern","Manufacturing Process Analyst","Export Documentation Assistant",
        # Manufacturing
        "Process Optimization Intern","Industrial Automation Assistant","Lean Manufacturing Analyst",
        # Media
        "Content Creation Intern","Educational Technology Assistant","Social Media Strategist",
        # Metals & Mining
        "Mining Operations Intern","Safety Compliance Assistant","Environmental Impact Analyst",
        # Oil, Gas & Energy
        "Energy Efficiency Analyst","Field Operations Intern","Renewable Energy Research Assistant",
        # Pharmaceutical
        "Drug Research Intern","Regulatory Affairs Assistant","Clinical Data Analyst",
        # Agriculture
        "AgriTech Intern","Soil Testing Assistant","Farm Management Analyst",
        # Automotive
        "Vehicle Diagnostics Intern","EV Technology Assistant","Supply Chain Analyst",
        # Aviation & Defence
        "Aerospace Design Intern","Defence Logistics Assistant","Technical Documentation Analyst",
        # Banking & Financial Services
        "Financial Analyst Intern","Risk Management Assistant","Customer Insights Analyst",
        # Cement
        "Materials Testing Intern","Logistics Planning Assistant","Sustainability Analyst",
        # Chemical
        "Lab Research Intern","Process Safety Assistant","Chemical Data Analyst",
        # Consulting
        "Strategy Analyst Intern","Business Intelligence Assistant","Client Research Intern",
        # Diversified Conglomerates
        "Cross-Functional Operations Intern","Corporate Strategy Assistant","CSR Program Analyst",
        # FMCG
        "Brand Management Intern","Product Lifecycle Analyst","Consumer Insights Assistant",
        # Gems & Jewellery
        "Jewellery Design Intern","Market Research Assistant","Export Compliance Analyst",
    ]

    # 28 Indian states + Remote
    location_options = [
        "Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh","Goa","Gujarat","Haryana",
        "Himachal Pradesh","Jharkhand","Karnataka","Kerala","Madhya Pradesh","Maharashtra","Manipur","Meghalaya",
        "Mizoram","Nagaland","Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura","Uttar Pradesh","Uttarakhand","West Bengal","Remote"
    ]

    education_options = ["High School", "Diploma", "Bachelors", "Masters", "PhD"]
    if request.method == "POST":
        # ensure only resume_file is accepted from user uploads
        extra_files = [k for k in request.files.keys() if k != 'resume_file']
        if extra_files:
            flash('Only the resume upload is allowed; other file fields were ignored.')
            # remove any unexpected files from the request.files mapping
            for k in extra_files:
                request.files.pop(k, None)

        # handle file upload (optional)
        upload_filename = None
        if "resume_file" in request.files:
            f = request.files.get("resume_file")
            if f and f.filename:
                if not allowed_file(f.filename):
                    flash("Only .txt or .pdf files are allowed for upload.")
                    return redirect(url_for("index"))
                fname = f.filename
                safe_name = fname.replace(" ", "_")
                save_path = os.path.join(UPLOAD_FOLDER, safe_name)
                f.save(save_path)
                upload_filename = safe_name
                # if txt, read text for matching
                if safe_name.lower().endswith('.txt'):
                    with open(save_path, 'r', encoding='utf-8') as fh:
                        student_text = fh.read()

        # Collect structured candidate inputs (no free text box)
        education = request.form.get("highest_qualification", "").strip()
        selected_skills = request.form.getlist("skills")
        # projects may be multiple inputs named 'projects'
        projects_list = request.form.getlist("projects")
        projects = " ".join([p for p in projects_list if p.strip()])
        certifications = request.form.get("certifications", "").strip()
        # tags inputs: courses
        courses = request.form.getlist('courses')
        # 'skills' is now a multi-select that includes core and sector-specific skills
        skills_selected = request.form.getlist('skills')
        tools = request.form.getlist('tools')
        frameworks = request.form.getlist('frameworks')
        apis = request.form.getlist('apis')
        experience_years = request.form.get("experience", "").strip()
        pref_sector = request.form.getlist("pref_sector")
        pref_location = request.form.getlist("pref_location")
        preferred_roles = request.form.getlist('preferred_role')
        pref_duration = request.form.get("pref_duration", "").strip()
        pref_stipend = request.form.get("pref_stipend", "").strip()
        topk = int(request.form.get("topk", 5))
        only_pm = bool(request.form.get("only_pm"))

        # Collect dynamic indexed internship/workshop entries (intern_title_0, intern_org_0, ...)
        internships_entries = []
        for k in list(request.form.keys()):
            m = re.match(r"intern_title_(\d+)", k)
            if m:
                idx = m.group(1)
                title = request.form.get(f"intern_title_{idx}", "").strip()
                org = request.form.get(f"intern_org_{idx}", "").strip()
                dur = request.form.get(f"intern_duration_{idx}", "").strip()
                entry = " ".join([x for x in [title, org, dur] if x])
                if entry:
                    internships_entries.append(entry)

        # Collect awards (award_0, award_1...)
        awards = [v.strip() for k, v in request.form.items() if k.startswith('award_') and v.strip()]

        # Build a lightweight query text from structured fields for TF-IDF matching
        parts = []
        if education:
            parts.append(education)
        if selected_skills:
            parts.append(" ".join(selected_skills))
        if skills_selected:
            parts.append(" ".join(skills_selected))
        if courses:
            parts.append(" ".join(courses))
        if tools:
            parts.append(" ".join(tools))
        if frameworks:
            parts.append(" ".join(frameworks))
        if apis:
            parts.append(" ".join(apis))
        if projects:
            parts.append(projects)
        if internships_entries:
            parts.append(" ".join(internships_entries))
        if awards:
            parts.append(" ".join(awards))
        if certifications:
            parts.append(certifications)
        if experience_years:
            parts.append(f"{experience_years} years experience")
        if pref_sector:
            parts.append(" ".join(pref_sector))
        if pref_location:
            parts.append(" ".join(pref_location))
        if preferred_roles:
            parts.append(" ".join(preferred_roles))
        if pref_duration:
            parts.append(pref_duration)
        if pref_stipend:
            parts.append(pref_stipend)

        if not student_text and not parts:
            flash("Please provide structured candidate details or upload a .txt resume file.")
            return redirect(url_for("index"))

        # prefer uploaded text if present, otherwise use structured parts
        query_text = student_text if student_text else " ".join(parts)

        internships = internships_all
        results = matcher.find_top_k(internships, query_text, k=topk)

        if only_pm:
            results = [r for r in results if "product" in (r["internship"].get("title") or "").lower() or "product" in (r["internship"].get("description") or "").lower()]

        # annotate matches with highlighted keywords
        keywords = extract_keywords(query_text)
        for r in results:
            text = " ".join([r["internship"].get("title", ""), r["internship"].get("description", "")])
            found = [k for k in keywords if k in text.lower()]
            r["matched_keywords"] = found

    return render_template(
        "index.html",
        results=results,
        student_text=student_text,
        only_pm=only_pm,
        skill_options=skill_set,
        sector_options=sector_set,
        education_options=education_options,
        upload_filename=upload_filename,
        degree_options=degree_options,
        specialization_options=specialization_options,
        certifications_suggestions=certifications_suggestions,
        career_goal_options=career_goal_options,
        location_options=location_options,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
