#!/usr/bin/env python3
"""
Production IR Benchmarks Example - MongoDB Atlas Required

This example demonstrates how to use the IR benchmarks module in production
with actual MongoDB Atlas connection for evaluating Atlas Search query quality.
"""

from ir_benchmarks import IREvaluationPipeline


def main():
    """
    Run IR benchmark evaluation with MongoDB Atlas.

    Requirements:
    1. MongoDB Atlas cluster with connection string
    2. Benchmark data files downloaded (e.g., MSLR-WEB10K)
    3. Atlas Search index created on the collection
    """

    print("="*80)
    print("IR BENCHMARKS - PRODUCTION MODE")
    print("MongoDB Atlas Search Query Evaluation")
    print("="*80)

    # STEP 1: Configure your MongoDB Atlas connection
    CONNECTION_STRING = "mongodb+srv://<username>:<password>@<cluster>.mongodb.net/"

    # Check if user needs to configure
    if "<username>" in CONNECTION_STRING:
        print("\n❌ ERROR: Please configure your MongoDB Atlas connection string")
        print("\n📝 How to set up:")
        print("1. Create a MongoDB Atlas cluster at https://cloud.mongodb.com")
        print("2. Get your connection string from Atlas UI")
        print("3. Replace the CONNECTION_STRING variable in this script")
        print("\nExample:")
        print('  CONNECTION_STRING = "mongodb+srv://myuser:mypass@cluster0.mongodb.net/"')
        return

    # STEP 2: Initialize the pipeline
    print("\n" + "="*80)
    print("STEP 1: Initialize IR Evaluation Pipeline")
    print("="*80)

    try:
        pipeline = IREvaluationPipeline(
            benchmark_name="mslr-web10k",
            benchmark_data_dir="ir_benchmarks/datasets/mslr-web10k/Fold1",
            connection_string=CONNECTION_STRING,
            database_name="ir_benchmark_db",
            collection_name="documents",
            output_dir="ir_production_results"
        )
        print("✅ Pipeline initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize pipeline: {e}")
        return

    # STEP 3: Load benchmark data
    print("\n" + "="*80)
    print("STEP 2: Load Benchmark Data")
    print("="*80)

    print("\nThis will:")
    print("  1. Load MSLR-WEB10K data from files")
    print("  2. Check if data is already in MongoDB")
    print("  3. If not present, automatically index documents")

    try:
        pipeline.load_benchmark()
        print("\n✅ Benchmark data ready")
    except Exception as e:
        print(f"\n❌ Failed to load benchmark: {e}")
        return

    # STEP 4: Create Atlas Search Index
    print("\n" + "="*80)
    print("STEP 3: Create Atlas Search Index")
    print("="*80)

    print("\n⚠️  IMPORTANT: You must create an Atlas Search index manually")
    print("\nGo to Atlas UI → Search → Create Search Index")
    print("\nUse this index definition:")
    print("""
{
  "mappings": {
    "dynamic": true,
    "fields": {
      "content": {
        "type": "string",
        "analyzer": "lucene.standard"
      },
      "title": {
        "type": "string",
        "analyzer": "lucene.standard"
      }
    }
  }
}
    """)

    input("\nPress Enter after creating the search index...")

    # STEP 5: Generate and execute queries
    print("\n" + "="*80)
    print("STEP 4: Generate and Execute Queries")
    print("="*80)

    print("\nGenerating Atlas Search queries from benchmark...")
    queries = pipeline.generate_queries(max_queries=10)
    print(f"✅ Generated {len(queries)} queries")

    print("\nExecuting queries against MongoDB Atlas...")
    try:
        pipeline.execute_queries(queries, limit=20)
        print("✅ Queries executed successfully")
    except Exception as e:
        print(f"❌ Failed to execute queries: {e}")
        return

    # STEP 6: Evaluate results
    print("\n" + "="*80)
    print("STEP 5: Evaluate Results")
    print("="*80)

    print("\nCalculating IR metrics...")
    metrics = pipeline.evaluate_results(k_values=[5, 10, 20])

    print("\n" + "="*80)
    print("EVALUATION RESULTS")
    print("="*80)

    print(f"\nNDCG@5:  {metrics.get('ndcg@5', 0):.4f}")
    print(f"NDCG@10: {metrics.get('ndcg@10', 0):.4f}")
    print(f"NDCG@20: {metrics.get('ndcg@20', 0):.4f}")
    print(f"MAP:     {metrics.get('MAP', 0):.4f}")
    print(f"MRR:     {metrics.get('MRR', 0):.4f}")

    # STEP 7: Save results
    print("\n" + "="*80)
    print("STEP 6: Save Results")
    print("="*80)

    pipeline.save_results("production_results.json")
    print("\n✅ Results saved to: ir_production_results/production_results.json")

    # Summary
    print("\n" + "="*80)
    print("✅ EVALUATION COMPLETE!")
    print("="*80)

    print("\n📊 Summary:")
    print(f"  - Evaluated {len(queries)} queries")
    print(f"  - Used real MongoDB Atlas Search")
    print(f"  - Calculated standard IR metrics")
    print(f"  - Results saved for analysis")

    print("\n🚀 Next steps:")
    print("  1. Compare different query generation strategies")
    print("  2. Evaluate fine-tuned models")
    print("  3. Run on full dataset (not just 10 queries)")
    print("  4. Optimize queries based on metrics")


if __name__ == "__main__":
    main()
