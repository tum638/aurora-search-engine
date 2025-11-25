# Minimal Search Engine

A simple search engine API built with FastAPI.

## Features

- **Fast Search**: Uses an in-memory inverted index for sub-millisecond search lookups.
- **Minimalist**: Python implementation with minimal external dependencies.
- **Type Safe**: Fully typed with Pydantic models.
- **Async**: Non-blocking data ingestion.

## Setup & Run

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Access the API**:
   - Search: `GET /search?q=paris`
   - Docs: `http://127.0.0.1:8000/docs`

## Design Notes (Bonus 1)

### Alternative Approaches Considered

1.  **SQLite with FTS5**:
    *   *Pros*: Persistent storage, robust full-text search capabilities (stemming, ranking), low memory footprint.
    *   *Cons*: Slightly higher latency than in-memory (disk I/O), more complex setup than a simple dict.
    *   *Verdict*: Excellent for production if persistence is needed, but overkill for a minimal in-memory requirement.

2.  **Elasticsearch / Solr**:
    *   *Pros*: Industry standard, scales to petabytes, advanced features (fuzzy search, faceting).
    *   *Cons*: Heavy resource usage (Java JVM), complex operational overhead.
    *   *Verdict*: Too heavy for this specific task.

3.  **Linear Scan**:
    *   *Pros*: Zero indexing time, simplest code (`if term in text`).
    *   *Cons*: O(N) search complexity. As data grows, latency grows linearly.
    *   *Verdict*: It wouldn't scale well to meet the <100ms requirement for larger datasets.

### Selected Approach: In-Memory Inverted Index
We chose a Python dictionary-based inverted index (`Dict[token, Set[id]]`).
*   **Complexity**: O(1) lookup time.
*   **Speed**: Extremely fast (microseconds).
*   **Simplicity**: Easy to implement in pure Python.

## Data Insights (Bonus 2)

### Reducing Latency to <30ms

Our current in-memory solution likely already achieves <10ms processing time. The remaining latency is network overhead and serialization. To guarantee <30ms end-to-end:

1.  **Pagination**: We enforce `page` and `size` parameters to ensure we never serialize and send huge JSON payloads, which is a common cause of latency.
2.  **JSON Serialization**: Use `orjson` instead of the standard `json` library. It is significantly faster at serializing Pydantic models.
3.  **Concurrency**: Run the application with `uvloop` (default in Uvicorn on Linux/Mac) for a faster event loop.
4.  **Caching**: Implement an LRU cache for the `/search` endpoint for frequent queries.
5.  **Keep-Alive**: Ensure the client uses HTTP Keep-Alive to avoid TCP handshake overhead on every request.
