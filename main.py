'''from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv
import uuid

from speech_to_text import transcribe_audio_groq
from text_to_speech import synthesize_speech_gtts
from rag_pipeline import RAGPipeline
from llm_generation import generate_response_groq
from level_detection import detect_complexity_level

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static/audio", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

rag = None

@app.on_event("startup")
async def startup():
    global rag
    rag = RAGPipeline()
    print("✓ RAG initialized")

@app.get("/api/health")
async def health():
    return {"status": "ok"}

@app.get("/api/tutor/greeting")
async def get_greeting():
    greeting_text = "Welcome to AI Tutor. How may I help you?"
    audio_file = await synthesize_speech_gtts(greeting_text)
    return {
        "text": greeting_text,
        "audio_url": f"/static/audio/{audio_file}"
    }

@app.post("/api/tutor/set_level")
async def set_level_from_voice(audio_file: UploadFile = File(...)):
    temp_path = f"/tmp/{uuid.uuid4()}.wav"
    os.makedirs("/tmp", exist_ok=True)
    
    with open(temp_path, "wb") as f:
        f.write(await audio_file.read())
    
    user_text = await transcribe_audio_groq(temp_path)
    detected_level = detect_complexity_level(user_text)
    
    if os.path.exists(temp_path):
        os.remove(temp_path)
    
    return {
        "user_said": user_text,
        "level": detected_level,
        "level_description": get_level_description(detected_level)
    }

@app.post("/api/tutor/question")
async def answer_question(audio_file: UploadFile = File(...), level: str = "BEGINNER"):
    temp_path = f"/tmp/{uuid.uuid4()}.wav"
    os.makedirs("/tmp", exist_ok=True)
    
    with open(temp_path, "wb") as f:
        f.write(await audio_file.read())
    
    question = await transcribe_audio_groq(temp_path)
    
    if os.path.exists(temp_path):
        os.remove(temp_path)
    
    relevant_docs = []
    try:
        relevant_docs = rag.search(query=question, level=level, k=5)
    except Exception as e:
        print(f"RAG error: {e}")
    
    response_text = await generate_response_groq(question=question, level=level, context_docs=relevant_docs)
    audio_file_path = await synthesize_speech_gtts(response_text)
    
    return {
        "question": question,
        "answer": response_text,
        "audio_url": f"/static/audio/{audio_file_path}",
        "level": level,
        "sources": len(relevant_docs)
    }

@app.post("/api/tutor/question_text")
async def answer_question_text(request_data: dict):
    question = request_data.get("question", "")
    level = request_data.get("level", "BEGINNER")
    
    if not question:
        return {"error": "No question provided"}
    
    relevant_docs = []
    try:
        relevant_docs = rag.search(query=question, level=level, k=5)
    except Exception as e:
        print(f"RAG error: {e}")
    
    response_text = await generate_response_groq(question=question, level=level, context_docs=relevant_docs)
    audio_file_path = await synthesize_speech_gtts(response_text)
    
    return {
        "question": question,
        "answer": response_text,
        "audio_url": f"/static/audio/{audio_file_path}",
        "level": level
    }

def get_level_description(level: str) -> str:
    descriptions = {
        "5_YEARS_OLD": "5 Year Old - Very Simple",
        "BEGINNER": "Beginner - Simple",
        "INTERMEDIATE": "Intermediate - Technical",
        "ADVANCED": "Advanced - Deep Technical"
    }
    return descriptions.get(level, "Unknown")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv
import uuid
import traceback

from speech_to_text import transcribe_audio_groq
from text_to_speech import synthesize_speech_gtts
from rag_pipeline import RAGPipeline
from llm_generation import generate_response_groq
from level_detection import detect_complexity_level

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static/audio", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

rag = None

@app.on_event("startup")
async def startup():
    global rag
    try:
        rag = RAGPipeline()
        print("✓ RAG initialized successfully")
        print(f"✓ Knowledge base contains {rag.collection.count()} documents")
    except Exception as e:
        print(f"✗ RAG initialization failed: {e}")
        traceback.print_exc()

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "rag_initialized": rag is not None,
        "rag_doc_count": rag.collection.count() if rag else 0
    }

@app.get("/api/tutor/greeting")
async def get_greeting():
    try:
        greeting_text = "Welcome to AI Tutor! Please tell me your learning level to get started."
        audio_file = await synthesize_speech_gtts(greeting_text)
        return {
            "text": greeting_text,
            "audio_url": f"/static/audio/{audio_file}"
        }
    except Exception as e:
        print(f"✗ Greeting error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to generate greeting"}
        )

@app.post("/api/tutor/set_level")
async def set_level_from_voice(audio_file: UploadFile = File(...)):
    temp_path = None
    try:
        # Save uploaded file
        temp_path = f"/tmp/{uuid.uuid4()}.webm"
        os.makedirs("/tmp", exist_ok=True)
        
        audio_content = await audio_file.read()
        print(f"✓ Received audio file: {len(audio_content)} bytes")
        
        if len(audio_content) < 1000:
            raise HTTPException(status_code=400, detail="Audio file too small or empty")
        
        with open(temp_path, "wb") as f:
            f.write(audio_content)
        
        # Transcribe
        print("⏳ Transcribing audio...")
        user_text = await transcribe_audio_groq(temp_path)
        
        if not user_text or user_text == "Sorry, I couldn't understand that.":
            raise HTTPException(status_code=400, detail="Could not transcribe audio")
        
        print(f"✓ Transcribed: '{user_text}'")
        
        # Detect level
        detected_level = detect_complexity_level(user_text)
        print(f"✓ Detected level: {detected_level}")
        
        return {
            "user_said": user_text,
            "level": detected_level,
            "level_description": get_level_description(detected_level)
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ Error in set_level: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except:
                pass

@app.post("/api/tutor/question")
async def answer_question(audio_file: UploadFile = File(...), level: str = "BEGINNER"):
    temp_path = None
    try:
        # Save uploaded file
        temp_path = f"/tmp/{uuid.uuid4()}.webm"
        os.makedirs("/tmp", exist_ok=True)
        
        audio_content = await audio_file.read()
        print(f"✓ Received audio file: {len(audio_content)} bytes")
        
        if len(audio_content) < 1000:
            raise HTTPException(status_code=400, detail="Audio file too small")
        
        with open(temp_path, "wb") as f:
            f.write(audio_content)
        
        # Transcribe
        print("⏳ Transcribing question...")
        question = await transcribe_audio_groq(temp_path)
        
        if not question or question == "Sorry, I couldn't understand that.":
            raise HTTPException(status_code=400, detail="Could not transcribe audio")
        
        print(f"✓ Question: '{question}'")
        
        # Search RAG
        relevant_docs = []
        try:
            print(f"⏳ Searching RAG with level={level}...")
            relevant_docs = rag.search(query=question, level=level, k=5)
            print(f"✓ Found {len(relevant_docs)} relevant documents")
            
            if relevant_docs:
                for i, doc in enumerate(relevant_docs[:3], 1):
                    print(f"  Doc {i}: {doc['topic']} ({doc['level']})")
        except Exception as e:
            print(f"⚠️ RAG error (continuing without): {e}")
        
        # Generate response
        print("⏳ Generating response...")
        response_text = await generate_response_groq(
            question=question, 
            level=level, 
            context_docs=relevant_docs
        )
        
        if not response_text:
            raise HTTPException(status_code=500, detail="Failed to generate response")
        
        print(f"✓ Generated response ({len(response_text)} chars)")
        
        # Generate audio
        print("⏳ Generating speech...")
        audio_file_path = await synthesize_speech_gtts(response_text)
        print(f"✓ Audio generated: {audio_file_path}")
        
        return {
            "question": question,
            "answer": response_text,
            "audio_url": f"/static/audio/{audio_file_path}",
            "level": level,
            "sources": len(relevant_docs)
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ Error in answer_question: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except:
                pass

@app.post("/api/tutor/question_text")
async def answer_question_text(request_data: dict):
    try:
        question = request_data.get("question", "")
        level = request_data.get("level", "BEGINNER")
        
        if not question:
            raise HTTPException(status_code=400, detail="No question provided")
        
        print(f"✓ Text question: '{question}' (level={level})")
        
        # Search RAG
        relevant_docs = []
        try:
            relevant_docs = rag.search(query=question, level=level, k=5)
            print(f"✓ Found {len(relevant_docs)} relevant documents")
        except Exception as e:
            print(f"⚠️ RAG error: {e}")
        
        # Generate response
        response_text = await generate_response_groq(
            question=question,
            level=level,
            context_docs=relevant_docs
        )
        
        # Generate audio
        audio_file_path = await synthesize_speech_gtts(response_text)
        
        return {
            "question": question,
            "answer": response_text,
            "audio_url": f"/static/audio/{audio_file_path}",
            "level": level,
            "sources": len(relevant_docs)
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ Error in question_text: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

def get_level_description(level: str) -> str:
    descriptions = {
        "5_YEARS_OLD": "5 Year Old - Very Simple",
        "BEGINNER": "Beginner - Simple",
        "INTERMEDIATE": "Intermediate - Technical",
        "ADVANCED": "Advanced - Deep Technical"
    }
    return descriptions.get(level, "Unknown")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)'''

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv
import uuid
import traceback

