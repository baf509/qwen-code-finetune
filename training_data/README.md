# Training Data Formats

This folder contains your training data for fine-tuning Qwen Code 2.5 7B.

## Supported Formats

### 1. Question-Answer Format (Recommended for Simple Tasks)

**File:** `example_qa_pairs.json`

```json
[
  {
    "question": "Write a Python function to reverse a string.",
    "response": "Here's a Python function to reverse a string:\n\n```python\ndef reverse_string(s):\n    return s[::-1]\n```"
  }
]
```

**Best for:**
- Simple Q&A pairs
- Code completion tasks
- Direct coding questions

**Pros:**
- Simple and clean
- Easy to create and maintain
- Works well for conversational data

### 2. Instruction Format (Recommended for Complex Tasks)

**File:** `example_instruction_format.json`

```json
[
  {
    "instruction": "Fix the following code.",
    "input": "def add(a, b)\\n    return a + b",
    "output": "The code has a syntax error..."
  }
]
```

**Best for:**
- Code review and fixes
- Tasks with additional context
- Multi-step instructions
- Code explanation and improvement

**Pros:**
- Separates instruction from context
- Better for complex tasks
- Standard format used in many datasets
- Allows for empty "input" field when no context needed

## Which Format Should You Use?

### Use **Question-Answer Format** when:
- Your data is simple Q&A pairs
- No additional context is needed
- You want minimal structure
- Building a conversational code assistant

### Use **Instruction Format** when:
- Tasks require additional context (code to fix, explain, etc.)
- You want more structured data
- Following standard instruction-tuning practices
- Need to separate "what to do" from "what to work with"

## Creating Your Own Dataset

### Option 1: Start with Examples
1. Copy one of the example files
2. Rename it to your dataset name
3. Add your own data following the same structure

### Option 2: Use the Preparation Script
```bash
cd scripts
python prepare_dataset.py
```

Edit the script to load and format your data.

### Option 3: Manual Creation
Create a JSON file with an array of objects:

```json
[
  {
    "question": "Your question here",
    "response": "Your detailed response here"
  },
  {
    "question": "Another question",
    "response": "Another response"
  }
]
```

## Data Quality Guidelines

### 1. Size Recommendations
- **Under 300 examples**: Use instruct models (pre-trained on instructions)
- **300-1000 examples**: Either base or instruct models work
- **Over 1000 examples**: Can fine-tune base models effectively

### 2. Quality over Quantity
- 100 high-quality examples > 1000 low-quality examples
- Ensure responses are accurate and complete
- Include diverse examples covering your use case

### 3. Format Consistency
- Use consistent code formatting
- Include explanatory text when helpful
- Add docstrings and comments in code examples
- Use markdown code blocks for better formatting

### 4. Example Structure
Good response structure:
1. Brief explanation
2. Code block with syntax highlighting
3. Example usage (if applicable)
4. Edge case handling (if relevant)

## Using Your Data in Training

### Method 1: Direct File Path
Edit `finetune_qwen.py`:

```python
# Load from local JSON file
from datasets import load_dataset

dataset = load_dataset('json', data_files='../training_data/your_file.json')
```

### Method 2: Using the Updated Script
The training script now supports a `--data-file` parameter:

```bash
python finetune_qwen.py --data-file ../training_data/example_qa_pairs.json
```

### Method 3: Multiple Files
```python
dataset = load_dataset('json', data_files={
    'train': '../training_data/train.json',
    'validation': '../training_data/val.json'
})
```

## File Naming Conventions

Recommended naming:
- `train.json` - Main training data
- `val.json` or `validation.json` - Validation data
- `test.json` - Test data (for final evaluation)
- `example_*.json` - Example/template files

## Common Mistakes to Avoid

1. **Inconsistent Keys**: Stick to one format (question/response OR instruction/input/output)
2. **Missing Commas**: Valid JSON requires commas between array elements
3. **Unescaped Characters**: Escape special characters in strings
4. **Empty Responses**: Always provide meaningful responses
5. **Too Short**: Responses should be detailed enough to be useful

## Validation

Before training, validate your JSON:

```bash
python -m json.tool your_file.json > /dev/null
```

If no errors, your JSON is valid!

## Example Datasets on HuggingFace

If you need inspiration or starting points:
- `iamtarun/python_code_instructions_18k_alpaca`
- `code_search_net`
- `codeparrot/github-code`
- `bigcode/the-stack`

Browse more at: https://huggingface.co/datasets?task_categories=task_categories:text-generation&sort=downloads

## Tips for Creating Training Data

1. **Start Small**: Begin with 50-100 examples to test
2. **Iterate**: Train, test, identify gaps, add more data
3. **Diversity**: Cover various difficulty levels and use cases
4. **Real Examples**: Use actual questions/problems you want to solve
5. **Review Outputs**: Test the model and add corrections to training data

## Need Help?

- Check example files in this folder
- Review the main README.md for training instructions
- Validate JSON structure before training
- Start with small datasets to test the pipeline
