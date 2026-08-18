import google.generativeai as genai
import json

# ---------------------------------------------------
# CONFIGURE GEMINI
# ---------------------------------------------------

genai.configure(
    api_key="AQ.Ab8RN6LicbBXUioZ4cT1MqbcFQ6e3gW5izS5MCppeyQWy2qXvg"
)

model = genai.GenerativeModel(
    "models/gemini-2.5-flash"
)

# ---------------------------------------------------
# RESUME ANALYSIS
# ---------------------------------------------------

def generate_questions(resume_text):

    prompt = f"""
You are an expert HR Recruiter, ATS Resume Analyzer and Career Mentor.

Analyze the following resume carefully.

Resume:

{resume_text}

Return ONLY valid JSON.

Do not write markdown.

Do not use ```json.

Return exactly this JSON structure.

{{
    "resume_score":85,

    "ats_score":80,

    "skills_found":15,

    "readiness":88,

    "summary":"Short professional summary",

    "strengths":[
        "Strength 1",
        "Strength 2",
        "Strength 3",
        "Strength 4",
        "Strength 5"
    ],

    "improvements":[
        "Improvement 1",
        "Improvement 2",
        "Improvement 3",
        "Improvement 4",
        "Improvement 5"
    ],

    "technical_questions":[
        "Question 1",
        "Question 2",
        "Question 3",
        "Question 4",
        "Question 5"
    ],

    "hr_questions":[
        "Question 1",
        "Question 2",
        "Question 3",
        "Question 4",
        "Question 5"
    ],

    "companies":[
        "Infosys",
        "TCS",
        "IBM",
        "Accenture",
        "Capgemini",
        "Deloitte"
    ],

    "learning":[
        "Python",
        "SQL",
        "Flask",
        "Git",
        "Docker",
        "AWS"
    ],

    "roadmap":[
    "Learn Git",
    "Improve SQL",
    "Master Flask",
    "Learn Docker",
    "Learn AWS"
],

"career_prediction":[
    {{
        "role":"Best matching job role",
        "match":95
    }},
    {{
        "role":"Second best matching job role",
        "match":90
    }},
    {{
        "role":"Third best matching job role",
        "match":85
    }},
    {{
        "role":"Fourth best matching job role",
        "match":80
    }},
    {{
        "role":"Fifth best matching job role",
        "match":75
    }}
    ],

    "ats_keywords_present":[
        "Python",
        "Java",
        "SQL",
        "HTML",
        "CSS"
    ],

    "ats_keywords_missing":[
        "Docker",
        "GitHub",
        "AWS",
        "REST API"
    ]
}}

"""

    response = model.generate_content(prompt)

    text = response.text.strip()

    # Remove markdown if Gemini adds it

    if text.startswith("```json"):
        text = text.replace("```json", "")

    if text.startswith("```"):
        text = text.replace("```", "")

    text = text.replace("```", "").strip()

    try:

        data = json.loads(text)

        return data

    except Exception as e:

        print("JSON Error:", e)

        print(text)

        return {

    "resume_score":0,

    "ats_score":0,

    "skills_found":0,

    "readiness":0,

    "summary":"Unable to analyze resume.",

    "strengths":[],

    "improvements":[],

    "technical_questions":[],

    "hr_questions":[],

    "companies":[],

    "learning":[],

    "roadmap":[],

    "career_prediction":[
        {
            "role":"Not Available",
            "match":0
        }
    ],

    "ats_keywords_present":[],

    "ats_keywords_missing":[]
    }
    # ---------------------------------------------------
# MOCK INTERVIEW EVALUATION
# ---------------------------------------------------

def evaluate_answer(question, answer):

    prompt = f"""
You are an experienced HR Interviewer.

Evaluate the candidate's answer professionally.

Question:
{question}

Candidate Answer:
{answer}

Give your response in HTML only.

Use this structure:

<h2>Interview Evaluation</h2>

<p><b>Overall Score:</b> XX/100</p>

<p><b>Communication:</b> XX/100</p>

<p><b>Technical Knowledge:</b> XX/100</p>

<p><b>Confidence:</b> XX/100</p>

<h3>Strengths</h3>

<ul>
<li>...</li>
<li>...</li>
<li>...</li>
</ul>

<h3>Areas for Improvement</h3>

<ul>
<li>...</li>
<li>...</li>
<li>...</li>
</ul>

<h3>Suggested Better Answer</h3>

<p>Write a better interview answer.</p>

<h3>Final Feedback</h3>

<p>Give motivational feedback in 3–4 sentences.</p>

Return only HTML.
"""

    try:

        response = model.generate_content(prompt)

        text = response.text.strip()

        if text.startswith("```html"):
            text = text.replace("```html", "")

        text = text.replace("```", "").strip()

        return text

    except Exception as e:

        print("Interview Evaluation Error:", e)

        return f"""
        <h2>Interview Evaluation</h2>

        <p><b>Error:</b> Unable to evaluate the interview at the moment.</p>

        <p>{str(e)}</p>
        """


# ---------------------------------------------------
# OPTIONAL HELPER (FOR FUTURE FEATURES)
# ---------------------------------------------------

def get_dashboard_data(resume_text):
    """
    Wrapper function for future dashboard enhancements.
    """

    return generate_questions(resume_text)
def evaluate_full_interview(questions, answers):

    prompt = f"""
You are a Senior HR Manager.

Evaluate the candidate based on all interview questions and answers.

Questions:
{questions}

Answers:
{answers}

Return ONLY HTML.

Include:

<h2>Final Interview Report</h2>

<p><b>Overall Score:</b> XX/100</p>

<p><b>Communication:</b> XX/100</p>

<p><b>Technical Skills:</b> XX/100</p>

<p><b>Confidence:</b> XX/100</p>

<h3>Strengths</h3>

<ul>
<li>...</li>
<li>...</li>
<li>...</li>
</ul>

<h3>Areas for Improvement</h3>

<ul>
<li>...</li>
<li>...</li>
<li>...</li>
</ul>

<h3>Final Recommendation</h3>

<p>Give detailed career advice.</p>

Return HTML only.
"""

    response = model.generate_content(prompt)

    text = response.text.strip()

    if text.startswith("```html"):
        text = text.replace("```html", "")

    text = text.replace("```", "").strip()

    return text