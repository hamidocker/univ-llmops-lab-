import json
import os
from pathlib import Path
from openai import AzureOpenAI

def retrieve_docs(question: str, role: str = "student") -> list[dict]:
    """Step 1: Filter docs by ACL & freshness BEFORE sending to the LLM (Slide 14)."""
    cfg = json.loads(Path("config/settings.json").read_text())
    docs = json.loads(Path("docs/policies.json").read_text())
    words = {w.strip("?.,!").lower() for w in question.split() if len(w) > 3}

    matches = []
    for d in docs:
        if cfg["enforce_acl"] and role != "staff" and d["access_level"] == "staff":
            continue  # Block staff-only secrets from students!
        if cfg["exclude_archived"] and d["status"] == "archived":
            continue  # Block outdated policies!
        if any(w in d["text"].lower() for w in words):
            matches.append(d)
    return matches

def ask(question: str, role: str = "student") -> dict:
    """Step 2: Call Microsoft Foundry gpt-5-mini with ONLY authorised evidence."""
    cfg = json.loads(Path("config/settings.json").read_text())
    system_prompt = Path(cfg["prompt_file"]).read_text().strip()
    docs = retrieve_docs(question, role=role)

    if not docs:
        return {"retrieved": [], "answer": "No authorised university policy found for this question."}

    evidence = "\n".join(f"[{d['doc_id']}]: {d['text']}" for d in docs)
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
    api_key = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
    model = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5-mini")

    # Call live Microsoft Foundry MaaS endpoint if configured (graceful fallback otherwise)
    if endpoint and api_key:
        client = AzureOpenAI(azure_endpoint=endpoint, api_key=api_key, api_version="2025-04-01-preview")
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Question: {question}\n\nEvidence:\n{evidence}"},
            ],
            max_completion_tokens=1000,
        )
        answer = (resp.choices[0].message.content or "").strip()
    else:
        answer = f"Grounded answer [{docs[0]['doc_id']}]: {docs[0]['text']}"

    return {"retrieved": [d["doc_id"] for d in docs], "answer": answer}

if __name__ == "__main__":
    print("Student asks extension  ->", ask("How do I request a coursework extension?", role="student"))
    print("Student asks staff code ->", ask("What is the exam moderation code?", role="student"))
    print("Staff asks staff code   ->", ask("What is the exam moderation code?", role="staff"))
