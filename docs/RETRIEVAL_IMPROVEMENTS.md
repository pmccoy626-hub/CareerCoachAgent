# Retrieval Improvement Strategies

This document outlines various levers we can pull to improve the RAG retrieval system when the agent says "I didn't find anything" despite relevant content existing.

## Current System Analysis

### Current Configuration
- **Embedding Model**: `text-embedding-3-small` (default)
- **Chunk Size**: 1000 characters
- **Chunk Overlap**: 200 characters
- **Top K**: 5 chunks
- **Similarity Search**: ChromaDB's default similarity search
- **No Score Threshold**: All results returned regardless of quality
- **No Query Processing**: Raw queries used directly

### Potential Issues
1. **Low similarity scores** - Results might be below useful threshold
2. **Query-embedding mismatch** - User queries don't match document language
3. **Chunking strategy** - Important context split across chunks
4. **No re-ranking** - Best results might not be at top
5. **No query expansion** - Single query phrasing might miss relevant content

---

## Improvement Levers

### 1. Similarity Score Thresholds

**Problem**: Low-quality results are being returned, causing the LLM to say "nothing found"

**Solution**: Add a minimum similarity score threshold

**Implementation**:
- Add `min_score` parameter to `VectorStore.search()`
- Filter results below threshold
- Make threshold configurable (e.g., 0.5-0.8 depending on use case)

**Trade-offs**:
- ✅ Filters out irrelevant results
- ❌ Might be too strict and filter out valid results
- ⚠️ Need to tune threshold based on data

**Code Location**: `src/ingestion/vector_store.py` → `search()` method

---

### 2. Query Expansion & Rewriting

**Problem**: User queries might not match the language/style of documents

**Solution**: Expand or rewrite queries before embedding

**Strategies**:
- **Synonym expansion**: Add synonyms to query
- **LLM-based rewriting**: Use LLM to rewrite query in document style
- **Multi-query generation**: Generate multiple query variations and combine results
- **Hybrid search**: Combine semantic + keyword search

**Implementation Options**:
```python
# Option 1: Simple synonym expansion
def expand_query(query: str) -> List[str]:
    # Use wordnet, or LLM to generate synonyms
    pass

# Option 2: LLM-based rewriting
def rewrite_query_for_retrieval(query: str) -> str:
    # Use LLM to rewrite in style of documents
    pass

# Option 3: Multi-query generation
def generate_query_variations(query: str) -> List[str]:
    # Generate 3-5 variations, search each, combine results
    pass
```

**Trade-offs**:
- ✅ Can find content with different terminology
- ✅ More robust to query phrasing
- ❌ Adds latency
- ❌ Might retrieve less relevant results

**Code Location**: `src/agent/rag_chain.py` → `retrieve_context()` method

---

### 3. Increase Top-K Retrieval

**Problem**: Only retrieving 5 chunks might miss relevant content

**Solution**: Retrieve more chunks, then filter/rerank

**Implementation**:
- Increase `top_k` from 5 to 10-20
- Use re-ranking to select best chunks
- Or use MMR (Maximal Marginal Relevance) for diversity

**Trade-offs**:
- ✅ More likely to find relevant content
- ❌ More tokens in context (cost + latency)
- ❌ Might include more noise

**Code Location**: `src/agent/rag_chain.py` → `__init__()` and `retrieve_context()`

---

### 4. Re-ranking Results

**Problem**: Vector similarity might not perfectly align with relevance

**Solution**: Re-rank retrieved chunks using cross-encoder or LLM

**Strategies**:
- **Cross-encoder model**: More accurate than bi-encoder (slower)
- **LLM-based re-ranking**: Use LLM to score relevance
- **Hybrid scoring**: Combine similarity score + keyword match + metadata

**Implementation**:
```python
def rerank_results(query: str, chunks: List[Dict], top_n: int = 5):
    # Score each chunk for relevance to query
    # Return top_n best chunks
    pass
```

**Trade-offs**:
- ✅ Better relevance ordering
- ✅ Can catch edge cases
- ❌ Adds latency (especially LLM-based)
- ❌ Additional complexity

