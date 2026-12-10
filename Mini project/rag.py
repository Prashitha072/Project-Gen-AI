
from openai import OpenAI
from dotenv import load_dotenv
import os
from datetime import datetime

from Smart_Healthcare_Knowledge_Base.retriever import load_documents
from test_embedding import create_embedding
from similarity import cosine_similarity


# Terminal colors
RESET = "\033[0m"
GREEN = "\033[92m"
BLUE = "\033[94m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RED = "\033[91m"
MAGENTA = "\033[95m"


# Load configuration
load_dotenv()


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


# Store chat history
chat_history = []


# Suggested questions
suggested_questions = [
    "What are the common symptoms of dehydration?",
    "Why is a balanced diet important?",
    "How can I maintain a healthy lifestyle?",
    "What are the benefits of regular exercise?",
    "Why is vaccination important?"
]


print(CYAN + "=" * 45 + RESET)
print(GREEN + "          MEDIMIND AI ASSISTANT" + RESET)
print(CYAN + "=" * 45 + RESET)

print(YELLOW + "\nAvailable Commands:" + RESET)
print("1. Type your question to get an answer.")
print("2. Type 'history' to view previous conversations.")
print("3. Type 'save' to export your conversation.")
print("4. Type 'suggest' to view suggested questions.")
print("5. Type 'documents' to view available documents.")
print("6. Type 'quit' to exit.")


while True:

    user_input = input(BLUE + "\nYou: " + RESET).strip()

    if not user_input:
        continue


    # Exit command
    if user_input.lower() == "quit":
        print(GREEN + "\nAI: Goodbye! Have a great day." + RESET)
        break


    # Display chat history
    if user_input.lower() == "history":

        print(MAGENTA + "\n========== CHAT HISTORY ==========" + RESET)

        if not chat_history:
            print("No previous conversations available.")

        else:
            for i, chat in enumerate(chat_history, 1):
                print(f"\nConversation {i}")
                print("You:", chat["question"])
                print("AI:", chat["answer"])

        continue


    # Export conversation
    if user_input.lower() == "save":

        if not chat_history:
            print(RED + "\nNo conversations available to save." + RESET)

        else:
            filename = "MediMind_Chat_History_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".txt"

            with open(filename, "w", encoding="utf-8") as file:

                file.write("MEDIMIND AI - CHAT HISTORY\n")
                file.write("=" * 40 + "\n")

                for i, chat in enumerate(chat_history, 1):
                    file.write(f"\nConversation {i}\n")
                    file.write("You: " + chat["question"] + "\n")
                    file.write("AI: " + chat["answer"] + "\n")

            print(GREEN + f"\nConversation saved successfully as {filename}" + RESET)

        continue


    # Display suggested questions
    if user_input.lower() == "suggest":

        print(CYAN + "\n========== SUGGESTED QUESTIONS ==========" + RESET)

        for i, question in enumerate(suggested_questions, 1):
            print(f"{i}. {question}")

        continue


    # Display available documents
    if user_input.lower() == "documents":

        print(CYAN + "\n========== AVAILABLE DOCUMENTS ==========" + RESET)

        if not documents:
            print("No documents found.")

        else:
            for i, filename in enumerate(documents.keys(), 1):
                print(f"{i}. {filename}")

        continue


    # Create question embedding
    question_embedding = create_embedding(user_input)


    # Calculate similarity score
    scored_docs = []

    for filename, embedding in document_embeddings.items():

        score = cosine_similarity(question_embedding, embedding)

        scored_docs.append((score, filename))


    # Sort documents by similarity scores
    scored_docs.sort(reverse=True)


    # Select the top 2 documents
    top_documents = scored_docs[:2]


    # Check whether documents are available
    if not top_documents:
        print(RED + "\nAI: No documents available." + RESET)
        continue


    # Display retrieved documents and similarity scores
    print(CYAN + "\n========== RETRIEVED DOCUMENTS ==========" + RESET)

    for i, (score, filename) in enumerate(top_documents, 1):

        print(YELLOW + f"\nDocument {i}: {filename}" + RESET)
        print(f"Similarity Score: {score * 100:.2f}%")


    # Combine the content of top 2 documents
    context = ""

    for score, filename in top_documents:

        context += f"\nDocuments: [{filename}]\n"
        context += documents[filename]
        context += "\n\n"


    # Create prompt
    prompt = f"""
Answer the question using only
the following information.

Context:
{context}

Question:
{user_input}
"""


    # Generate AI response
    try:

        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )


        answer = response.choices[0].message.content


        # Display AI response
        print(GREEN + "\nAI: " + RESET + answer)


        # Store conversation in chat history
        chat_history.append({
            "question": user_input,
            "answer": answer
        })


        # Display suggested questions
        print(CYAN + "\n========== YOU CAN ALSO ASK ==========" + RESET)

        for i, question in enumerate(suggested_questions[:3], 1):
            print(f"{i}. {question}")


    except Exception as e:

        print(RED + "\nError generating response: " + str(e) + RESET)
