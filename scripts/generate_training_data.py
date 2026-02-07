#!/usr/bin/env python3
"""
Generate large-scale training data for Atlas Search and MQL queries.

Creates diverse, realistic training examples by combining:
- Different operators and query patterns
- Various data domains (e-commerce, social, enterprise, etc.)
- Multiple complexity levels
- Real-world use cases
"""

import json
import random
import itertools
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Seed for reproducibility
random.seed(42)

# ============================================================================
# DATA TEMPLATES AND PATTERNS
# ============================================================================

# Collection names by domain
COLLECTIONS = {
    "ecommerce": ["products", "orders", "customers", "reviews", "inventory", "cart", "wishlist"],
    "social": ["users", "posts", "comments", "likes", "followers", "messages", "notifications"],
    "enterprise": ["employees", "departments", "projects", "tasks", "meetings", "documents", "reports"],
    "content": ["articles", "blogs", "videos", "podcasts", "courses", "books", "tutorials"],
    "location": ["stores", "restaurants", "hotels", "events", "venues", "properties", "cities"],
    "finance": ["transactions", "accounts", "invoices", "payments", "budgets", "expenses", "revenue"],
    "healthcare": ["patients", "appointments", "prescriptions", "diagnoses", "labs", "treatments", "doctors"],
    "education": ["students", "classes", "assignments", "grades", "professors", "courses", "enrollments"],
}

# Field names by type
FIELDS = {
    "text": ["name", "title", "description", "content", "summary", "bio", "notes", "comment", "message"],
    "category": ["category", "type", "status", "priority", "department", "role", "level", "grade"],
    "number": ["price", "quantity", "age", "score", "rating", "count", "total", "amount", "salary"],
    "date": ["createdAt", "updatedAt", "publishedAt", "dueDate", "startDate", "endDate", "birthDate"],
    "boolean": ["active", "verified", "featured", "published", "available", "enabled", "premium"],
    "array": ["tags", "skills", "items", "categories", "roles", "permissions", "features", "options"],
    "location": ["location", "coordinates", "address", "city", "country", "region", "zipcode"],
}

# Search terms by domain
SEARCH_TERMS = {
    "ecommerce": ["laptop", "phone", "shoes", "dress", "headphones", "camera", "watch", "book"],
    "tech": ["python", "javascript", "mongodb", "api", "cloud", "devops", "machine learning"],
    "content": ["tutorial", "guide", "introduction", "advanced", "beginner", "review", "comparison"],
    "general": ["information", "details", "overview", "summary", "report", "analysis", "data"],
}

# Categories and statuses
CATEGORIES = ["electronics", "clothing", "books", "home", "sports", "toys", "food", "beauty"]
STATUSES = ["active", "pending", "completed", "cancelled", "processing", "shipped", "delivered"]
PRIORITIES = ["low", "medium", "high", "urgent", "critical"]

# ============================================================================
# ATLAS SEARCH QUERY GENERATORS
# ============================================================================

def generate_text_search(num: int) -> List[Dict[str, Any]]:
    """Generate basic text search queries."""
    examples = []

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field = random.choice(FIELDS["text"])
        search_term = random.choice(SEARCH_TERMS.get(domain, SEARCH_TERMS["general"]))

        examples.append({
            "instruction": f"Create an Atlas Search query to find {collection} containing '{search_term}' in the {field} field",
            "input": f"Collection: {collection}, Field: {field}, Search term: {search_term}",
            "output": json.dumps({"$search": {"index": "default", "text": {"query": search_term, "path": field}}})
        })

    return examples

def generate_compound_search(num: int) -> List[Dict[str, Any]]:
    """Generate compound queries with must/should/mustNot."""
    examples = []

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        text_field = random.choice(FIELDS["text"])
        status_field = "status"
        search_term = random.choice(SEARCH_TERMS.get(domain, SEARCH_TERMS["general"]))
        status_value = random.choice(STATUSES)
        exclude_status = random.choice([s for s in STATUSES if s != status_value])

        query = {
            "$search": {
                "index": "default",
                "compound": {
                    "must": [{"text": {"query": search_term, "path": text_field}}],
                    "should": [{"equals": {"path": status_field, "value": status_value}}],
                    "mustNot": [{"equals": {"path": status_field, "value": exclude_status}}]
                }
            }
        }

        examples.append({
            "instruction": f"Write an Atlas Search compound query for {collection} searching '{search_term}', preferring {status_value}, excluding {exclude_status}",
            "input": f"Collection: {collection}, Search: {search_term}, Prefer: {status_value}, Exclude: {exclude_status}",
            "output": json.dumps(query)
        })

    return examples

def generate_range_search(num: int) -> List[Dict[str, Any]]:
    """Generate range queries for numbers and dates."""
    examples = []

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field = random.choice(FIELDS["number"])

        # Generate range values
        min_val = random.randint(0, 500) * 10
        max_val = min_val + random.randint(100, 1000) * 10

        query = {
            "$search": {
                "index": "default",
                "range": {
                    "path": field,
                    "gte": min_val,
                    "lte": max_val
                }
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search query to find {collection} where {field} is between {min_val} and {max_val}",
            "input": f"Collection: {collection}, Field: {field}, Range: {min_val} to {max_val}",
            "output": json.dumps(query)
        })

    return examples

