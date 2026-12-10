
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
import os

from Smart_Healthcare_Knowledge_Base.retriever import load_documents
from test_embedding import create_embedding
from similarity import cosine_similarity

load_dotenv()

app = Flask(__name__)

# Load documents
documents = load_documents()

# Generate document embeddings
document_embeddings = {}

for filename, content in documents.items():
    document_embeddings[filename] = create_embedding(content)

# Create AI client
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():

    user_input = request.json.get("question", "").strip()

    if not user_input:
        return jsonify({"answer": "Please enter a question."})

    question_embedding = create_embedding(user_input)

    scored_docs = []

    for filename, embedding in document_embeddings.items():
        score = cosine_similarity(question_embedding, embedding)
        scored_docs.append((score, filename))

    scored_docs.sort(reverse=True)

    top_documents = scored_docs[:2]

    if not top_documents:
        return jsonify({"answer": "No documents available."})

    context = ""

    for score, filename in top_documents:
        context += f"\nDocument: {filename}\n"
        context += documents[filename] + "\n\n"

    prompt = f"""
Answer the question using only the following information.

Context:
{context}

Question:
{user_input}
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        answer = response.choices[0].message.content

        retrieved = [
            {
                "filename": filename,
                "similarity": round(score * 100, 2)
            }
            for score, filename in top_documents
        ]

        return jsonify({
            "answer": answer,
            "documents": retrieved
        })

    except Exception as e:
        return jsonify({"answer": "Error generating response: " + str(e)}), 500


@app.route("/documents")
def available_documents():
    return jsonify({"documents": list(documents.keys())})


if __name__ == "__main__":
    app.run(debug=True)
