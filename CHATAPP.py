import nltk
import string
import streamlit as st
import speech_recognition as sr

# ------------------ NLTK downloads ------------------ #
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('averaged_perceptron_tagger')
nltk.download('stopwords')
nltk.download('wordnet')

from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# ------------------ Load and preprocess text ------------------ #
with open('C:/Users/karim/Desktop/WWII.txt', 'r', encoding='utf-8') as f:
    data = f.read().replace('\n', ' ')

sentences = sent_tokenize(data)

def preprocess(sentence):
    words = word_tokenize(sentence)
    words = [word.lower() for word in words if word.lower() not in stopwords.words('english') and word not in string.punctuation]
    lemmatizer = WordNetLemmatizer()
    words = [lemmatizer.lemmatize(word) for word in words]
    return words

corpus = [preprocess(sentence) for sentence in sentences]

# ------------------ Chatbot functions ------------------ #
def get_most_relevant_sentences(query, top_n=5):
    query_words = preprocess(query)
    sentence_scores = []

    for sentence in corpus:
        similarity = len(set(query_words).intersection(sentence)) / float(len(set(query_words).union(sentence)))
        sentence_scores.append((similarity, " ".join(sentence)))

    sentence_scores.sort(reverse=True)
    top_sentences = [s[1] for s in sentence_scores[:top_n]]

    # Ajouter transitions pour développer le texte
    developed_response = " ".join([f"{i+1}. {s}" for i, s in enumerate(top_sentences)])
    return developed_response

def chatbot(question):
    response = get_most_relevant_sentences(question, top_n=5)
    return "Voici une réponse détaillée :\n" + response

# ------------------ Speech recognition ------------------ #
def record_from_mic():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("Adjusting for ambient noise... stay quiet for a sec.")
        r.adjust_for_ambient_noise(source)
        st.info("Listening... start speaking.")
        audio_data = r.listen(source, timeout=5, phrase_time_limit=15)
        st.info("Recording finished.")
    return audio_data

def transcribe_audio(audio_data, language="en-US"):
    r = sr.Recognizer()
    try:
        text = r.recognize_google(audio_data, language=language)
        return text
    except sr.UnknownValueError:
        return "Sorry, I could not understand audio."
    except sr.RequestError:
        return "Speech recognition service unavailable."

# ------------------ Streamlit app ------------------ #
def main():
    st.title("WWII Chatbot with Voice & Text Input")
    st.write("Hello! I'm a chatbot. Ask me anything about World War II :)")

    input_method = st.radio("Choose input method:", ["Text", "Voice"])

    question = ""
    if input_method == "Text":
        question = st.text_input("You:")
        if st.button("Submit"):
            response = chatbot(question)
            st.write("Chatbot: " + response)

    elif input_method == "Voice":
        language_options = st.selectbox(
            'Choose a language',
            {"English": "en-US", "French": "fr-FR", "Spanish": "es-ES"}
        )
        if st.button("Record from Microphone"):
            audio_data = record_from_mic()
            question = transcribe_audio(audio_data, language=language_options)
            st.write("You said:", question)
            response = chatbot(question)
            st.write("Chatbot: " + response)
            st.download_button("Download transcription", question)

if __name__ == "__main__":
    main()
