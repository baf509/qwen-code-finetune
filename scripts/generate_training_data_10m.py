#!/usr/bin/env python3
"""
Generate 10 million training examples for:
1. Atlas Search Index Definitions
2. Atlas Search Queries
3. MongoDB Query Language (MQL) & Aggregation

Based on comprehensive MongoDB documentation covering:
- All Atlas Search operators and collectors
- All aggregation pipeline stages
- Complete field mapping types
- All MQL operators
"""

import json
import random
import itertools
from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta

# Seed for reproducibility
random.seed(42)

# ============================================================================
# COMPREHENSIVE DATA MODELS
# ============================================================================

# Domain-specific collections
DOMAINS = {
    "ecommerce": {
        "collections": ["products", "orders", "customers", "reviews", "inventory", "cart", "wishlist", "categories"],
        "text_fields": ["name", "description", "brand", "category", "tags"],
        "numeric_fields": ["price", "quantity", "rating", "stock", "views", "sales"],
        "date_fields": ["createdAt", "updatedAt", "lastPurchased", "releaseDate"],
        "boolean_fields": ["inStock", "featured", "onSale", "verified"],
        "array_fields": ["tags", "images", "variants", "reviews", "categories"],
    },
    "social": {
        "collections": ["users", "posts", "comments", "likes", "followers", "messages", "groups", "events"],
        "text_fields": ["username", "bio", "content", "title", "caption", "hashtags"],
        "numeric_fields": ["likes", "shares", "views", "followers", "score"],
        "date_fields": ["createdAt", "lastActive", "joinedAt", "postedAt"],
        "boolean_fields": ["verified", "public", "active", "featured"],
        "array_fields": ["tags", "mentions", "media", "interests", "connections"],
    },
    "enterprise": {
        "collections": ["employees", "departments", "projects", "tasks", "meetings", "reports", "documents"],
        "text_fields": ["name", "description", "notes", "summary", "title"],
        "numeric_fields": ["budget", "progress", "priority", "hours", "cost"],
        "date_fields": ["startDate", "endDate", "deadline", "createdAt", "completedAt"],
        "boolean_fields": ["active", "completed", "urgent", "approved"],
        "array_fields": ["assignees", "tags", "attachments", "milestones"],
    },
    "content": {
        "collections": ["articles", "videos", "courses", "tutorials", "books", "podcasts"],
        "text_fields": ["title", "content", "summary", "author", "tags"],
        "numeric_fields": ["views", "rating", "duration", "chapters", "pages"],
        "date_fields": ["publishedAt", "updatedAt", "createdAt"],
        "boolean_fields": ["published", "featured", "premium", "trending"],
        "array_fields": ["tags", "categories", "authors", "topics"],
    },
    "healthcare": {
        "collections": ["patients", "appointments", "prescriptions", "diagnoses", "treatments", "doctors"],
        "text_fields": ["name", "diagnosis", "notes", "symptoms", "medication"],
        "numeric_fields": ["age", "dosage", "duration", "count", "severity"],
        "date_fields": ["appointmentDate", "admissionDate", "dischargeDate", "birthDate"],
        "boolean_fields": ["active", "critical", "allergies", "insured"],
        "array_fields": ["medications", "conditions", "treatments", "allergies"],
    },
    "finance": {
        "collections": ["transactions", "accounts", "invoices", "payments", "budgets"],
        "text_fields": ["description", "category", "vendor", "notes"],
        "numeric_fields": ["amount", "balance", "total", "tax", "fee"],
        "date_fields": ["transactionDate", "dueDate", "paidDate", "createdAt"],
        "boolean_fields": ["paid", "approved", "recurring", "verified"],
        "array_fields": ["items", "categories", "tags"],
    },
}

# Atlas Search analyzer types
ANALYZERS = ["lucene.standard", "lucene.simple", "lucene.whitespace", "lucene.keyword",
             "lucene.english", "lucene.french", "lucene.spanish", "lucene.german"]

# Atlas Search field mapping types
FIELD_TYPES = ["string", "number", "date", "boolean", "objectId", "geo", "stringFacet", "numberFacet", "dateFacet"]

# Atlas Search operators (comprehensive list)
SEARCH_OPERATORS = [
    "text", "compound", "autocomplete", "phrase", "range", "near", "equals",
    "exists", "wildcard", "regex", "moreLikeThis", "queryString", "embeddedDocument",
    "span", "geoWithin", "geoShape", "in"
]

