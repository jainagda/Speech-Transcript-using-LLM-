import os
from openai import OpenAI

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def simplify_and_summarize(transcript: str, patient_name: str, doctor_name: str) -> tuple[str, str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        simplified = "Simplified (demo): " + transcript[:1500]
        summary = f"Summary (demo) for {patient_name} & {doctor_name}: " + transcript[:800]
        return simplified, summary

    client = OpenAI(api_key=api_key)

    sys_simple = (
        "You are a clinical communication assistant. Rewrite the doctor's and patient's dialogue "
        "into clear, plain, patient-friendly language. Keep medical facts, avoid jargon, "
        "and keep it concise while preserving key details."
    )
    simple = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role":"system","content":sys_simple},
            {"role":"user","content":f"Transcript:\n{transcript}"}
        ],
        temperature=0.2,
    ).choices[0].message.content

    sys_summary = (
        "Create a structured medical visit summary from the simplified dialogue. "
        "Sections: Chief Concern, History, Exam/Findings (if any), Assessment, Plan, Medications, Follow‑ups, Red‑flags. "
        "Use bullet points. Patient-friendly tone. No PHI beyond provided names."
    )
    summ = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role":"system","content":sys_summary},
            {"role":"user","content":f"Names: Patient={patient_name}, Doctor={doctor_name}. Use these in the header.\nSimplified text:\n{simple}"}
        ],
        temperature=0.2,
    ).choices[0].message.content

    return simple or "", summ or ""