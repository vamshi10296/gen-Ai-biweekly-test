"""Run the five assessment questions against the persisted manual."""
import json
from rag import ROOT, answer, index
from report import report

QUESTIONS = [
    "What does the diagnostic LED pattern of three rapid red flashes followed by two solid amber flashes indicate on the X9 flight controller?",
    "Can the AeroVantage X9 be used for underwater sonar mapping at a depth of 50 metres?",
    "At what minimum per-cell voltage, in volts, does the X9 trigger a forced emergency Return-to-Home (RTH) landing?",
    "What is the maximum sustained wind speed at which the X9 is certified to operate safely?",
    "Who is the current Chief Executive Officer of DJI Innovations?",
]

if __name__ == "__main__":
    print(f"AeroVantage X9  |  50 pages  |  {index().count()} chunks  |  ChromaDB")
    results = []
    for i, question in enumerate(QUESTIONS, 1):
        result = answer(question)
        results.append({"question": question, **result})
        print(f"\nQ{i}  {question}")
        print(result["answer"], " ", result["sources"] or "")
    (ROOT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    report(results, index().count())