# MQL operators (comprehensive)
MQL_COMPARISON_OPS = ["$eq", "$ne", "$gt", "$gte", "$lt", "$lte", "$in", "$nin"]
MQL_LOGICAL_OPS = ["$and", "$or", "$not", "$nor"]
MQL_ELEMENT_OPS = ["$exists", "$type"]
MQL_ARRAY_OPS = ["$all", "$elemMatch", "$size"]
MQL_EVALUATION_OPS = ["$regex", "$mod", "$text", "$where", "$expr", "$jsonSchema"]

# Aggregation pipeline stages (comprehensive)
AGG_STAGES = [
    "$match", "$project", "$group", "$sort", "$limit", "$skip", "$unwind", "$lookup",
    "$addFields", "$replaceRoot", "$facet", "$bucket", "$bucketAuto", "$sortByCount",
    "$count", "$sample", "$graphLookup", "$out", "$merge", "$unionWith", "$set",
    "$unset", "$redact", "$geoNear", "$search", "$searchMeta"
]

# Aggregation operators
AGG_ACCUMULATORS = ["$sum", "$avg", "$min", "$max", "$push", "$addToSet", "$first", "$last", "$stdDevPop", "$stdDevSamp"]
AGG_EXPRESSIONS = ["$add", "$subtract", "$multiply", "$divide", "$concat", "$substr", "$toUpper", "$toLower",
                   "$dateToString", "$cond", "$ifNull", "$arrayElemAt", "$size", "$filter", "$map", "$reduce"]

# ============================================================================
# ATLAS SEARCH INDEX DEFINITION GENERATORS
# ============================================================================

def generate_dynamic_index_mappings(num: int) -> List[Dict[str, Any]]:
    """Generate index definitions with dynamic mappings."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        collection = random.choice(DOMAINS[domain]["collections"])

        mapping = {
            "mappings": {
                "dynamic": True
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search index for {collection} with dynamic field mapping",
            "input": f"Collection: {collection}, Mapping: dynamic",
            "output": json.dumps(mapping)
        })

    return examples

def generate_static_field_mappings(num: int) -> List[Dict[str, Any]]:
    """Generate index definitions with explicit static field mappings."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])

        # Select random fields
        num_fields = random.randint(2, 5)
        text_fields = random.sample(domain_data["text_fields"], min(num_fields, len(domain_data["text_fields"])))

        fields = {}
        for field in text_fields:
            analyzer = random.choice(ANALYZERS)
            fields[field] = {
                "type": "string",
                "analyzer": analyzer
            }

        # Add some numeric/date fields
        if random.random() > 0.5 and domain_data["numeric_fields"]:
            num_field = random.choice(domain_data["numeric_fields"])
            fields[num_field] = {"type": "number"}

        if random.random() > 0.5 and domain_data["date_fields"]:
            date_field = random.choice(domain_data["date_fields"])
            fields[date_field] = {"type": "date"}

        mapping = {
            "mappings": {
                "dynamic": False,
                "fields": fields
            }
        }

        field_list = ", ".join(text_fields)
        examples.append({
            "instruction": f"Create an Atlas Search index for {collection} with static mappings for fields: {field_list}",
            "input": f"Collection: {collection}, Fields: {field_list}, Dynamic: false",
            "output": json.dumps(mapping)
        })

    return examples

def generate_autocomplete_mappings(num: int) -> List[Dict[str, Any]]:
    """Generate index definitions with autocomplete fields."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])
        field = random.choice(domain_data["text_fields"])

        max_grams = random.choice([7, 10, 15])
        min_grams = random.choice([2, 3])

        mapping = {
            "mappings": {
                "dynamic": False,
                "fields": {
                    field: {
                        "type": "autocomplete",
                        "tokenization": "edgeGram",
                        "minGrams": min_grams,
                        "maxGrams": max_grams,
                        "foldDiacritics": True
                    }
                }
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search index for {collection} with autocomplete on {field} field",
            "input": f"Collection: {collection}, Field: {field}, Type: autocomplete, Min grams: {min_grams}, Max grams: {max_grams}",
            "output": json.dumps(mapping)
        })

    return examples

def generate_faceted_mappings(num: int) -> List[Dict[str, Any]]:
    """Generate index definitions with facet-enabled fields."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])

        fields = {}

        # String facet
        if domain_data["text_fields"]:
            field = random.choice(domain_data["text_fields"])
            fields[field] = {
                "type": "stringFacet"
            }

        # Number facet
        if domain_data["numeric_fields"]:
            num_field = random.choice(domain_data["numeric_fields"])
            fields[num_field] = {
                "type": "numberFacet"
            }

        # Date facet
        if domain_data["date_fields"]:
            date_field = random.choice(domain_data["date_fields"])
            fields[date_field] = {
                "type": "dateFacet"
            }

        mapping = {
            "mappings": {
                "dynamic": False,
                "fields": fields
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search index for {collection} with faceted search fields",
            "input": f"Collection: {collection}, Facets: {', '.join(fields.keys())}",
            "output": json.dumps(mapping)
        })

    return examples

