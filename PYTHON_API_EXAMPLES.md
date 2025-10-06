# CASPER Python API Examples

This document provides comprehensive examples of how to use CASPER in your Python code.

## Installation

```bash
pip install casper-bio
```

## Quick Start

### 1. Simple Primer Design

```python
import casper

# Design primers for a target sequence
sequence = "ATCGATCGATCGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTAGCTACG" * 5
results = casper.design_primers(sequence)

print(f"Found {len(results)} primer pairs")
print(f"Best primer pair:")
print(f"  Forward: {results.iloc[0]['fp']}")
print(f"  Reverse: {results.iloc[0]['rp']}")
print(f"  crRNA: {results.iloc[0]['crrna']}")
print(f"  Score: {results.iloc[0].get('composite_score', 'N/A')}")
```

### 2. Step-by-Step Pipeline

```python
import casper

# Initialize CASPER with custom configuration
config = {
    "MIN_PRIMER_LENGTH": 20,
    "MAX_PRIMER_LENGTH": 30,
    "MIN_AMPLICON_LENGTH": 80,
    "MAX_AMPLICON_LENGTH": 150,
    "NUM_SETS": 5
}

casper_tool = casper.CASPER(config)

# Your target sequence
sequence = "ATCGATCGATCGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTAGCTACG" * 5

# Step 1: Generate primer pairs
print("Generating primer pairs...")
pairs = casper_tool.generate(sequence, sequence_name="my_target")
print(f"Generated {len(pairs)} primer pairs")

# Step 2: Filter primers
print("Filtering primers...")
filtered = casper_tool.filter(pairs)
print(f"After filtering: {len(filtered)} primer pairs")

# Step 3: Calculate features
print("Calculating features...")
features = casper_tool.calculate_features(filtered)
print(f"Calculated features for {len(features)} primer pairs")

# Step 4: Rank primers
print("Ranking primers...")
ranked = casper_tool.rank(features, num_results=5)
print(f"Top {len(ranked)} primer pairs:")

for i, row in ranked.iterrows():
    print(f"  {i+1}. Score: {row.get('composite_score', 'N/A'):.3f}")
    print(f"     Forward: {row['fp']}")
    print(f"     Reverse: {row['rp']}")
    print()
```

### 3. Working with Multiple Sequences

```python
import casper
import pandas as pd

sequences = {
    "target1": "ATCGATCGATCGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTAGCTACG" * 3,
    "target2": "GCTAGCTAGCTAGCATCGATCGATCGATCGTAGCTACGTAGCTACGTAGCT" * 3,
    "target3": "TACGTACGTACGTATCGATCGATCGATCGTAGCTACGTAGCTACGTAGCTA" * 3
}

all_results = []

for name, seq in sequences.items():
    print(f"Processing {name}...")
    results = casper.design_primers(seq, sequence_name=name, num_results=3)
    results['target_name'] = name
    all_results.append(results)

# Combine all results
combined_results = pd.concat(all_results, ignore_index=True)
print(f"\nTotal primer pairs found: {len(combined_results)}")

# Find best primer for each target
best_primers = combined_results.loc[combined_results.groupby('target_name')['composite_score'].idxmax()]
print("\nBest primer for each target:")
for _, row in best_primers.iterrows():
    print(f"{row['target_name']}: {row['fp']} (Score: {row.get('composite_score', 'N/A'):.3f})")
```

### 4. Custom Configuration

```python
import casper

# Create custom configuration
custom_config = {
    "MIN_PRIMER_LENGTH": 18,      # Minimum primer length
    "MAX_PRIMER_LENGTH": 25,      # Maximum primer length
    "MIN_AMPLICON_LENGTH": 70,    # Minimum amplicon length
    "MAX_AMPLICON_LENGTH": 200,   # Maximum amplicon length
    "MIN_CRRNA_LENGTH": 17,       # Minimum crRNA length
    "MAX_CRRNA_LENGTH": 24,       # Maximum crRNA length
    "MIN_GC_CONTENT": 30,         # Minimum GC content (%)
    "MAX_GC_CONTENT": 70,         # Maximum GC content (%)
    "NUM_SETS": 10                # Number of top results to return
}

# Use custom configuration
results = casper.design_primers(
    sequence="YOUR_TARGET_SEQUENCE_HERE",
    config=custom_config,
    num_results=5
)
```

### 5. Individual Component Usage

