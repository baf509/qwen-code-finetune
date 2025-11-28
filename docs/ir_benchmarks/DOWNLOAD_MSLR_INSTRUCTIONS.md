# How to Download MSLR-WEB10K Benchmark

## Option 1: Official Microsoft Research Page (Recommended)

The MSLR-WEB10K dataset is officially hosted by Microsoft Research. Unfortunately, direct wget downloads are not available, but you can download it through your browser.

### Steps:

1. **Visit the Microsoft Research MSLR Page**:
   ```
   https://www.microsoft.com/en-us/research/project/mslr/
   ```

2. **Click on "MSLR-WEB10K"** in the downloads section

3. **Accept the License Agreement**

4. **Download the ZIP file** (approximately 1.5 GB)

5. **Transfer to Server**:
   ```bash
   # On your local machine, upload to server:
   scp MSLR-WEB10K.zip user@server:/root/qwen-code-finetune/ir_benchmarks/datasets/mslr-web10k/
   ```

6. **Extract on Server**:
   ```bash
   cd /root/qwen-code-finetune/ir_benchmarks/datasets/mslr-web10k
   unzip MSLR-WEB10K.zip
   ```

## Option 2: Alternative Sources

### From Academic Torrents (if available):
```bash
# Check if available on academic torrents
# https://academictorrents.com/
```

### From GitHub Mirrors:
Some researchers have created mirrors, but always verify data integrity.

## Option 3: Use a Smaller Alternative for Testing

While waiting for MSLR-WEB10K, you can use the smaller **MQ2007** dataset from LETOR:

### Download MQ2007 (Much Smaller, ~50MB):

```bash
cd /root/qwen-code-finetune/ir_benchmarks/datasets
mkdir -p mq2007
cd mq2007

# Download MQ2007 from LETOR
wget https://sourceforge.net/projects/lemur/files/lemur/RankLib-2.1/MQ2007.rar/download -O MQ2007.rar

# Install unrar if needed
apt-get update && apt-get install -y unrar

# Extract
unrar x MQ2007.rar
```

## Expected File Structure After Download

After downloading and extracting MSLR-WEB10K, you should have:

```
ir_benchmarks/datasets/mslr-web10k/
├── Fold1/
│   ├── train.txt
│   ├── vali.txt
│   └── test.txt
├── Fold2/
│   ├── train.txt
│   ├── vali.txt
│   └── test.txt
├── Fold3/
│   ├── train.txt
│   ├── vali.txt
│   └── test.txt
├── Fold4/
│   ├── train.txt
│   ├── vali.txt
│   └── test.txt
└── Fold5/
    ├── train.txt
    ├── vali.txt
    └── test.txt
```

Or in the root format:
```
ir_benchmarks/datasets/mslr-web10k/
├── train.txt  (or Fold1/train.txt)
├── vali.txt
└── test.txt
```

## File Format

Each line in the data files follows LibSVM format:
```
<label> qid:<qid> <feature_id>:<value> ... # <comment>
```

Example:
```
2 qid:1 1:3 2:0 3:2 4:2 ... 136:0 # docid = GX029-35-5894638
```

Where:
- `2` = relevance label (0-4 scale)
- `qid:1` = query ID 1
- `1:3` = feature 1 has value 3
- `# docid = ...` = document identifier

## Verify Download

After extracting, verify the files:

```bash
cd /root/qwen-code-finetune/ir_benchmarks/datasets/mslr-web10k

# Check file exists
ls -lh Fold1/train.txt

# Should show file size around 200-300MB

# Count queries
cut -d' ' -f2 Fold1/train.txt | sort -u | wc -l
# Should show around 6,000-7,000 queries

# Count documents
wc -l Fold1/train.txt
# Should show around 700,000-800,000 lines
```

## Using the Downloaded Data

Once downloaded, use it in your evaluation:

```python
from ir_benchmarks import IREvaluationPipeline

# Point to Fold1 for training
pipeline = IREvaluationPipeline(
    benchmark_name="mslr-web10k",
    benchmark_data_dir="ir_benchmarks/datasets/mslr-web10k/Fold1",
    simulate=False  # Use actual data
)

# Load the benchmark
pipeline.load_benchmark()

# Run evaluation
metrics = pipeline.run_full_pipeline(max_queries=100)
```

## Troubleshooting

### Issue: Files not found
**Solution**: Check that you've extracted to the correct directory and that the folder structure matches

### Issue: Permission denied
**Solution**:
```bash
chmod -R 755 ir_benchmarks/datasets/mslr-web10k
```

### Issue: Out of disk space
**Solution**: MSLR-WEB10K is large (~1.5GB compressed, ~2.5GB extracted). Check available space:
```bash
df -h /root
```

## Quick Test Without Full Download

To test the system without downloading the full dataset, we can create a small sample file:

```bash
cd /root/qwen-code-finetune
python -c "
# Create a minimal sample for testing
import os
os.makedirs('ir_benchmarks/datasets/mslr-web10k', exist_ok=True)

sample_data = '''2 qid:1 1:3 2:0 3:2 4:2.0 5:0 6:0.666667 7:0 8:0 9:0 10:0.090909 # doc1
1 qid:1 1:2 2:0 3:2 4:2.0 5:0 6:0.5 7:0 8:0 9:0 10:0.090909 # doc2
0 qid:1 1:1 2:0 3:1 4:1.0 5:0 6:0.333333 7:0 8:0 9:0 10:0.090909 # doc3
3 qid:2 1:5 2:1 3:3 4:3.0 5:1 6:0.8 7:1 8:1 9:1 10:0.181818 # doc4
2 qid:2 1:4 2:1 3:2 4:2.0 5:0 6:0.666667 7:0 8:0 9:0 10:0.181818 # doc5
'''

with open('ir_benchmarks/datasets/mslr-web10k/train.txt', 'w') as f:
    f.write(sample_data)

print('Created sample dataset for testing')
"
```

Then test:
```bash
python -c "
from ir_benchmarks import MSLRLoader

loader = MSLRLoader('ir_benchmarks/datasets/mslr-web10k', fold='train')
loader.load()
print(f'Loaded {len(loader.queries)} queries')
print(f'Loaded {len(loader.qrels)} query-document pairs')
"
```

## Next Steps

1. Download MSLR-WEB10K from Microsoft Research
2. Extract to `ir_benchmarks/datasets/mslr-web10k/`
3. Verify file structure
4. Run evaluation pipeline
5. Compare different query strategies!

## Additional Resources

- **MSLR Paper**: https://www.microsoft.com/en-us/research/publication/mslr-web30k/
- **LETOR**: https://www.microsoft.com/en-us/research/project/letor-learning-rank-information-retrieval/
- **LibSVM Format**: https://www.csie.ntu.edu.tw/~cjlin/libsvm/

---

**Note**: Due to licensing requirements, MSLR-WEB10K must be downloaded manually from Microsoft Research after accepting their terms of use.