**Code Location**: New method in `src/agent/rag_chain.py`

---

### 5. Chunking Strategy Improvements

**Problem**: Current chunking might split important context

**Solutions**:

#### 5a. Semantic Chunking
- Use embeddings to find natural breakpoints
- Chunk by semantic similarity rather than character count
- Preserve complete thoughts/concepts

#### 5b. Overlapping Windows
- Increase overlap from 200 to 300-400 chars
- Ensures context isn't lost at boundaries

#### 5c. Hierarchical Chunking
- Create multiple chunk sizes (small, medium, large)
- Retrieve from appropriate level based on query

#### 5d. Metadata-Enhanced Chunking
- Chunk by sections/chapters if available
- Preserve document structure

**Trade-offs**:
- ✅ Better context preservation
- ✅ More relevant chunks
- ❌ Requires re-ingestion
- ❌ More complex implementation

**Code Location**: `src/ingestion/text_splitter.py`

---

### 6. Embedding Model Upgrade

**Problem**: `text-embedding-3-small` might not be optimal

**Solution**: Try different embedding models

**Options**:
- `text-embedding-3-large` - Better quality, more expensive
- `text-embedding-ada-002` - Older but proven
- Domain-specific models if available

**Trade-offs**:
- ✅ Better semantic understanding
- ❌ Requires re-embedding all documents
- ❌ Higher cost (for larger models)

**Code Location**: `config/settings.py` → `EMBEDDING_MODEL`

---

### 7. Hybrid Search (Semantic + Keyword)

**Problem**: Pure semantic search might miss exact keyword matches

**Solution**: Combine vector search with keyword/BM25 search

**Implementation**:
- Use ChromaDB's hybrid search (if available)
- Or combine results from vector search + keyword search
- Weight and merge results

**Trade-offs**:
- ✅ Catches both semantic and exact matches
- ✅ More robust
- ❌ More complex
- ❌ Need to tune weighting

**Code Location**: `src/ingestion/vector_store.py` → `search()` method

---

### 8. MMR (Maximal Marginal Relevance)

**Problem**: Top results might be very similar to each other

**Solution**: Use MMR to ensure diversity in retrieved chunks

**Implementation**:
- Retrieve more chunks (e.g., 20)
- Use MMR to select diverse top-k (e.g., 5)
- Balances relevance and diversity

**Trade-offs**:
- ✅ More diverse context
- ✅ Avoids redundant information
- ❌ Might miss highly relevant but similar chunks

**Code Location**: `src/ingestion/vector_store.py` → `search()` method

---

### 9. Query Preprocessing

**Problem**: Raw user queries might not be optimal for retrieval

**Solution**: Preprocess queries before embedding

**Strategies**:
- Remove stop words (or keep them - test both)
- Normalize text
- Extract key phrases
- Handle typos/misspellings

**Trade-offs**:
- ✅ Can improve matching
- ⚠️ Might hurt if stop words are important
- ⚠️ Need to test impact

**Code Location**: `src/agent/rag_chain.py` → `retrieve_context()` method

---

### 10. Context Window Optimization

**Problem**: Retrieved context might not be formatted optimally

**Solution**: Improve how context is formatted and presented to LLM

**Strategies**:
- Add relevance scores to context
- Highlight key passages
- Order chunks by relevance
- Add metadata context (source, chapter, etc.)

**Trade-offs**:
- ✅ Better LLM understanding
- ✅ More useful citations
- ⚠️ Minor impact compared to retrieval quality

**Code Location**: `src/agent/rag_chain.py` → `format_context()` method

---

### 11. Prompt Engineering for Retrieval

**Problem**: LLM might be too strict in saying "nothing found"

**Solution**: Adjust prompts to be more lenient with partial matches

**Strategies**:
- Change system prompt to encourage using partial matches
- Add instructions to synthesize from multiple chunks
- Reduce emphasis on "only use if perfect match"

**Trade-offs**:
- ✅ Quick to implement
- ✅ Can help immediately
- ❌ Might lead to hallucination if too lenient

