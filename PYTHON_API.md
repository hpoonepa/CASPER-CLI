# Python API Documentation

## Overview

CASPER provides both command-line tools and a comprehensive Python API for integration into other Python projects. The API is designed to be simple and intuitive while providing full access to all CASPER functionality.

## Installation

```bash
pip install casper-bio
```

## Quick Start

### Simple Usage
```python
import casper

# Design primers for your sequence
sequence = "ATCGATCGATCGTAGCTACGTAGCT..." # Your target sequence
results = casper.design_primers(sequence)

# Get the best primer pair
best_primer = results.iloc[0]
print(f"Forward primer: {best_primer['fp']}")
print(f"Reverse primer: {best_primer['rp']}")
print(f"crRNA: {best_primer['crrna']}")
```

### Advanced Usage
```python
import casper

# Custom configuration
config = {
    "MIN_PRIMER_LENGTH": 20,
    "MAX_PRIMER_LENGTH": 30,
    "MIN_AMPLICON_LENGTH": 80,
    "MAX_AMPLICON_LENGTH": 150,
    "NUM_SETS": 5
}

# Initialize CASPER with config
casper_tool = casper.CASPER(config)

# Step-by-step pipeline
pairs = casper_tool.generate(sequence, sequence_name="my_target")
filtered = casper_tool.filter(pairs)
features = casper_tool.calculate_features(filtered)
ranked = casper_tool.rank(features, num_results=5)
```

## API Reference

### High-Level Functions

#### `casper.design_primers(sequence, config=None, sequence_name=None, num_results=10)`
Complete primer design pipeline.

**Parameters:**
- `sequence` (str): Target DNA sequence
- `config` (dict, optional): Configuration parameters
- `sequence_name` (str, optional): Name for the sequence
- `num_results` (int): Number of top results to return

**Returns:** pandas.DataFrame with ranked primer pairs

#### `casper.generate_primers(sequence, config=None, sequence_name=None)`
Generate primer pairs only.

#### `casper.filter_primers(primers_df, config=None)`
Filter existing primer pairs.

#### `casper.calculate_features(primers_df)`
Calculate features for primer pairs.

#### `casper.rank_primers(features_df, num_results=10)`
Rank primer pairs by features.

### CASPER Class

#### `casper.CASPER(config=None)`
Main class for primer design with full control over the pipeline.

**Methods:**
- `generate(sequence, sequence_name=None)`: Generate primer pairs
- `filter(primers_df)`: Filter primer pairs
- `calculate_features(primers_df)`: Calculate features
- `rank(features_df, num_results=None)`: Rank primers
- `design_primers(sequence, sequence_name=None, num_results=10)`: Full pipeline

### Core Classes

For advanced users who need direct access to the underlying components:

- `casper.SequenceData(fasta_file)`: Handle sequence data
- `casper.PairGenerator(sequence_data)`: Generate primer pairs
- `casper.PrimerFilter(csv_file)`: Filter primers
- `casper.FeatureCalculator(csv_file)`: Calculate features
- `casper.Ranker(csv_file)`: Rank primers

## Configuration

Default configuration parameters:

```python
config = {
    "MIN_PRIMER_LENGTH": 18,      # Minimum primer length (bp)
    "MAX_PRIMER_LENGTH": 25,      # Maximum primer length (bp)
    "MIN_AMPLICON_LENGTH": 70,    # Minimum amplicon length (bp)
    "MAX_AMPLICON_LENGTH": 200,   # Maximum amplicon length (bp)
    "MIN_CRRNA_LENGTH": 17,       # Minimum crRNA length (bp)
    "MAX_CRRNA_LENGTH": 24,       # Maximum crRNA length (bp)
    "MIN_GC_CONTENT": 30,         # Minimum GC content (%)
    "MAX_GC_CONTENT": 70,         # Maximum GC content (%)
    "NUM_SETS": 10                # Number of top results to return
}
```

## Examples

### Example 1: Basic Primer Design
```python
import casper

sequence = "ATCGATCGATCGTAGCTACGTAGCTACGTAGCTACG" * 5
results = casper.design_primers(sequence)

print(f"Designed {len(results)} primer pairs")
for i, row in results.head(3).iterrows():
    print(f"\nPrimer {i+1}:")
    print(f"  Forward: {row['fp']}")
    print(f"  Reverse: {row['rp']}")
    print(f"  Score: {row.get('composite_score', 'N/A')}")
```

### Example 2: Batch Processing
```python
import casper
import pandas as pd

sequences = {
    "target1": "ATCGATCGATCG..." * 10,
    "target2": "GCTAGCTAGCTA..." * 10,
    "target3": "TACGTACGTACG..." * 10
}

all_results = []
for name, seq in sequences.items():
    results = casper.design_primers(seq, sequence_name=name, num_results=3)
    results['target_name'] = name
    all_results.append(results)

combined = pd.concat(all_results, ignore_index=True)
combined.to_csv("all_primers.csv", index=False)
```

### Example 3: Custom Pipeline
```python
import casper

# Initialize with custom settings
config = {
    "MIN_PRIMER_LENGTH": 20,
    "MAX_PRIMER_LENGTH": 28,
    "NUM_SETS": 5
}

casper_tool = casper.CASPER(config)

# Step-by-step execution
sequence = "YOUR_SEQUENCE_HERE"
pairs = casper_tool.generate(sequence)
print(f"Generated {len(pairs)} pairs")

filtered = casper_tool.filter(pairs)
print(f"Filtered to {len(filtered)} pairs")

features = casper_tool.calculate_features(filtered)
print(f"Calculated features for {len(features)} pairs")

ranked = casper_tool.rank(features, num_results=3)
print(f"Top 3 primers selected")
```

### Example 4: Integration with BioPython
```python
import casper
from Bio import SeqIO

# Read sequence from FASTA file
for record in SeqIO.parse("target.fasta", "fasta"):
    sequence = str(record.seq)
    name = record.id
    
    # Design primers
    results = casper.design_primers(sequence, sequence_name=name)
    
    # Save results
    results.to_csv(f"{name}_primers.csv", index=False)
    print(f"Primers for {name} saved")
```

## Data Structures

### Input Data
- **Sequence**: DNA sequence as string (ATCG characters)
- **Configuration**: Dictionary with parameter names as keys

### Output Data
Results are returned as pandas DataFrames with columns:
- `fp`: Forward primer sequence
- `rp`: Reverse primer sequence  
- `crrna`: crRNA sequence
- `amplicon`: Amplicon sequence
- `composite_score`: Overall ranking score (if ranked)
- Additional feature columns (GC content, melting temps, etc.)

## Error Handling

```python
import casper

try:
    results = casper.design_primers(sequence)
    if len(results) == 0:
        print("No suitable primers found")
    else:
        print(f"Found {len(results)} primer pairs")
except ValueError as e:
    print(f"Input error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Performance Notes

- Primer generation can be slow for long sequences (>1000bp)
- Consider using shorter amplicon lengths for faster results
- Feature calculation and ranking are generally fast
- Results are cached in temporary files during processing

## Support

For complete examples and use cases, see `PYTHON_API_EXAMPLES.md`.

For CLI usage, run: `casper --help`