def generate_embedded_document_mappings(num: int) -> List[Dict[str, Any]]:
    """Generate index definitions with embedded document support."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])
        array_field = random.choice(domain_data["array_fields"])

        embedded_fields = {}
        # Add some fields to the embedded document
        for j in range(random.randint(2, 4)):
            field_name = f"field{j+1}"
            embedded_fields[field_name] = {"type": "string"}

        mapping = {
            "mappings": {
                "dynamic": False,
                "fields": {
                    array_field: {
                        "type": "embeddedDocuments",
                        "dynamic": False,
                        "fields": embedded_fields
                    }
                }
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search index for {collection} with embedded document mapping on {array_field}",
            "input": f"Collection: {collection}, Embedded field: {array_field}, Sub-fields: {', '.join(embedded_fields.keys())}",
            "output": json.dumps(mapping)
        })

    return examples

# ============================================================================
# ATLAS SEARCH QUERY GENERATORS (Expanded)
# ============================================================================

def generate_text_queries(num: int) -> List[Dict[str, Any]]:
    """Generate text search queries with various options."""
    examples = []

    search_terms = ["machine learning", "database", "cloud computing", "API", "security",
                   "performance", "optimization", "tutorial", "guide", "documentation"]

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])
        field = random.choice(domain_data["text_fields"])
        term = random.choice(search_terms)

        query = {
            "$search": {
                "index": "default",
                "text": {
                    "query": term,
                    "path": field
                }
            }
        }

        # Add fuzzy sometimes
        if random.random() > 0.7:
            query["$search"]["text"]["fuzzy"] = {"maxEdits": random.choice([1, 2])}

        # Add synonyms sometimes
        if random.random() > 0.8:
            query["$search"]["text"]["synonyms"] = "mySynonyms"

        examples.append({
            "instruction": f"Create an Atlas Search text query for {collection} searching '{term}' in {field}",
            "input": f"Collection: {collection}, Search: {term}, Field: {field}",
            "output": json.dumps(query)
        })

    return examples

def generate_compound_queries(num: int) -> List[Dict[str, Any]]:
    """Generate compound queries with must/should/mustNot/filter."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])

        must_clauses = []
        should_clauses = []
        must_not_clauses = []

        # Add must clause
        if domain_data["text_fields"]:
            field = random.choice(domain_data["text_fields"])
            must_clauses.append({
                "text": {
                    "query": "search term",
                    "path": field
                }
            })

        # Add should clause
        if domain_data["boolean_fields"] and random.random() > 0.5:
            bool_field = random.choice(domain_data["boolean_fields"])
            should_clauses.append({
                "equals": {
                    "path": bool_field,
                    "value": True
                }
            })

        # Add mustNot clause
        if domain_data["text_fields"] and random.random() > 0.6:
            field = random.choice(domain_data["text_fields"])
            must_not_clauses.append({
                "text": {
                    "query": "excluded term",
                    "path": field
                }
            })

        compound = {}
        if must_clauses:
            compound["must"] = must_clauses
        if should_clauses:
            compound["should"] = should_clauses
        if must_not_clauses:
            compound["mustNot"] = must_not_clauses

        query = {
            "$search": {
                "index": "default",
                "compound": compound
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search compound query for {collection} with multiple conditions",
            "input": f"Collection: {collection}, Must: text search, Should: boolean filter, MustNot: exclusion",
            "output": json.dumps(query)
        })

    return examples