**Code Location**: `src/agent/rag_chain.py` → `prompt_template` and `src/agent/agent.py` → system prompt

---

### 12. Metadata Filtering & Boosting

**Problem**: Not leveraging document metadata effectively

**Solution**: Use metadata to filter or boost results

**Strategies**:
- Boost results from certain sources
- Filter by document type
- Use metadata in scoring

**Trade-offs**:
- ✅ Can prioritize trusted sources
- ✅ More control
- ❌ Requires good metadata

**Code Location**: `src/ingestion/vector_store.py` → `search()` method

---

### 13. Two-Stage Retrieval

**Problem**: Single-stage retrieval might miss content

**Solution**: Use coarse-to-fine retrieval

**Implementation**:
1. First stage: Retrieve many chunks (e.g., 50) with broad query
2. Second stage: Re-rank or filter to top-k (e.g., 5) with refined query

**Trade-offs**:
- ✅ More thorough search
- ✅ Better final results
- ❌ Higher latency
- ❌ More complex

**Code Location**: New method in `src/agent/rag_chain.py`

---

### 14. Query Understanding & Intent Detection

**Problem**: Queries might need interpretation

**Solution**: Understand query intent before retrieval

**Strategies**:
- Classify query type (factual, advice, comparison, etc.)
- Extract entities and key concepts
- Determine scope (specific vs. general)

**Trade-offs**:
- ✅ More targeted retrieval
- ✅ Better query formulation
- ❌ Adds complexity
- ❌ Might over-engineer

**Code Location**: New module or method in `src/agent/`

---

### 15. Feedback Loop & Learning

**Problem**: No way to learn from failures

**Solution**: Track retrieval failures and improve

**Strategies**:
- Log queries that return "nothing found"
- Manually verify if content exists
- Use feedback to tune parameters
- A/B test different strategies

**Trade-offs**:
- ✅ Continuous improvement
- ✅ Data-driven optimization
- ❌ Requires infrastructure
- ❌ Time investment

**Code Location**: New logging/analytics module

---

## Recommended Implementation Order

### Phase 1: Quick Wins (Low effort, high impact)
1. **Add similarity score threshold** - Easy, immediate filtering
2. **Increase top-k** - Simple parameter change
3. **Improve prompt engineering** - Quick text changes
4. **Add query preprocessing** - Basic text normalization

### Phase 2: Medium Effort (Moderate complexity)
5. **Query expansion/rewriting** - LLM-based query improvement
6. **Re-ranking** - Cross-encoder or LLM-based
7. **MMR for diversity** - If ChromaDB supports it
8. **Better context formatting** - Improve how chunks are presented

### Phase 3: Higher Effort (Requires re-ingestion)
9. **Chunking strategy improvements** - Semantic chunking, more overlap
10. **Embedding model upgrade** - Test larger models
11. **Hybrid search** - Combine semantic + keyword

### Phase 4: Advanced (Long-term)
12. **Two-stage retrieval** - Coarse-to-fine approach
13. **Query understanding** - Intent detection
14. **Feedback loop** - Analytics and learning

---

## Testing Strategy

1. **Use the test suite** (`tests/test_retrieval.py`) to establish baseline
2. **Create test cases** with known queries and expected results
3. **Measure improvements**:
   - Retrieval recall (did we find relevant content?)
   - Retrieval precision (are results relevant?)
   - Response quality (does LLM use the content?)
4. **A/B test** different configurations
5. **Track metrics** over time

---

## Configuration Parameters to Tune

Create a configuration file for easy experimentation:

```python
RETRIEVAL_CONFIG = {
    'top_k': 10,  # Increase from 5
    'min_score': 0.6,  # Add threshold
    'use_query_expansion': True,
    'use_reranking': True,
    'rerank_top_n': 5,
    'mmr_diversity': 0.5,
    'chunk_size': 1000,
    'chunk_overlap': 300,  # Increase from 200
}
```

---

## Next Steps

1. ✅ Run retrieval test suite to establish baseline
2. Implement Phase 1 improvements
3. Test and measure impact
4. Iterate based on results
5. Move to Phase 2 if needed




