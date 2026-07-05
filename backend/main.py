import uuid, random
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# ponytail: static bank, expand by editing the list
QUESTIONS = {
    "Google": [
        {"type": "coding", "question": "Implement a function to find the longest substring without repeating characters."},
        {"type": "system", "question": "Design a URL shortener like bit.ly."},
        {"type": "behavioral", "question": "Tell me about a time you led a difficult project."},
    ],
    "Meta": [
        {"type": "coding", "question": "Given an array of integers, return the two numbers that sum to a target."},
        {"type": "system", "question": "Design the newsfeed for Facebook."},
        {"type": "behavioral", "question": "How do you handle tight deadlines?"},
    ],
    "Apple": [
        {"type": "coding", "question": "Reverse a linked list recursively."},
        {"type": "system", "question": "Design the camera app for iPhone."},
        {"type": "behavioral", "question": "Tell me about a product you're proud of shipping."},
    ],
    "OpenAI": [
        {"type": "coding", "question": "Implement attention mechanism from scratch."},
        {"type": "system", "question": "Design a system to fine-tune LLMs at scale."},
        {"type": "behavioral", "question": "What's the most interesting research paper you've read recently?"},
    ],
    "Generic SWE": [
        {"type": "coding", "question": "Check if a binary tree is balanced."},
        {"type": "system", "question": "Design a chat application."},
        {"type": "behavioral", "question": "Describe a bug you debugged that took longer than expected."},
    ],
}

FOLLOW_UPS = [
    "Can you explain the trade-offs in your approach?",
    "What would you do differently if the input size was 10x larger?",
    "How would you test this solution?",
    "What's the time and space complexity?",
    "Good point. How would you handle edge cases?",
]

# ponytail: in-memory sessions, TTL not enforced (YAGNI for demo)
sessions = {}

@app.post("/start-interview")
async def start_interview(data: dict):
    company = data.get("company", "Generic SWE")
    role = data.get("role", "Software Engineer")
    session_id = str(uuid.uuid4())
    pool = QUESTIONS.get(company, QUESTIONS["Generic SWE"])
    random.shuffle(pool)
    sessions[session_id] = {"company": company, "role": role, "questions": pool, "answers": [], "idx": 0}
    return {"session_id": session_id, "question": pool[0]["question"], "type": pool[0]["type"], "total": len(pool)}

@app.post("/answer")
async def answer(data: dict):
    sid = data.get("session_id", "")
    ans = data.get("answer", "")
    sess = sessions.get(sid)
    if not sess:
        return {"error": "Session not found"}
    sess["answers"].append(ans)
    sess["idx"] += 1
    if sess["idx"] >= len(sess["questions"]):
        return {"follow_up": None, "is_final": True}
    if random.random() < 0.5:
        return {"follow_up": random.choice(FOLLOW_UPS), "is_final": False}
    q = sess["questions"][sess["idx"]]
    return {"follow_up": q["question"], "is_final": False, "type": q["type"]}

@app.get("/feedback")
async def feedback(session_id: str = ""):
    sess = sessions.get(session_id)
    if not sess:
        return {"error": "Session not found"}
    n = len(sess["answers"])
    return {
        "company": sess["company"],
        "role": sess["role"],
        "questions_answered": n,
        "scores": {"Technical": min(90, n * 18), "Communication": min(85, n * 17), "ProblemSolving": min(88, n * 18), "CompanyFit": min(80, n * 16)},
        "overall": min(85, n * 17),
        "strengths": ["Clear communication", "Logical reasoning"],
        "weaknesses": ["Could explore more edge cases", "Consider time complexity more explicitly"],
        "summary": f"Answered {n} questions for {sess['company']}. Practice more coding problems to improve.",
    }