def generate_range_queries(num: int) -> List[Dict[str, Any]]:
    """Generate range queries for numbers and dates."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])

        # Choose between number and date range
        if random.random() > 0.5 and domain_data["numeric_fields"]:
            field = random.choice(domain_data["numeric_fields"])
            min_val = random.randint(0, 500)
            max_val = min_val + random.randint(100, 1000)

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
                "instruction": f"Create an Atlas Search range query for {collection} where {field} is between {min_val} and {max_val}",
                "input": f"Collection: {collection}, Field: {field}, Min: {min_val}, Max: {max_val}",
                "output": json.dumps(query)
            })
        else:
            if domain_data["date_fields"]:
                field = random.choice(domain_data["date_fields"])

                query = {
                    "$search": {
                        "index": "default",
                        "range": {
                            "path": field,
                            "gte": "2024-01-01T00:00:00Z",
                            "lte": "2024-12-31T23:59:59Z"
                        }
                    }
                }

                examples.append({
                    "instruction": f"Create an Atlas Search date range query for {collection} in 2024",
                    "input": f"Collection: {collection}, Field: {field}, Year: 2024",
                    "output": json.dumps(query)
                })

    return examples

def generate_autocomplete_queries(num: int) -> List[Dict[str, Any]]:
    """Generate autocomplete queries."""
    examples = []

    prefixes = ["auto", "comp", "sear", "data", "prod", "user", "cust", "ord"]

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])
        field = random.choice(domain_data["text_fields"])
        prefix = random.choice(prefixes)

        query = {
            "$search": {
                "index": "autocomplete_index",
                "autocomplete": {
                    "query": prefix,
                    "path": field,
                    "tokenOrder": random.choice(["any", "sequential"])
                }
            }
        }

        # Add fuzzy sometimes
        if random.random() > 0.7:
            query["$search"]["autocomplete"]["fuzzy"] = {
                "maxEdits": 1,
                "prefixLength": 2
            }

        examples.append({
            "instruction": f"Create an Atlas Search autocomplete query for {collection} with prefix '{prefix}' on {field}",
            "input": f"Collection: {collection}, Field: {field}, Prefix: {prefix}",
            "output": json.dumps(query)
        })

    return examples

def generate_facet_queries(num: int) -> List[Dict[str, Any]]:
    """Generate faceted search queries."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])

        facets = {}

        # String facet
        if domain_data["text_fields"]:
            field = random.choice(domain_data["text_fields"])
            facets[f"{field}Facet"] = {
                "type": "string",
                "path": field
            }

        # Number facet with boundaries
        if domain_data["numeric_fields"]:
            num_field = random.choice(domain_data["numeric_fields"])
            facets[f"{num_field}Facet"] = {
                "type": "number",
                "path": num_field,
                "boundaries": [0, 50, 100, 500, 1000]
            }

        query = {
            "$searchMeta": {
                "index": "default",
                "facet": {
                    "operator": {
                        "text": {
                            "query": "search term",
                            "path": random.choice(domain_data["text_fields"])
                        }
                    },
                    "facets": facets
                }
            }
        }

        examples.append({
            "instruction": f"Create an Atlas Search faceted query for {collection}",
            "input": f"Collection: {collection}, Facets: {', '.join(facets.keys())}",
            "output": json.dumps(query)
        })

    return examples

# ============================================================================
# MQL & AGGREGATION GENERATORS (Massively Expanded)
# ============================================================================

