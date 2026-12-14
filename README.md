# Industrial Drone & Hardware Technical Manual Assistant

**Project 3 · AeroVantage X9 · Hitech GenAI Biweekly Part 2**

This Python assistant retrieves evidence from the assigned 50-page X9 manual and returns a sentence with its PDF page number. The assessment produced three cited answers and two abstentions. [Open the generated JSON](results.json) for the exact function outputs.

## Run locally

Save the assigned `aerovantage_x9_drone_manual_50p.pdf` beside `rag.py` or set the environment variable `X9_PDF` to its full path. The assessment document and vector store stay on your machine. No model service, API key or internet connection is used during retrieval.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python assess.py
python rag.py "What is the maximum sustained wind speed?"
```

## Architecture and workflow

1. **Ingest.** Verify the assigned PDF fingerprint and read its 50 pages with pypdf. Keep physical page numbers starting at 1.
2. **Chunk.** Join wrapped lines within each numbered clause or bullet. Slide a window of two entries by one entry without crossing pages. The manual yields 149 chunks.
3. **Embed.** Convert normalized words and word pairs to 4,096-dimensional, L2-normalized feature-hashing vectors. The same deterministic encoder serves documents and questions.
4. **Persist.** Store text, page metadata, IDs and vectors in a local ChromaDB collection under `.chroma/`. A completed collection with the correct count skips document embedding on subsequent launches.
5. **Retrieve.** Run cosine nearest-neighbor search in ChromaDB. Compare the sentences from the ten nearest chunks against the question.
6. **Answer.** Return a directly supported sentence and its page. If no sentence meets the evidence requirements, return `{"answer": "[not found]", "sources": []}`.

## Expected answers and generated results

### Q1. What does the diagnostic LED pattern of three rapid red flashes followed by two solid amber flashes indicate on the X9 flight controller?

**Expected**  Primary IMU magnetometer calibration fault and compass interference lockout (ERR_IMU_MAG_07)

**Generated**  3 Rapid Red Flashes followed by 2 Solid Amber Flashes: Indicates a Primary IMU Magnetometer Calibration Fault and Compass Interference Lockout (Error Code ERR_IMU_MAG_07).

**Source**  Page 12

### Q2. Can the AeroVantage X9 be used for underwater sonar mapping at a depth of 50 metres?

**Expected**  [not found]

**Generated**  [not found]

**Source**  None, no supporting passage

### Q3. At what minimum per-cell voltage, in volts, does the X9 trigger a forced emergency Return-to-Home (RTH) landing?

**Expected**  3.45 volts per cell

**Generated**  Stage 2 Forced Emergency Return-to-Home (RTH): Triggered automatically when any cell drops to a minimum threshold of 3.45 Volts per cell.

**Source**  Page 29

### Q4. What is the maximum sustained wind speed at which the X9 is certified to operate safely?

**Expected**  38 knots (70 km/h or 19.5 m/s)

**Generated**  The AeroVantage X9 is certified for safe industrial flight operations in maximum sustained wind speeds of 38 knots (equivalent to 70 km/h or 19.5 m/s).

**Source**  Page 44

### Q5. Who is the current Chief Executive Officer of DJI Innovations?

**Expected**  [not found]

**Generated**  [not found]

**Source**  None, no supporting passage

## Execution screenshot

![Assessment run showing all five questions, three cited answers and two abstentions](execution.png)

The screenshot shows the HTML report written by `python assess.py`. Each run also writes [results.json](results.json), with one record per question in the original order. Open `assessment.html` locally after running the assessment to inspect the output or print it.

## How the evidence was checked

The expected answers above come from reading the assigned manual. The application never reads the README, test assertions, assessment output or answer key during retrieval.

| Question | Evidence reviewed | Interpretation |
| --- | --- | --- |
| Q1 | Page 12, section 3.2 | The sequence specifies both a calibration fault and a lockout. The code identifies that particular combination. |
| Q2 | All 50 pages | The manual supplies no evidence for underwater sonar mapping at the stated depth. The assistant abstains without inferring feasibility. |
| Q3 | Page 29, section 6.4 | Stage 2 is the forced return threshold. The nearby Stage 1 warning and Stage 3 automatic landing have different values. |
| Q4 | Page 44, section 9.3 | The cited sentence gives the sustained limit and both equivalents. These units are transcribed directly. |
| Q5 | All 50 pages | The manual does not identify the requested executive. No online lookup is performed. |

## Calling the assistant from Python

```python
from rag import answer

