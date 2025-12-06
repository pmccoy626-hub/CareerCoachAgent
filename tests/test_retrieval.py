"""Comprehensive component tests for the retrieval system

This test suite helps diagnose retrieval issues and test different configurations.
Run with: python -m pytest tests/test_retrieval.py -v
Or run directly: python tests/test_retrieval.py
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.ingestion.vector_store import VectorStore
from src.agent.rag_chain import RAGChain


class RetrievalTester:
    """Test suite for retrieval component"""
    
    def __init__(self, top_k: int = 5):
        """Initialize tester with vector store and RAG chain"""
        self.vector_store = VectorStore()
        self.rag_chain = RAGChain(top_k=top_k)
        self.test_results = []
    
    def test_basic_search(
        self,
        query: str,
        k: int = 5,
        min_score: Optional[float] = None,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Test basic vector search functionality.
        
        Args:
            query: Search query
            k: Number of results to retrieve
            min_score: Optional minimum similarity score threshold
            verbose: Whether to print detailed output
            
        Returns:
            Dictionary with test results
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"🔍 TEST: Basic Search")
            print(f"{'='*80}")
            print(f"Query: '{query}'")
            print(f"k: {k}")
            if min_score:
                print(f"Min Score Threshold: {min_score}")
        
        # Get collection info
        collection_info = self.vector_store.get_collection_info()
        total_docs = collection_info['document_count']
        
        if verbose:
            print(f"\n📊 Collection Info:")
            print(f"   Total documents in collection: {total_docs}")
        
        if total_docs == 0:
            result = {
                'test': 'basic_search',
                'query': query,
                'status': 'FAILED',
                'error': 'No documents in collection',
                'results_count': 0,
                'results': []
            }
            if verbose:
                print("❌ ERROR: No documents in collection!")
            self.test_results.append(result)
            return result
        
        # Perform search
        results = self.vector_store.search(query, k=k)
        
        # Filter by min_score if provided
        if min_score is not None:
            results = [r for r in results if r['score'] >= min_score]
        
        # Analyze results
        result = {
            'test': 'basic_search',
            'query': query,
            'k': k,
            'min_score': min_score,
            'total_docs_in_collection': total_docs,
            'results_count': len(results),
            'results': [],
            'score_stats': {}
        }
        
        if results:
            scores = [r['score'] for r in results]
            result['score_stats'] = {
                'min': min(scores),
                'max': max(scores),
                'avg': sum(scores) / len(scores),
                'median': sorted(scores)[len(scores) // 2]
            }
            
            for i, res in enumerate(results, 1):
                result['results'].append({
                    'rank': i,
                    'score': res['score'],
                    'source': res['metadata'].get('source', 'unknown'),
                    'filename': res['metadata'].get('filename', 'unknown'),
                    'content_preview': res['content'][:150] + '...' if len(res['content']) > 150 else res['content']
                })
            
            result['status'] = 'PASSED' if len(results) > 0 else 'FAILED'
        else:
            result['status'] = 'FAILED'
            result['error'] = 'No results returned'
        
        # Print results
        if verbose:
            print(f"\n📈 Results: {len(results)} found")
            if results:
                print(f"\n📊 Score Statistics:")
                stats = result['score_stats']
                print(f"   Min: {stats['min']:.4f}")
                print(f"   Max: {stats['max']:.4f}")
                print(f"   Avg: {stats['avg']:.4f}")
                print(f"   Median: {stats['median']:.4f}")
                
                print(f"\n📄 Top Results:")
                for res in result['results'][:5]:
                    print(f"\n   Rank {res['rank']} (Score: {res['score']:.4f}):")
                    print(f"   Source: {res['filename']}")
                    print(f"   Preview: {res['content_preview']}")
            else:
                print("❌ No results found!")
        
        self.test_results.append(result)
        return result
    
    def test_query_variations(
        self,
        base_query: str,
        variations: List[str],
        k: int = 5,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Test how different query phrasings affect retrieval.
        
        Args:
            base_query: Original query
            variations: List of query variations to test
            k: Number of results to retrieve
            verbose: Whether to print detailed output
            
        Returns:
            Dictionary with comparison results
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"🔍 TEST: Query Variations")
            print(f"{'='*80}")
            print(f"Base Query: '{base_query}'")
            print(f"Variations: {len(variations)}")
        
        all_results = []
        
        # Test base query
        base_result = self.test_basic_search(base_query, k=k, verbose=False)
        all_results.append({
            'query': base_query,
            'type': 'base',
            'result_count': base_result['results_count'],
            'avg_score': base_result['score_stats'].get('avg', 0) if base_result['score_stats'] else 0,
            'top_score': base_result['score_stats'].get('max', 0) if base_result['score_stats'] else 0
        })
        
        # Test variations
        for variation in variations:
            var_result = self.test_basic_search(variation, k=k, verbose=False)
            all_results.append({
                'query': variation,
                'type': 'variation',
                'result_count': var_result['results_count'],
                'avg_score': var_result['score_stats'].get('avg', 0) if var_result['score_stats'] else 0,
                'top_score': var_result['score_stats'].get('max', 0) if var_result['score_stats'] else 0
            })
        
        # Find best performing query
        best_query = max(all_results, key=lambda x: x['top_score'])
        
        result = {
            'test': 'query_variations',
            'base_query': base_query,
            'variations': variations,
            'results': all_results,
            'best_query': best_query
        }
        
        if verbose:
            print(f"\n📊 Comparison Results:")
            print(f"{'Query':<50} {'Results':<10} {'Top Score':<12} {'Avg Score':<12}")
            print("-" * 84)
            for res in all_results:
                query_display = res['query'][:47] + '...' if len(res['query']) > 50 else res['query']
                print(f"{query_display:<50} {res['result_count']:<10} {res['top_score']:<12.4f} {res['avg_score']:<12.4f}")
            
            print(f"\n✅ Best performing query: '{best_query['query']}' (score: {best_query['top_score']:.4f})")
        
        self.test_results.append(result)
        return result
    
    def test_k_values(
        self,
        query: str,
        k_values: List[int] = [3, 5, 10, 20],
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Test how different k values affect retrieval.
        
        Args:
            query: Search query
            k_values: List of k values to test
            verbose: Whether to print detailed output
            
        Returns:
            Dictionary with comparison results
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"🔍 TEST: Different K Values")
            print(f"{'='*80}")
            print(f"Query: '{query}'")
            print(f"K values to test: {k_values}")
        
        results = []
        
        for k in k_values:
            k_result = self.test_basic_search(query, k=k, verbose=False)
            results.append({
                'k': k,
                'result_count': k_result['results_count'],
                'score_stats': k_result['score_stats']
            })
        
        result = {
            'test': 'k_values',
            'query': query,
            'k_values': k_values,
            'results': results
        }
        
        if verbose:
            print(f"\n📊 Results by K Value:")
            print(f"{'K':<6} {'Results':<10} {'Min Score':<12} {'Max Score':<12} {'Avg Score':<12}")
            print("-" * 52)
            for res in results:
                stats = res['score_stats']
                if stats:
                    print(f"{res['k']:<6} {res['result_count']:<10} {stats['min']:<12.4f} {stats['max']:<12.4f} {stats['avg']:<12.4f}")
                else:
                    print(f"{res['k']:<6} {res['result_count']:<10} {'N/A':<12} {'N/A':<12} {'N/A':<12}")
        
        self.test_results.append(result)
        return result
    
    def test_score_thresholds(
        self,
        query: str,
        k: int = 20,
        thresholds: List[float] = [0.5, 0.6, 0.7, 0.8, 0.9],
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Test how different similarity score thresholds affect results.
        
        Args:
            query: Search query
            k: Number of results to retrieve before filtering
            thresholds: List of score thresholds to test
            verbose: Whether to print detailed output
            
        Returns:
            Dictionary with threshold analysis
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"🔍 TEST: Score Thresholds")
            print(f"{'='*80}")
            print(f"Query: '{query}'")
            print(f"Initial k: {k}")
            print(f"Thresholds to test: {thresholds}")
        
        # Get all results first
        all_results = self.vector_store.search(query, k=k)
        
        if not all_results:
            result = {
                'test': 'score_thresholds',
                'query': query,
                'status': 'FAILED',
                'error': 'No results found'
            }
            if verbose:
                print("❌ No results found!")
            self.test_results.append(result)
            return result
        
        threshold_results = []
        
        for threshold in thresholds:
            filtered = [r for r in all_results if r['score'] >= threshold]
            threshold_results.append({
                'threshold': threshold,
                'results_count': len(filtered),
                'percentage': (len(filtered) / len(all_results)) * 100 if all_results else 0
            })
        
        result = {
            'test': 'score_thresholds',
            'query': query,
            'k': k,
            'total_results': len(all_results),
            'threshold_results': threshold_results
        }
        
        if verbose:
            print(f"\n📊 Results at {len(all_results)} total retrieved:")
            print(f"{'Threshold':<12} {'Results':<10} {'Percentage':<12}")
            print("-" * 34)
            for res in threshold_results:
                print(f"{res['threshold']:<12.2f} {res['results_count']:<10} {res['percentage']:<12.1f}%")
        
        self.test_results.append(result)
        return result
    
    def test_retrieval_context_quality(
        self,
        query: str,
        k: int = 5,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Test the full RAG retrieval context quality.
        
        Args:
            query: Search query
            k: Number of chunks to retrieve
            verbose: Whether to print detailed output
            
        Returns:
            Dictionary with context analysis
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"🔍 TEST: Retrieval Context Quality")
            print(f"{'='*80}")
            print(f"Query: '{query}'")
        
        # Get context chunks
        context_chunks = self.rag_chain.retrieve_context(query)
        
        # Format context
        formatted_context = self.rag_chain.format_context(context_chunks)
        
        result = {
            'test': 'retrieval_context_quality',
            'query': query,
            'chunks_retrieved': len(context_chunks),
            'context_length': len(formatted_context),
            'chunks': []
        }
        
        for i, chunk in enumerate(context_chunks, 1):
            result['chunks'].append({
                'rank': i,
                'score': chunk.get('score', 0),
                'content_length': len(chunk['content']),
                'source': chunk['metadata'].get('filename', 'unknown'),
                'content_preview': chunk['content'][:200] + '...' if len(chunk['content']) > 200 else chunk['content']
            })
        
        if verbose:
            print(f"\n📄 Retrieved {len(context_chunks)} chunks")
            print(f"📏 Total context length: {len(formatted_context)} characters")
            
            if context_chunks:
                print(f"\n📊 Chunk Details:")
                for chunk_info in result['chunks']:
                    print(f"\n   Rank {chunk_info['rank']} (Score: {chunk_info['score']:.4f}):")
                    print(f"   Source: {chunk_info['source']}")
                    print(f"   Length: {chunk_info['content_length']} chars")
                    print(f"   Preview: {chunk_info['content_preview']}")
            else:
                print("❌ No chunks retrieved!")
        
        self.test_results.append(result)
        return result
    
    def run_full_test_suite(
        self,
        test_queries: List[str],
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Run a comprehensive test suite on multiple queries.
        
        Args:
            test_queries: List of queries to test
            verbose: Whether to print detailed output
            
        Returns:
            Dictionary with all test results
        """
        if verbose:
            print("\n" + "="*80)
            print("🧪 COMPREHENSIVE RETRIEVAL TEST SUITE")
            print("="*80)
        
        suite_results = {
            'queries_tested': len(test_queries),
            'test_results': []
        }
        
        for i, query in enumerate(test_queries, 1):
            if verbose:
                print(f"\n\n{'#'*80}")
                print(f"# QUERY {i}/{len(test_queries)}: {query}")
                print(f"{'#'*80}")
            
            query_results = {
                'query': query,
                'basic_search': self.test_basic_search(query, k=5, verbose=verbose),
                'k_values': self.test_k_values(query, k_values=[3, 5, 10], verbose=verbose),
                'score_thresholds': self.test_score_thresholds(query, k=20, verbose=verbose),
                'context_quality': self.test_retrieval_context_quality(query, k=5, verbose=verbose)
            }
            
            suite_results['test_results'].append(query_results)
        
        if verbose:
            print(f"\n\n{'='*80}")
            print("📊 TEST SUITE SUMMARY")
            print(f"{'='*80}")
            
            for i, query_result in enumerate(suite_results['test_results'], 1):
                query = query_result['query']
                basic = query_result['basic_search']
                print(f"\nQuery {i}: '{query}'")
                print(f"  Results found: {basic['results_count']}")
                if basic['score_stats']:
                    print(f"  Top score: {basic['score_stats']['max']:.4f}")
                    print(f"  Avg score: {basic['score_stats']['avg']:.4f}")
        
        return suite_results
    
    def save_results(self, filepath: str):
        """Save test results to JSON file"""
        output = {
            'test_results': self.test_results
        }
        
        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2, default=str)
        
        print(f"\n💾 Test results saved to: {filepath}")