from speech_to_text import transcribe_audio_groq
from text_to_speech import synthesize_speech_gtts
from rag_pipeline import RAGPipeline
from llm_generation import generate_response_groq
from level_detection import detect_complexity_level, get_level_description

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static/audio", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

rag = None

@app.on_event("startup")
async def startup():
    global rag
    try:
        rag = RAGPipeline()
        print("✓ RAG initialized successfully")
        print(f"✓ Knowledge base contains {rag.collection.count()} documents")
    except Exception as e:
        print(f"✗ RAG initialization failed: {e}")
        traceback.print_exc()

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "rag_initialized": rag is not None,
        "rag_doc_count": rag.collection.count() if rag else 0
    }

@app.get("/api/tutor/greeting")
async def get_greeting():
    try:
        greeting_text = "Welcome to AI Tutor! Ask me anything about AI and machine learning. You can adjust the complexity by saying things like 'explain like I'm 5' or 'I have 3 years experience'."
        audio_file = await synthesize_speech_gtts(greeting_text)
        return {
            "text": greeting_text,
            "audio_url": f"/static/audio/{audio_file}"
        }
    except Exception as e:
        print(f"✗ Greeting error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to generate greeting"}
        )

@app.post("/api/tutor/question")
async def answer_question(audio_file: UploadFile = File(...)):
    """
    NEW: Dynamic level detection per query
    No longer requires level parameter - detects from question itself
    """
    temp_path = None
    try:
        # Save uploaded file
        temp_path = f"/tmp/{uuid.uuid4()}.webm"
        os.makedirs("/tmp", exist_ok=True)
        
        audio_content = await audio_file.read()
        print(f"✓ Received audio file: {len(audio_content)} bytes")
        
        if len(audio_content) < 1000:
            raise HTTPException(status_code=400, detail="Audio file too small")
        
        with open(temp_path, "wb") as f:
            f.write(audio_content)
        
        # Transcribe
        print("⏳ Transcribing question...")
        question = await transcribe_audio_groq(temp_path)
        
        if not question or question == "Sorry, I couldn't understand that.":
            raise HTTPException(status_code=400, detail="Could not transcribe audio")
        
        print(f"✓ Question: '{question}'")
        
        # 🔥 NEW: Detect level from the question itself
        detected_level = detect_complexity_level(question)
        print(f"✓ Detected level from query: {detected_level}")
        
        # Search RAG with detected level
        relevant_docs = []
        try:
            print(f"⏳ Searching RAG with level={detected_level}...")
            relevant_docs = rag.search(query=question, level=detected_level, k=5)
            print(f"✓ Found {len(relevant_docs)} relevant documents")
            
            if relevant_docs:
                for i, doc in enumerate(relevant_docs[:3], 1):
                    print(f"  Doc {i}: {doc['topic']} ({doc['level']})")
        except Exception as e:
            print(f"⚠️ RAG error (continuing without): {e}")
        
        # Generate response at detected level
        print(f"⏳ Generating response at {detected_level} level...")
        response_text = await generate_response_groq(
            question=question, 
            level=detected_level, 
            context_docs=relevant_docs
        )
        
        if not response_text:
            raise HTTPException(status_code=500, detail="Failed to generate response")
        
        print(f"✓ Generated response ({len(response_text)} chars)")
        
        # Generate audio
        print("⏳ Generating speech...")
        audio_file_path = await synthesize_speech_gtts(response_text)
        print(f"✓ Audio generated: {audio_file_path}")
        
        return {
            "question": question,
            "answer": response_text,
            "audio_url": f"/static/audio/{audio_file_path}",
            "level": detected_level,
            "level_description": get_level_description(detected_level),
            "sources": len(relevant_docs)
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ Error in answer_question: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except:
                pass

@app.post("/api/tutor/question_text")
async def answer_question_text(request_data: dict):
    """
    NEW: Dynamic level detection per query (text version)
    """
    try:
        question = request_data.get("question", "")
        
        if not question:
            raise HTTPException(status_code=400, detail="No question provided")
        
        print(f"✓ Text question: '{question}'")
        
        # 🔥 NEW: Detect level from the question
        detected_level = detect_complexity_level(question)
        print(f"✓ Detected level: {detected_level}")
        
        # Search RAG
        relevant_docs = []
        try:
            relevant_docs = rag.search(query=question, level=detected_level, k=5)
            print(f"✓ Found {len(relevant_docs)} relevant documents")
        except Exception as e:
            print(f"⚠️ RAG error: {e}")
        
        # Generate response
        response_text = await generate_response_groq(
            question=question,
            level=detected_level,
            context_docs=relevant_docs
        )
        
        # Generate audio
        audio_file_path = await synthesize_speech_gtts(response_text)
        
        return {
            "question": question,
            "answer": response_text,
            "audio_url": f"/static/audio/{audio_file_path}",
            "level": detected_level,
            "level_description": get_level_description(detected_level),
            "sources": len(relevant_docs)
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ Error in question_text: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