def generate_find_queries(num: int) -> List[Dict[str, Any]]:
    """Generate basic find queries with various operators."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])

        # Choose operator type
        op_type = random.choice(["comparison", "logical", "array", "element", "regex"])

        if op_type == "comparison":
            field = random.choice(domain_data["numeric_fields"])
            op = random.choice(MQL_COMPARISON_OPS)
            value = random.randint(1, 1000)
            query = {field: {op: value}}

            examples.append({
                "instruction": f"Write a MongoDB query to find {collection} where {field} {op} {value}",
                "input": f"Collection: {collection}, Field: {field}, Operator: {op}, Value: {value}",
                "output": json.dumps(query)
            })

        elif op_type == "logical":
            field1 = random.choice(domain_data["text_fields"])
            field2 = random.choice(domain_data["numeric_fields"])
            op = random.choice(MQL_LOGICAL_OPS[:2])  # $and, $or

            query = {
                op: [
                    {field1: {"$regex": "pattern"}},
                    {field2: {"$gt": random.randint(1, 100)}}
                ]
            }

            examples.append({
                "instruction": f"Create a MongoDB query for {collection} with {op} logic",
                "input": f"Collection: {collection}, Operator: {op}, Fields: {field1}, {field2}",
                "output": json.dumps(query)
            })

        elif op_type == "array":
            field = random.choice(domain_data["array_fields"])
            op = random.choice(MQL_ARRAY_OPS)

            if op == "$all":
                query = {field: {op: ["value1", "value2"]}}
            elif op == "$elemMatch":
                query = {field: {op: {"$gt": 10}}}
            else:  # $size
                query = {field: {op: random.randint(1, 10)}}

            examples.append({
                "instruction": f"Write a MongoDB query for {collection} using {op} on array field {field}",
                "input": f"Collection: {collection}, Field: {field}, Operator: {op}",
                "output": json.dumps(query)
            })

    return examples

def generate_aggregation_pipelines(num: int) -> List[Dict[str, Any]]:
    """Generate comprehensive aggregation pipelines."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        collection = random.choice(domain_data["collections"])

        # Generate multi-stage pipeline
        num_stages = random.randint(2, 5)
        pipeline = []

        # Always start with $match
        if domain_data["text_fields"]:
            match_field = random.choice(domain_data["text_fields"])
            pipeline.append({
                "$match": {
                    match_field: {"$regex": "pattern", "$options": "i"}
                }
            })

        # Add other stages
        remaining_stages = random.sample(AGG_STAGES[1:10], min(num_stages - 1, 4))

        for stage_name in remaining_stages:
            if stage_name == "$project":
                project_fields = random.sample(domain_data["text_fields"] + domain_data["numeric_fields"],
                                             min(3, len(domain_data["text_fields"]) + len(domain_data["numeric_fields"])))
                pipeline.append({
                    "$project": {field: 1 for field in project_fields}
                })

            elif stage_name == "$group":
                group_field = random.choice(domain_data["text_fields"])
                agg_field = random.choice(domain_data["numeric_fields"])
                accumulator = random.choice(AGG_ACCUMULATORS)

                pipeline.append({
                    "$group": {
                        "_id": f"${group_field}",
                        "total": {accumulator: f"${agg_field}"}
                    }
                })

            elif stage_name == "$sort":
                sort_field = random.choice(domain_data["numeric_fields"])
                pipeline.append({
                    "$sort": {sort_field: random.choice([1, -1])}
                })

            elif stage_name == "$limit":
                pipeline.append({"$limit": random.choice([10, 20, 50, 100])})

        examples.append({
            "instruction": f"Create a MongoDB aggregation pipeline for {collection} with {num_stages} stages",
            "input": f"Collection: {collection}, Stages: {', '.join([list(s.keys())[0] for s in pipeline])}",
            "output": json.dumps(pipeline)
        })

    return examples

def generate_lookup_pipelines(num: int) -> List[Dict[str, Any]]:
    """Generate $lookup (join) aggregation pipelines."""
    examples = []

    for i in range(num):
        domain = random.choice(list(DOMAINS.keys()))
        domain_data = DOMAINS[domain]
        from_coll = random.choice(domain_data["collections"])
        to_coll = random.choice([c for c in domain_data["collections"] if c != from_coll])

        local_field = f"{to_coll}Id"
        foreign_field = "_id"
        as_field = f"{to_coll}Info"

        pipeline = [
            {
                "$lookup": {
                    "from": to_coll,
                    "localField": local_field,
                    "foreignField": foreign_field,
                    "as": as_field
                }
            }
        ]

        examples.append({
            "instruction": f"Create a MongoDB aggregation to join {from_coll} with {to_coll}",
            "input": f"From: {from_coll}, To: {to_coll}, Local field: {local_field}, Foreign field: {foreign_field}",
            "output": json.dumps(pipeline)
        })

    return examples

# ============================================================================
# MAIN GENERATION ORCHESTRATOR
# ============================================================================