```python
import casper

# If you only need specific functionality

# Just generate primers
primers = casper.generate_primers("ATCGATCGATCG" * 20)
print(f"Generated {len(primers)} primers")

# Just filter existing primers (from DataFrame)
filtered = casper.filter_primers(primers)
print(f"After filtering: {len(filtered)} primers")

# Just calculate features
features = casper.calculate_features(filtered)
print(f"Features calculated for {len(features)} primers")

# Just rank primers
ranked = casper.rank_primers(features, num_results=5)
print(f"Top 5 ranked primers")
```

### 6. Working with Files

```python
import casper
import pandas as pd

# Read sequence from FASTA file
from Bio import SeqIO

def read_fasta(filename):
    """Read first sequence from FASTA file."""
    for record in SeqIO.parse(filename, "fasta"):
        return str(record.seq)

# Load your sequence
sequence = read_fasta("my_target.fasta")

# Design primers
results = casper.design_primers(sequence)

# Save results to CSV
results.to_csv("primer_results.csv", index=False)
print("Results saved to primer_results.csv")

# Load and work with existing results
existing_results = pd.read_csv("primer_results.csv")
top_5 = existing_results.head(5)
print("Top 5 primers:")
print(top_5[['fp', 'rp', 'crrna', 'composite_score']])
```

### 7. Error Handling

```python
import casper

def safe_primer_design(sequence, max_retries=3):
    """Safely design primers with error handling."""
    
    if len(sequence) < 100:
        raise ValueError("Sequence too short for primer design (minimum 100 bp)")
    
    for attempt in range(max_retries):
        try:
            results = casper.design_primers(sequence)
            if len(results) > 0:
                return results
            else:
                print(f"Attempt {attempt + 1}: No primers found")
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt == max_retries - 1:
                raise
    
    return None

# Usage
try:
    sequence = "ATCGATCGATCG" * 20
    results = safe_primer_design(sequence)
    if results is not None:
        print(f"Successfully found {len(results)} primers")
    else:
        print("No primers could be designed")
except Exception as e:
    print(f"Error: {e}")
```

### 8. Integration with Other Tools

```python
import casper
import matplotlib.pyplot as plt
import seaborn as sns

# Design primers
sequence = "ATCGATCGATCG" * 20
results = casper.design_primers(sequence, num_results=20)

# Visualize results
plt.figure(figsize=(12, 8))

# Plot primer lengths vs scores
plt.subplot(2, 2, 1)
plt.scatter(results['fp'].str.len(), results.get('composite_score', [0]*len(results)))
plt.xlabel('Forward Primer Length')
plt.ylabel('Composite Score')
plt.title('Primer Length vs Score')

# Plot GC content distribution
plt.subplot(2, 2, 2)
gc_content = results['fp'].apply(lambda x: (x.count('G') + x.count('C')) / len(x) * 100)
plt.hist(gc_content, bins=10)
plt.xlabel('GC Content (%)')
plt.ylabel('Frequency')
plt.title('Forward Primer GC Content Distribution')

plt.tight_layout()
plt.show()

# Export for further analysis
results.to_excel("primer_analysis.xlsx", index=False)
print("Results exported to primer_analysis.xlsx")
```

## API Reference

### Main Classes

- **`casper.CASPER(config=None)`**: Main class for primer design
- **`casper.SequenceData(fasta_file)`**: Handle sequence data
- **`casper.PairGenerator(sequence_data)`**: Generate primer pairs
- **`casper.PrimerFilter(csv_file)`**: Filter primers
- **`casper.FeatureCalculator(csv_file)`**: Calculate features
- **`casper.Ranker(csv_file)`**: Rank primers

### Convenience Functions

- **`casper.design_primers(sequence, config=None, sequence_name=None, num_results=10)`**: Complete pipeline
- **`casper.generate_primers(sequence, config=None, sequence_name=None)`**: Generate only
- **`casper.filter_primers(primers_df, config=None)`**: Filter only
- **`casper.calculate_features(primers_df)`**: Features only
- **`casper.rank_primers(features_df, num_results=10)`**: Rank only

### Configuration Parameters

```python
config = {
    "MIN_PRIMER_LENGTH": 18,      # Default: 18
    "MAX_PRIMER_LENGTH": 25,      # Default: 25
    "MIN_AMPLICON_LENGTH": 70,    # Default: 70
    "MAX_AMPLICON_LENGTH": 200,   # Default: 200
    "MIN_CRRNA_LENGTH": 17,       # Default: 17
    "MAX_CRRNA_LENGTH": 24,       # Default: 24
    "MIN_GC_CONTENT": 30,         # Default: 30
    "MAX_GC_CONTENT": 70,         # Default: 70
    "NUM_SETS": 10                # Default: 10
}
```