def main():
    """Main function to run retrieval tests"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test retrieval component")
    parser.add_argument('--query', type=str, help='Single query to test')
    parser.add_argument('--k', type=int, default=5, help='Number of results to retrieve')
    parser.add_argument('--min-score', type=float, help='Minimum similarity score threshold')
    parser.add_argument('--test-suite', action='store_true', help='Run full test suite')
    parser.add_argument('--save', type=str, help='Save results to JSON file')
    
    args = parser.parse_args()
    
    tester = RetrievalTester()
    
    if args.test_suite:
        # Example test queries - customize these based on your notes
        test_queries = [
            "What are key principles for career success?",
            "How can I improve my productivity?",
            "Tell me about work-life balance",
            "What does the book say about habits?",
            "How to build emotional intelligence?"
        ]
        results = tester.run_full_test_suite(test_queries, verbose=True)
    elif args.query:
        tester.test_basic_search(args.query, k=args.k, min_score=args.min_score, verbose=True)
        tester.test_k_values(args.query, verbose=True)
        tester.test_score_thresholds(args.query, verbose=True)
        tester.test_retrieval_context_quality(args.query, k=args.k, verbose=True)
    else:
        # Default: run a simple test
        print("Running default test...")
        tester.test_basic_search("What are key principles for career success?", verbose=True)
    
    if args.save:
        tester.save_results(args.save)


if __name__ == "__main__":
    main()