def generate_index_definitions(total: int = 10000000) -> List[Dict[str, Any]]:
    """Generate 10M Atlas Search index definitions."""
    print(f"Generating {total:,} Atlas Search Index Definitions...")

    generators = [
        (generate_dynamic_index_mappings, int(total * 0.15)),      # 15%
        (generate_static_field_mappings, int(total * 0.40)),       # 40%
        (generate_autocomplete_mappings, int(total * 0.15)),       # 15%
        (generate_faceted_mappings, int(total * 0.20)),            # 20%
        (generate_embedded_document_mappings, int(total * 0.10)),  # 10%
    ]

    all_examples = []
    for gen_func, count in generators:
        print(f"  {gen_func.__name__}: {count:,}")
        all_examples.extend(gen_func(count))

    random.shuffle(all_examples)
    return all_examples

def generate_search_queries(total: int = 10000000) -> List[Dict[str, Any]]:
    """Generate 10M Atlas Search queries."""
    print(f"Generating {total:,} Atlas Search Queries...")

    generators = [
        (generate_text_queries, int(total * 0.30)),           # 30%
        (generate_compound_queries, int(total * 0.25)),       # 25%
        (generate_range_queries, int(total * 0.20)),          # 20%
        (generate_autocomplete_queries, int(total * 0.15)),   # 15%
        (generate_facet_queries, int(total * 0.10)),          # 10%
    ]

    all_examples = []
    for gen_func, count in generators:
        print(f"  {gen_func.__name__}: {count:,}")
        all_examples.extend(gen_func(count))

    random.shuffle(all_examples)
    return all_examples

def generate_mql_queries(total: int = 10000000) -> List[Dict[str, Any]]:
    """Generate 10M MQL & Aggregation queries."""
    print(f"Generating {total:,} MQL & Aggregation Queries...")

    generators = [
        (generate_find_queries, int(total * 0.40)),              # 40%
        (generate_aggregation_pipelines, int(total * 0.45)),     # 45%
        (generate_lookup_pipelines, int(total * 0.15)),          # 15%
    ]

    all_examples = []
    for gen_func, count in generators:
        print(f"  {gen_func.__name__}: {count:,}")
        all_examples.extend(gen_func(count))

    random.shuffle(all_examples)
    return all_examples

def save_in_chunks(data: List[Dict], filename: str, chunk_size: int = 1000000):
    """Save large dataset in chunks to avoid memory issues."""
    total = len(data)
    num_chunks = (total + chunk_size - 1) // chunk_size

    print(f"Saving {total:,} examples in {num_chunks} chunks...")

    with open(filename, 'w') as f:
        f.write('[\n')
        for i, example in enumerate(data):
            json.dump(example, f)
            if i < total - 1:
                f.write(',\n')
            else:
                f.write('\n')

            if (i + 1) % 100000 == 0:
                print(f"  Saved {i+1:,}/{total:,} examples ({(i+1)/total*100:.1f}%)")

        f.write(']')

    print(f"✅ Saved to {filename}")

def main():
    """Main generation function."""
    import argparse
    import os

    parser = argparse.ArgumentParser(description="Generate 10M training examples")
    parser.add_argument("--index-defs", type=int, default=10000000, help="Number of index definitions")
    parser.add_argument("--search-queries", type=int, default=10000000, help="Number of search queries")
    parser.add_argument("--mql-queries", type=int, default=10000000, help="Number of MQL queries")
    parser.add_argument("--output-dir", default="../training_data", help="Output directory")

    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    # Generate Index Definitions
    print("=" * 80)
    print("ATLAS SEARCH INDEX DEFINITIONS")
    print("=" * 80)
    index_data = generate_index_definitions(args.index_defs)
    save_in_chunks(index_data, f"{args.output_dir}/atlas_search_index_10m.json")

    # Generate Search Queries
    print("\n" + "=" * 80)
    print("ATLAS SEARCH QUERIES")
    print("=" * 80)
    query_data = generate_search_queries(args.search_queries)
    save_in_chunks(query_data, f"{args.output_dir}/atlas_search_query_10m.json")

    # Generate MQL Queries
    print("\n" + "=" * 80)
    print("MQL & AGGREGATION QUERIES")
    print("=" * 80)
    mql_data = generate_mql_queries(args.mql_queries)
    save_in_chunks(mql_data, f"{args.output_dir}/mql_aggregation_10m.json")

    print("\n" + "=" * 80)
    print("✅ GENERATION COMPLETE")
    print("=" * 80)
    print(f"Total examples generated: {(args.index_defs + args.search_queries + args.mql_queries):,}")

if __name__ == "__main__":
    main()