def generate_fuzzy_search(num: int) -> List[Dict[str, Any]]:
    """Generate fuzzy search queries."""
    examples = []

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field = random.choice(FIELDS["text"])
        search_term = random.choice(SEARCH_TERMS.get(domain, SEARCH_TERMS["general"]))
        max_edits = random.choice([1, 2])

        query = {
            "$search": {
                "index": "default",
                "text": {
                    "query": search_term,
                    "path": field,
                    "fuzzy": {"maxEdits": max_edits}
                }
            }
        }

        examples.append({
            "instruction": f"Write an Atlas Search query with fuzzy matching ({max_edits} edits) for '{search_term}' in {collection}",
            "input": f"Collection: {collection}, Field: {field}, Search: {search_term}, Fuzzy: {max_edits} edits",
            "output": json.dumps(query)
        })

    return examples

def generate_autocomplete_search(num: int) -> List[Dict[str, Any]]:
    """Generate autocomplete queries."""
    examples = []

    prefixes = ["aut", "mac", "mon", "dat", "sea", "pro", "dev", "use", "ord", "pro"]

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field = random.choice(FIELDS["text"])
        prefix = random.choice(prefixes)

        query = {
            "$search": {
                "index": "autocomplete_index",
                "autocomplete": {
                    "query": prefix,
                    "path": field
                }
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search autocomplete query for {collection} with prefix '{prefix}'",
            "input": f"Collection: {collection}, Field: {field}, Prefix: {prefix}",
            "output": json.dumps(query)
        })

    return examples

# ============================================================================
# MQL QUERY GENERATORS
# ============================================================================

def generate_comparison_queries(num: int) -> List[Dict[str, Any]]:
    """Generate comparison queries ($gt, $lt, $gte, $lte, $eq, $ne)."""
    examples = []
    operators = [
        ("$gt", "greater than", ">"),
        ("$lt", "less than", "<"),
        ("$gte", "greater than or equal to", ">="),
        ("$lte", "less than or equal to", "<="),
        ("$eq", "equal to", "="),
        ("$ne", "not equal to", "!=")
    ]

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field = random.choice(FIELDS["number"])
        value = random.randint(1, 1000)
        op, op_text, op_symbol = random.choice(operators)

        query = {field: {op: value}}

        examples.append({
            "instruction": f"Write a MongoDB query to find {collection} where {field} is {op_text} {value}",
            "input": f"Collection: {collection}, Field: {field}, Condition: {op_symbol} {value}",
            "output": json.dumps(query)
        })

    return examples

def generate_logical_queries(num: int) -> List[Dict[str, Any]]:
    """Generate logical queries ($and, $or, $not, $nor)."""
    examples = []

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field1 = random.choice(FIELDS["category"])
        field2 = random.choice(FIELDS["number"])
        value1 = random.choice(CATEGORIES)
        value2 = random.randint(1, 100)

        operator = random.choice(["$and", "$or"])

        query = {
            operator: [
                {field1: value1},
                {field2: {"$gt": value2}}
            ]
        }

        op_text = "and" if operator == "$and" else "or"

        examples.append({
            "instruction": f"Create a MongoDB query to find {collection} where {field1} is '{value1}' {op_text} {field2} > {value2}",
            "input": f"Collection: {collection}, Condition: {field1} = {value1} {op_text.upper()} {field2} > {value2}",
            "output": json.dumps(query)
        })

    return examples

def generate_array_queries(num: int) -> List[Dict[str, Any]]:
    """Generate array queries ($in, $nin, $all, $elemMatch, $size)."""
    examples = []

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        array_field = random.choice(FIELDS["array"])

        operator = random.choice(["$in", "$all", "$elemMatch"])

        if operator == "$in":
            values = random.sample(CATEGORIES, k=random.randint(2, 4))
            query = {array_field: {"$in": values}}
            instruction = f"Write a MongoDB query to find {collection} where {array_field} contains any of: {', '.join(values)}"
        elif operator == "$all":
            values = random.sample(CATEGORIES[:4], k=2)
            query = {array_field: {"$all": values}}
            instruction = f"Create a MongoDB query to find {collection} where {array_field} contains all of: {', '.join(values)}"
        else:  # $elemMatch
            value = random.randint(10, 100)
            query = {array_field: {"$elemMatch": {"value": {"$gt": value}}}}
            instruction = f"Write a MongoDB query with $elemMatch to find {collection} where {array_field} has elements > {value}"

        examples.append({
            "instruction": instruction,
            "input": f"Collection: {collection}, Array field: {array_field}, Operator: {operator}",
            "output": json.dumps(query)
        })

    return examples

