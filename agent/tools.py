"""
Standalone tool functions called by the LangGraph agent nodes.
Kept separate from graph.py for testability.
"""

import json
import re

from langchain_ollama import OllamaLLM

from rag.retriever import search_parts

# Shared LLM instance (phi3:mini)
_llm = OllamaLLM(model="phi3:mini", temperature=0.1)


# ── Tool 1: Analyze fault ─────────────────────────────────────────────────────

FAULT_ANALYSIS_PROMPT = """You are an expert field equipment diagnostic technician.
Analyze the following fault description and extract structured information.

Fault description:
{fault_description}

Respond with ONLY a valid JSON object (no markdown, no explanation) with these exact keys:
{{
  "equipment_type": "type/model of equipment if mentioned, else 'Unknown'",
  "symptoms": ["list", "of", "observed", "symptoms"],
  "severity": "Critical | High | Medium | Low",
  "likely_root_cause": "one sentence describing probable root cause",
  "search_keywords": ["keywords", "for", "parts", "search"]
}}"""


def analyze_fault(fault_description: str) -> dict:
    """Use LLM to extract structured fault analysis from raw description."""
    prompt = FAULT_ANALYSIS_PROMPT.format(fault_description=fault_description)
    raw = _llm.invoke(prompt)

    # Extract JSON from response (handle cases where LLM adds extra text)
    json_match = re.search(r'\{.*\}', raw, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

    # Fallback if JSON parsing fails
    return {
        "equipment_type": "Unknown",
        "symptoms": [fault_description[:100]],
        "severity": "Unknown",
        "likely_root_cause": "Unable to parse — see raw description",
        "search_keywords": fault_description.split()[:6],
    }


# ── Tool 2: Look up parts ─────────────────────────────────────────────────────

def lookup_parts(fault_analysis: dict) -> list[dict]:
    """Build a search query from fault analysis and retrieve top 5 parts from FAISS."""
    keywords = fault_analysis.get("search_keywords", [])
    symptoms = fault_analysis.get("symptoms", [])
    equipment = fault_analysis.get("equipment_type", "")

    query_parts = []
    if equipment and equipment != "Unknown":
        query_parts.append(equipment)
    query_parts.extend(symptoms[:3])
    query_parts.extend(keywords[:4])

    query = " ".join(query_parts) if query_parts else "equipment fault repair"
    return search_parts(query, k=5)


# ── Tool 3: Generate recommendations ─────────────────────────────────────────

RECOMMENDATIONS_PROMPT = """You are a senior field equipment technician advising on parts selection.

Fault Analysis:
- Equipment: {equipment_type}
- Symptoms: {symptoms}
- Root Cause: {likely_root_cause}
- Severity: {severity}

Candidate Parts (from inventory):
{parts_list}

Select the TOP 3 most relevant parts for this fault. For each part respond with ONLY a valid JSON array:
[
  {{
    "rank": 1,
    "sku": "SKU code",
    "name": "Part name",
    "confidence": "High | Medium | Low",
    "reason": "One sentence explaining why this part addresses the fault",
    "price_usd": 0.00,
    "availability": "In Stock | Low Stock | On Order"
  }}
]

Return ONLY the JSON array, no other text."""


def generate_recommendations(fault_analysis: dict, retrieved_parts: list[dict]) -> list[dict]:
    """Use LLM to rank and explain the top 3 parts for the fault."""
    parts_list_str = ""
    for i, item in enumerate(retrieved_parts, 1):
        p = item["part"]
        parts_list_str += (
            f"{i}. [{p.get('sku', 'N/A')}] {p.get('name', 'Unknown')} — "
            f"{p.get('category', '')} — "
            f"Symptoms addressed: {', '.join(p.get('symptoms_addressed', []))} — "
            f"${p.get('price_usd', 0):.2f} — {p.get('availability', 'Unknown')}\n"
        )

    prompt = RECOMMENDATIONS_PROMPT.format(
        equipment_type=fault_analysis.get("equipment_type", "Unknown"),
        symptoms=", ".join(fault_analysis.get("symptoms", [])),
        likely_root_cause=fault_analysis.get("likely_root_cause", "Unknown"),
        severity=fault_analysis.get("severity", "Unknown"),
        parts_list=parts_list_str,
    )

    raw = _llm.invoke(prompt)

    # Extract JSON array
    json_match = re.search(r'\[.*\]', raw, re.DOTALL)
    if json_match:
        try:
            recs = json.loads(json_match.group())
            # Enrich with full part data for the PDF
            for rec in recs:
                for item in retrieved_parts:
                    if item["part"].get("sku") == rec.get("sku"):
                        rec["part_data"] = item["part"]
                        break
            return recs[:3]
        except json.JSONDecodeError:
            pass

    # Fallback: return top-3 retrieved parts directly
    fallback = []
    for i, item in enumerate(retrieved_parts[:3], 1):
        p = item["part"]
        fallback.append({
            "rank": i,
            "sku": p.get("sku", "N/A"),
            "name": p.get("name", "Unknown"),
            "confidence": "Low",
            "reason": "Selected by semantic similarity (LLM ranking unavailable)",
            "price_usd": p.get("price_usd", 0.0),
            "availability": p.get("availability", "Unknown"),
            "part_data": p,
        })
    return fallback
