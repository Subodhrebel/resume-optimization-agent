import json
import requests
from datetime import date
import sys

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "mistral"   # Change if your model name is different

SYSTEM_PROMPT = """
You are a Resume Optimization Agent.

Your goals:
- Rewrite resume bullets to emphasize measurable impact
- Align content with the target role
- Preserve factual accuracy (do not invent experience)
- Keep language ATS-friendly and concise

Return ONLY valid JSON with this schema:

{
  "optimized_experience": [],
  "optimized_skills": [],
  "summary_suggestion": ""
}
"""

def read_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def call_ollama(prompt):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "system": SYSTEM_PROMPT,
            "stream": False
        }
    )

    if response.status_code != 200:
        raise Exception(f"Ollama error: {response.text}")

    return response.json()["response"]

def optimize_resume(resume_text, job_text):
    try:
        prompt = f"""
RESUME:
{resume_text}

TARGET ROLE:
{job_text}
"""
        output = call_ollama(prompt)

        # Convert string output to JSON
        return json.loads(output)

    except Exception as e:
        print("Error during optimization:", e)
        return None

def save_outputs(data):
    with open("resume_optimized.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("resume_optimized.txt", "w", encoding="utf-8") as f:
        f.write(f"Optimized Resume Output ({date.today()})\n")
        f.write("=" * 45 + "\n\n")

        f.write("Optimized Experience:\n")
        for b in data["optimized_experience"]:
            f.write(f"- {b}\n")

        f.write("\nOptimized Skills:\n")
        for s in data["optimized_skills"]:
            f.write(f"- {s}\n")

        f.write("\nSummary Suggestion:\n")
        f.write(data["summary_suggestion"] + "\n")

def main():
    if len(sys.argv) != 3:
        print("Usage: python agent.py resume.txt job.txt")
        return

    resume_file = sys.argv[1]
    job_file = sys.argv[2]

    resume_text = read_file(resume_file)
    job_text = read_file(job_file)

    optimized = optimize_resume(resume_text, job_text)

    if optimized:
        save_outputs(optimized)
        print("✅ Resume optimization complete using Ollama (localhost).")
    else:
        print("❌ Resume optimization failed.")

if __name__ == "__main__":
    main()