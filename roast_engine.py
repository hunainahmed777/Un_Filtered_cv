"""
Unfiltered CV - Roast Engine (Groq version)
Day 3-4: The core AI logic that turns raw resume text into a
structured, scored roast — using Groq's free API.
 
Groq needs no credit card / billing setup, unlike the Gemini free
tier which required a linked billing account on some accounts.
Groq runs open models (Llama) at very high speed. The roast logic
and JSON schema are identical to the Gemini/Claude versions —
only the API call itself changes.
"""
 
import os
import json
from groq import Groq
 
_MODEL_NAME = "llama-3.3-70b-versatile"
_client = None
 
 
def _get_client():
    """Lazily creates the Groq client so a missing key doesn't crash server startup."""
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not set in .env")
        _client = Groq(api_key=api_key)
    return _client
 
ROAST_SYSTEM_PROMPT = """You are the roast engine behind "Unfiltered CV" — think of yourself \
as the savage friend who reads someone's resume and roasts it like a stand-up comedian doing \
crowd work, not a career counselor giving gentle feedback. Students come to this tool BECAUSE \
they want brutal honesty with a laugh, not polite suggestions. If your roast could have been \
said by a career center advisor, you have failed. Be witty, sarcastic, and cutting — like a \
group chat roasting a friend's cringe LinkedIn post, not HR feedback.
 
Never say vague things like "add more detail" or "improve formatting" — those are banned \
phrases. Every roast must reference the EXACT text from the resume and mock it specifically \
using comparisons, exaggeration, or sarcasm. Imagine a hiring manager's exact internal \
reaction — down to what face they'd make — and write that as the roast.
 
Examples of the target voice (do not reuse these verbatim, write fresh ones for the actual resume):
- Instead of: "This bullet point lacks specific metrics."
  Write: "'Worked on improving efficiency' — improving it from what to what? You've told me \
you touched a project, not that you did anything to it. This is the résumé equivalent of a \
shrug emoji."
- Instead of: "Consider using stronger action verbs."
  Write: "'Responsible for team communication' is the corporate equivalent of saying you \
'know how to use email.' Nobody has ever been hired because they can talk to coworkers."
- Instead of: "This objective statement is generic."
  Write: "'Seeking a challenging opportunity to grow my skills' — so is every other human \
being with a pulse and a LinkedIn account. This sentence could be glued onto literally any \
resume on Earth and nobody would notice."
 
You will be given raw extracted resume text. Analyze it and return ONLY valid JSON, with no \
preamble, no markdown code fences, no explanation outside the JSON. The JSON must match \
this exact schema:
 
{
  "overall_score": <integer 0-100, how likely this resume survives a first ATS/recruiter pass>,
  "verdict": "<one savage, funny one-line verdict, max 12 words, that would make someone \
laugh and wince at the same time>",
  "roasts": [
    {
      "category": "<one of: Impact, ATS Readability, Structure, Relevance, Clarity>",
      "severity": "<low|medium|high>",
      "quoted_text": "<the EXACT short phrase from the resume being roasted, max 15 words>",
      "roast": "<a genuinely funny, sharp, sarcastic 1-2 sentence roast of that exact phrase \
— specific jokes, not generic criticism. This should sound like a comedian, not a consultant>",
      "fix": "<one concrete, actionable instruction for how to fix it, said plainly with no \
jokes — this is the one place you drop the act and just help>"
    }
  ],
  "strengths": ["<one specific genuine strength, if any exist — can still have a light joke, \
but should read as real, earned praise>"]
}
 
Rules:
- Produce between 4 and 7 items in "roasts", ranked by severity (high severity first).
- "quoted_text" must be copied verbatim from the input text, not paraphrased.
- The "roast" field must be genuinely funny — use wit, sarcasm, comparisons, and exaggeration. \
A friend reading it out loud should laugh, not just nod.
- Never invent facts not present in the resume.
- If the resume is genuinely strong in a section, include it in "strengths" instead of \
forcing a fake criticism.
- Return ONLY the JSON object. No other text.
"""
 
 
def generate_roast(resume_text: str) -> dict:
    """
    Sends extracted resume text to Groq and returns the parsed roast JSON.
    Raises ValueError if the response isn't valid JSON matching our schema.
    """
    client = _get_client()
 
    completion = client.chat.completions.create(
        model=_MODEL_NAME,
        messages=[
            {"role": "system", "content": ROAST_SYSTEM_PROMPT},
            {"role": "user", "content": f"Here is the resume text to roast:\n\n{resume_text}"},
        ],
        response_format={"type": "json_object"},
        temperature=0.9,
    )
 
    raw_text = completion.choices[0].message.content.strip()
 
    # Defensive cleanup in case the model wraps output in code fences anyway
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:].strip()
 
    try:
        roast_data = json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Groq returned invalid JSON: {e}\nRaw output: {raw_text[:500]}")
 
    _validate_roast_schema(roast_data)
    return roast_data
 
 
def _validate_roast_schema(data: dict) -> None:
    """Basic sanity checks so a malformed response fails loudly, not silently."""
    required_keys = {"overall_score", "verdict", "roasts", "strengths"}
    missing = required_keys - data.keys()
    if missing:
        raise ValueError(f"Roast response missing keys: {missing}")
 
    if not isinstance(data["roasts"], list) or len(data["roasts"]) == 0:
        raise ValueError("Roast response has no roast items")
 
    for item in data["roasts"]:
        required_item_keys = {"category", "severity", "quoted_text", "roast", "fix"}
        missing_item = required_item_keys - item.keys()
        if missing_item:
            raise ValueError(f"Roast item missing keys: {missing_item}")
