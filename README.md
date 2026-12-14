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