def generate_element_queries(num: int) -> List[Dict[str, Any]]:
    """Generate element queries ($exists, $type)."""
    examples = []

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field = random.choice(FIELDS["text"] + FIELDS["number"])

        operator = random.choice(["$exists", "$type"])

        if operator == "$exists":
            exists_val = random.choice([True, False])
            query = {field: {"$exists": exists_val}}
            instruction = f"Create a MongoDB query to find {collection} where {field} {'exists' if exists_val else 'does not exist'}"
        else:  # $type
            type_val = random.choice(["string", "number", "bool", "array", "object"])
            query = {field: {"$type": type_val}}
            instruction = f"Write a MongoDB query to find {collection} where {field} is of type {type_val}"

        examples.append({
            "instruction": instruction,
            "input": f"Collection: {collection}, Field: {field}, Operator: {operator}",
            "output": json.dumps(query)
        })

    return examples

def generate_regex_queries(num: int) -> List[Dict[str, Any]]:
    """Generate regex queries."""
    examples = []

    patterns = [
        ("^Introduction", "starts with 'Introduction'"),
        (".*@gmail\\\\.com$", "ends with @gmail.com"),
        (".*\\\\d{3}.*", "contains 3 digits"),
        ("^[A-Z]", "starts with capital letter"),
    ]

    for i in range(num):
        domain = random.choice(list(COLLECTIONS.keys()))
        collection = random.choice(COLLECTIONS[domain])
        field = random.choice(FIELDS["text"])
        pattern, description = random.choice(patterns)

        query = {field: {"$regex": pattern, "$options": "i"}}

        examples.append({
            "instruction": f"Create a MongoDB query to find {collection} where {field} {description}",
            "input": f"Collection: {collection}, Field: {field}, Pattern: {description}",
            "output": json.dumps(query)
        })

    return examples

# ============================================================================
# MAIN GENERATOR
# ============================================================================

def generate_atlas_search_dataset(total_examples: int = 500000) -> List[Dict[str, Any]]:
    """Generate comprehensive Atlas Search training dataset."""
    print(f"Generating {total_examples:,} Atlas Search examples...")

    # Distribution of example types
    generators = [
        (generate_text_search, int(total_examples * 0.3)),      # 30% text search
        (generate_compound_search, int(total_examples * 0.25)), # 25% compound
        (generate_range_search, int(total_examples * 0.2)),     # 20% range
        (generate_fuzzy_search, int(total_examples * 0.15)),    # 15% fuzzy
        (generate_autocomplete_search, int(total_examples * 0.1)), # 10% autocomplete
    ]

    all_examples = []
    for generator_func, num in generators:
        print(f"  {generator_func.__name__}: {num:,} examples")
        all_examples.extend(generator_func(num))

    # Shuffle to mix different types
    random.shuffle(all_examples)
    return all_examples

def generate_mql_dataset(total_examples: int = 500000) -> List[Dict[str, Any]]:
    """Generate comprehensive MQL training dataset."""
    print(f"Generating {total_examples:,} MQL examples...")

    # Distribution of example types
    generators = [
        (generate_comparison_queries, int(total_examples * 0.25)), # 25% comparison
        (generate_logical_queries, int(total_examples * 0.25)),    # 25% logical
        (generate_array_queries, int(total_examples * 0.2)),       # 20% array
        (generate_element_queries, int(total_examples * 0.15)),    # 15% element
        (generate_regex_queries, int(total_examples * 0.15)),      # 15% regex
    ]

    all_examples = []
    for generator_func, num in generators:
        print(f"  {generator_func.__name__}: {num:,} examples")
        all_examples.extend(generator_func(num))

    # Shuffle to mix different types
    random.shuffle(all_examples)
    return all_examples

def main():
    """Main function to generate both datasets."""
    import argparse

    parser = argparse.ArgumentParser(description="Generate training data for Atlas Search and MQL")
    parser.add_argument("--atlas-search", type=int, default=500000, help="Number of Atlas Search examples")
    parser.add_argument("--mql", type=int, default=500000, help="Number of MQL examples")
    parser.add_argument("--output-dir", default="../training_data", help="Output directory")

    args = parser.parse_args()

    # Generate Atlas Search dataset
    print("=" * 70)
    print("ATLAS SEARCH DATASET GENERATION")
    print("=" * 70)
    atlas_data = generate_atlas_search_dataset(args.atlas_search)
    atlas_file = f"{args.output_dir}/atlas_search_queries_500k.json"
    with open(atlas_file, 'w') as f:
        json.dump(atlas_data, f, indent=2)
    print(f"\n✅ Saved {len(atlas_data):,} examples to {atlas_file}")
    print(f"   File size: {len(json.dumps(atlas_data)) / 1024 / 1024:.2f} MB")

    # Generate MQL dataset
    print("\n" + "=" * 70)
    print("MQL DATASET GENERATION")
    print("=" * 70)
    mql_data = generate_mql_dataset(args.mql)
    mql_file = f"{args.output_dir}/mql_queries_500k.json"
    with open(mql_file, 'w') as f:
        json.dump(mql_data, f, indent=2)
    print(f"\n✅ Saved {len(mql_data):,} examples to {mql_file}")
    print(f"   File size: {len(json.dumps(mql_data)) / 1024 / 1024:.2f} MB")

    print("\n" + "=" * 70)
    print("✅ GENERATION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    main()
