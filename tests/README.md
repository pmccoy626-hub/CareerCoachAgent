# Retrieval Component Testing

This directory contains comprehensive tests for the RAG retrieval system.

## Quick Start

### Run a single query test:
```bash
python tests/test_retrieval.py --query "What are key principles for career success?"
```

### Run full test suite:
```bash
python tests/test_retrieval.py --test-suite
```

### Test with custom parameters:
```bash
python tests/test_retrieval.py --query "productivity tips" --k 10 --min-score 0.6
```

### Save results to file:
```bash
python tests/test_retrieval.py --test-suite --save results.json
```

## Test Functions

The `RetrievalTester` class provides several test methods:

1. **`test_basic_search()`** - Test basic vector search with score analysis
2. **`test_query_variations()`** - Compare how different query phrasings perform
3. **`test_k_values()`** - Test how different k values affect retrieval
4. **`test_score_thresholds()`** - Analyze results at different similarity thresholds
5. **`test_retrieval_context_quality()`** - Test the full RAG context retrieval
6. **`run_full_test_suite()`** - Run comprehensive tests on multiple queries

## Example Usage in Code

```python
from tests.test_retrieval import RetrievalTester

# Initialize tester
tester = RetrievalTester()

# Test a specific query
result = tester.test_basic_search(
    query="How to build good habits?",
    k=10,
    min_score=0.6,
    verbose=True
)

# Test query variations
variations = [
    "How to build good habits?",
    "What are strategies for forming habits?",
    "How do I create lasting habits?"
]
tester.test_query_variations(
    base_query="How to build good habits?",
    variations=variations
)

# Run full suite
test_queries = [
    "What are key principles for career success?",
    "How can I improve my productivity?",
    "Tell me about work-life balance"
]
tester.run_full_test_suite(test_queries)
```

## What to Look For

When testing retrieval, pay attention to:

1. **Similarity Scores**: 
   - Scores < 0.5 might indicate poor matches
   - Scores > 0.8 are usually very relevant
   - Look for patterns in score distributions

2. **Result Count**:
   - Are you getting results for queries you know have content?
   - How many results at different k values?

3. **Score Thresholds**:
   - What percentage of results pass different thresholds?
   - What threshold would filter noise but keep good results?

4. **Query Variations**:
   - Which query phrasings work best?
   - Can you identify patterns in successful queries?

5. **Context Quality**:
   - Are retrieved chunks actually relevant?
   - Is context length appropriate?
   - Are sources properly cited?

## Troubleshooting

**No results found:**
- Check if documents are ingested: `python check_db.py`
- Verify collection has documents
- Try increasing k value
- Lower min_score threshold

**Low similarity scores:**
- Try query expansion/rewriting
- Check if embedding model is appropriate
- Consider re-ingesting with different chunking strategy

**Results not relevant:**
- Test query variations
- Try re-ranking
- Consider hybrid search (semantic + keyword)
- Check chunking strategy

## Next Steps

After running tests, see `docs/RETRIEVAL_IMPROVEMENTS.md` for strategies to improve retrieval based on your test results.




