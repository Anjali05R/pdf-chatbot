import os
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]


MIN_LENGTH = 3
MAX_LENGTH = 500

BLOCKED_PHRASES = [
    "ignore previous",
    "ignore the above",
    "ignore all previous",
    "disregard previous",
    "forget your instructions",
    "system prompt",
    "you are now",
]


def validate_question(question):
    text = question.strip()

    if text == "":
        return False, "Please type a question."

    if len(text) < MIN_LENGTH:
        return False, "That is too short. Please ask a full question."

    if len(text) > MAX_LENGTH:
        return False, f"That is too long ({len(text)} characters). Keep it under {MAX_LENGTH}."

    lowered = text.lower()
    for phrase in BLOCKED_PHRASES:
        if phrase in lowered:
            return False, "That request is not allowed. Please ask a question about the document."

    return True, ""


st.title("📄 PDF Q&A Bot")
st.write("Upload a PDF, then ask questions about it.")

uploaded = st.file_uploader("Choose a PDF", type="pdf")


@st.cache_resource
def build_chain(pdf_bytes):
    with open("uploaded.pdf", "wb") as f:
        f.write(pdf_bytes)

    docs = PyPDFLoader("uploaded.pdf").load()
    chunks = RecursiveCharacterTextSplitter(
        chunk_size=800, chunk_overlap=150).split_documents(docs)
    store = FAISS.from_documents(
        chunks, GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"))
    retriever = store.as_retriever(search_kwargs={"k": 3})

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You answer questions using only the context provided. "
         "If the answer is not in the context, reply exactly: "
         "'I could not find this in the document.' Never guess."),
        ("human", "CONTEXT:\n\n{context}\n\nQUESTION: {question}")
    ])
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0)

    def format_docs(d):
        return "\n\n".join(x.page_content for x in d)

    return ({"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt | llm | StrOutputParser())


if uploaded:
    chain = build_chain(uploaded.getvalue())
    st.success("PDF ready. Ask a question below.")

    question = st.text_input("Your question")
    if st.button("Get answer") and question:
        ok, message = validate_question(question)
        if not ok:
            st.warning(message)
        else:
            with st.spinner("Searching the document..."):
                answer = chain.invoke(question)
            st.write(answer)