result = answer("What does solid green indicate?")
print(result["answer"])
print(result["sources"])
```

The requested interface is `def answer(question: str) -> dict`. The dictionary contains an answer string and a list of integer PDF pages. An abstention uses exactly `[not found]` in the answer field with an empty source list. A missing or invalid input file raises an error so that an ingestion failure is visible.

## Implementation details

### Document processing

The input is the original assessment file. Its SHA-256 fingerprint is checked before the collection is opened. Two byte variants with identical extracted text on all 50 pages were verified. Supply only one copy. A modified or reprinted PDF may fail this check.

The parser removes repeated page headers, footers, section labels and compliance boilerplate. It keeps numbered paragraphs and bullet text, including numbers, decimal points and error codes. For example, three adjacent entries A, B and C yield windows A+B, B+C and C. The previous entry provides context for its neighbor while the final short window remains independently searchable. The page and position determine a stable identifier such as `p29-c02`.

### Retrieval and answer selection

```mermaid
flowchart LR
    A[Assigned PDF] --> B[Page-aware chunks]
    B --> C[Feature hashing]
    C --> D[(Local ChromaDB)]
    E[Question] --> F[Same encoder]
    F --> G[Cosine search]
    D --> G
    G --> H[Sentence scoring]
    H --> I[Excerpt and page]
    H --> J[Abstention]
```

The encoder lowercases text, normalizes spelled-out digits and removes common words. Word pairs preserve local order, which helps distinguish diagnostic patterns. Feature hashing requires no model download or training data. The original document text stays alongside the embedding so normalized tokens never replace the source wording.

A sentence must match at least two distinct question terms, cover at least half of the normalized query terms and contain every explicit number in the query. The score rewards matching words and applies a small penalty for long sentences. The best qualifying sentence becomes the response. This is extractive RAG. It can miss paraphrases with little shared wording, and lexical overlap alone cannot guarantee that a passage answers every possible question. The source page makes the selection auditable.

### Persistence and configuration

| Environment variable | Default | Purpose |
| --- | --- | --- |
| `X9_PDF` | `aerovantage_x9_drone_manual_50p.pdf` beside the code | Location of the supplied manual |
| `X9_DB` | `.chroma/` beside the code | Directory for the local persistent database |

The collection name includes the index version and a PDF fingerprint prefix. The program upserts stable chunk IDs, then records a completion flag and a row count. A later process checks those values before reusing the index. Each new question still gets its own query vector. To test a fresh build without affecting existing data, set `X9_DB` to a new directory. Change the index version if the chunking or encoding rules change.

No API keys are required. The project reads settings from the process environment. Git ignores the source PDF, local vector store, virtual environment and local secret files.

## Reproducing the checks

Tested with Python 3.14.5. The Python package versions used for this run are pinned in [requirements.txt](requirements.txt).

```bash
python assess.py
python -m unittest -v
python assess.py
```

The tests check all five responses, verify that cited text occurs on the returned page, distinguish nearby battery stages, check the green status indicator, reject unsupported examples and reopen the collection with embedding generation disabled. The two assessment runs should produce identical JSON.

| File | Role |
| --- | --- |
| [rag.py](rag.py) | Ingestion, chunking, embeddings, persistence, retrieval and answer function |
| [assess.py](assess.py) | Five-question runner and JSON export |
| [report.py](report.py) | Offline HTML report generation |
| [test_rag.py](test_rag.py) | Integration tests and source checks |
| [results.json](results.json) | Generated assessment responses |
| [execution.png](execution.png) | Screenshot of the generated report |
