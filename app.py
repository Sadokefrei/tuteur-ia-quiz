import streamlit as st
from groq import Groq
import os
import json

st.set_page_config(page_title="Tuteur IA", layout="centered")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.title("Tuteur IA - Générateur de Quiz")
st.write("Assistant pédagogique interactif")

# ---------------------------
# MATIERES ET SOUS THEMES
# ---------------------------

themes = {
    "Mathématiques": [
        "Algèbre",
        "Géométrie",
        "Calcul",
        "Probabilités"
    ],
    "Programmation": [
        "Python",
        "Algorithmes",
        "Structures de données"
    ],
    "Histoire": [
        "Antiquité",
        "Moyen Âge",
        "Révolution française",
        "XXe siècle"
    ],
    "Sciences": [
        "Physique",
        "Chimie",
        "Biologie"
    ]
}

# ---------------------------
# SIDEBAR
# ---------------------------

with st.sidebar:

    st.header("Configuration du quiz")

    selected_theme = st.selectbox(
        "Matière",
        list(themes.keys())
    )

    selected_subtheme = st.selectbox(
        "Sous-thème",
        themes[selected_theme]
    )

    difficulty = st.selectbox(
        "Niveau",
        ["Facile", "Moyen", "Difficile"]
    )

    num_questions = st.slider(
        "Nombre de questions",
        1,
        10,
        5
    )

topic = f"{selected_theme} - {selected_subtheme}"

# ---------------------------
# SESSION STATE
# ---------------------------

if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "answers" not in st.session_state:
    st.session_state.answers = {}

# ---------------------------
# GENERATION QUIZ
# ---------------------------

if st.sidebar.button("Générer le quiz"):

    prompt = f"""
Tu es un générateur de quiz pédagogique.

Génère EXACTEMENT un JSON valide.

Format :

[
  {{
    "question": "...",
    "choix": ["A", "B", "C", "D"],
    "bonne_reponse": "..."
  }}
]

Sujet : {topic}
Niveau : {difficulty}
Nombre de questions : {num_questions}

Les choix doivent être plausibles.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    try:

        quiz = json.loads(response.choices[0].message.content)

        st.session_state.quiz = quiz
        st.session_state.answers = {}

    except:

        st.error("Erreur lors de la génération du quiz")

st.divider()

# ---------------------------
# AFFICHAGE QUESTIONS
# ---------------------------

if st.session_state.quiz:

    st.header("Questionnaire")

    total_questions = len(st.session_state.quiz)

    answered = sum(
        1 for ans in st.session_state.answers.values() if ans
    )

    st.progress(answered / total_questions if total_questions else 0)

    for i, q in enumerate(st.session_state.quiz):

        st.session_state.answers[i] = st.radio(
            f"Question {i+1} : {q['question']}",
            q["choix"],
            key=f"q{i}"
        )

    # ---------------------------
    # CORRECTION
    # ---------------------------

    if st.button("Corriger"):

        unanswered = [
            i+1 for i, ans in st.session_state.answers.items()
            if not ans
        ]

        if unanswered:

            st.error(
                f"Il y a des questions non répondues : {unanswered}"
            )

        else:

            score = 0
            feedback = ""

            for i, q in enumerate(st.session_state.quiz):

                user_answer = st.session_state.answers[i]
                correct_answer = q["bonne_reponse"]

                if user_answer == correct_answer:

                    score += 1

                    st.success(f"Question {i+1} : Correct")

                else:

                    st.error(
                        f"Question {i+1} : Incorrect | Bonne réponse : {correct_answer}"
                    )

                feedback += f"""
Question : {q['question']}
Bonne réponse : {correct_answer}
Réponse étudiant : {user_answer}
"""

            # ---------------------------
            # SCORE
            # ---------------------------

            percentage = score / total_questions

            st.subheader("Résultat du quiz")

            st.progress(percentage)

            st.write(f"Score : {score} / {total_questions}")
            st.write(f"{int(percentage*100)} % de réussite")

            if percentage == 1:
                st.success("Excellent travail !")

            elif percentage >= 0.6:
                st.warning("Bon résultat, mais quelques notions à revoir.")

            else:
                st.error("Des révisions sont nécessaires.")

            # ---------------------------
            # ANALYSE PEDAGOGIQUE
            # ---------------------------

            analysis_prompt = f"""
Un étudiant a obtenu ce score :

{score}/{total_questions}

Questions et réponses :

{feedback}

Fais une analyse pédagogique :

- points forts
- points faibles
- conseils pour progresser
"""

            analysis = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{
                    "role": "user",
                    "content": analysis_prompt
                }]
            ).choices[0].message.content

            st.subheader("Analyse pédagogique")

            st.info(analysis)

            # ---------------------------
            # RECOMMANDATIONS
            # ---------------------------

            recommendation_prompt = f"""
Analyse pédagogique :

{analysis}

Propose :

- 3 notions à réviser
- 2 conseils d'apprentissage
"""

            recommendation = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{
                    "role": "user",
                    "content": recommendation_prompt
                }]
            ).choices[0].message.content

            st.subheader("Recommandations")

            st.success(recommendation)