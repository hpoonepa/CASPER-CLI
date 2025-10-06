# CASPER

**CASPER (Combined Amplification & Spacer Engine for RPA-Cas12a)**  
A combined RPA primer and CRISPR-Cas12a crRNA designer optimized to create pairs that work together effectively.  

Given a target (and optional background genomes), CASPER generates sequences and produces rankings for candidate RPA amplicons, primers, and crRNAs using a **composite ranking framework**.  
This framework integrates multiple features important for RPA + Cas12a design and applies **weights trained on 100 experimental primer–crRNA pairs** from previous research.

---

## Installation

### From PyPI (Recommended)
```bash
pip install casper-bio
```

### From Source
```bash
git clone https://github.com/nishhc/CASPER.git
cd CASPER
pip install -e .
```

### Development Installation
```bash
git clone https://github.com/nishhc/CASPER.git
cd CASPER
pip install -e ".[dev]"
```

---

## Quick Start

### Full Pipeline
Run the complete CASPER pipeline with a target FASTA file:

```bash
casper --target-fasta target.fasta
```

This will:
1. Generate primer pairs from the target sequence
2. Filter based on GC content and other criteria
3. Calculate all features
4. Rank primer pairs
5. Output results to the `output/` directory

### Using Existing Primers
If you already have primer pairs, you can skip generation:

```bash
casper --target-fasta target.fasta --input-csv existing_primers.csv
```

### Custom Output Directory
```bash
casper --target-fasta target.fasta --output-dir my_results/
```

---

## Command-Line Tools

CASPER provides several specialized commands for different stages of the pipeline:

### 1. Generate Primer Pairs
```bash
casper-generate --target-fasta target.fasta --output pairs.csv
```

Options:
- `--min-primer-length`: Minimum primer length (default: 18)
- `--max-primer-length`: Maximum primer length (default: 25)
- `--min-amplicon-length`: Minimum amplicon length (default: 70)
- `--max-amplicon-length`: Maximum amplicon length (default: 200)

### 2. Filter Primers
```bash
casper-filter --input pairs.csv --output filtered.csv
```

Options:
- `--min-gc`: Minimum GC content (default: 30)
- `--max-gc`: Maximum GC content (default: 70)

### 3. Calculate Features
```bash
casper-features --input filtered.csv --output features.csv
```

Calculate specific features:
```bash
casper-features --input filtered.csv --features gc_content tm_analysis --output features.csv
```

### 4. Rank Primers
```bash
casper-rank --input features.csv --output ranked.csv --num-sets 10
```

### 5. Predict Performance
```bash
casper-predict --input features.csv --threshold 0.5
```

Save predictions to file:
```bash
casper-predict --input features.csv --output predictions.json
```

---

## Python API

You can also use CASPER programmatically:

```python
from casper import SequenceData, PairGenerator, PrimerFilter, FeatureCalculator, Ranker

# Load target sequence
sequence_data = SequenceData("target.fasta")
sequence_data.preprocess()

# Generate primer pairs
generator = PairGenerator(sequence_data)
generator.generate_primers_pairs(
    sequence_data.sequence,
    primer_len=[18, 25],
    amplicon_len=[70, 200],
    crrnalen=[17, 24]
)
generator.to_csv("pairs.csv")

# Filter primers
filter_obj = PrimerFilter("pairs.csv")
filtered = filter_obj.run([30, 70])  # GC content range
filtered.to_csv("filtered.csv", index=False)

# Calculate features
features = FeatureCalculator("filtered.csv")
features.compute_all_features()
features.to_csv("features.csv")

# Rank primers
ranker = Ranker("features.csv")
ranker.rank()
ranker.to_csv("ranked.csv", num_sets=10)
```

---

## Configuration

Create a `config.ini` file to customize default parameters:

```ini
[FEATURES]
MIN_PRIMER_LENGTH = 18
MAX_PRIMER_LENGTH = 25
MIN_AMPLICON_LENGTH = 70
MAX_AMPLICON_LENGTH = 200
MIN_CRRNA_LENGTH = 17
MAX_CRRNA_LENGTH = 24
MIN_GC_CONTENT = 30
MAX_GC_CONTENT = 70
NUM_SETS = 10
```

---

## Features

CASPER evaluates a wide range of features to rank candidate primer–crRNA pairs.  

### 1. GC Content
- **Forward primer GC%**: 30–70%  
- **Reverse primer GC%**: 30–70%  
- **Amplicon GC%**: 30–70%  
- Ensures stable but not overly strong binding.  

---

### 2. Primer 3′ End Stability
- `fp_3p_self_run` and `rp_3p_self_run` ≤ 2  
- Prevents self-priming and nonspecific elongation.  

---

### 3. Homopolymer Runs
- Forward/reverse primers: max run ≤ 4  
- Amplicon: max run ≤ 5  
- Avoids slippage or polymerase stalling.  

---

### 4. Dimerization Checks
- **Self-dimers**: `fp_self_dimer_pct`, `rp_self_dimer_pct`  
- **Cross-dimers**: `fp_rp_cross_dimer_pct`  
- Ensures efficient amplification.  

---

### 5. Thermodynamic Balance
- Primer melting temperature (**Tm**): `fp_tm_C`, `rp_tm_C`  
- ΔTm (`delta_tm_C`) kept within an acceptable range  
- Reduces imbalance in primer annealing.  

---

### 6. Protospacer/PAM Overlap
- Ensures primers do not overlap Cas12a protospacer or PAM (`overlap_protospacer`, `overlap_pam`)  
- Prevents competition between amplification and Cas12a targeting.  

---

### 7. crRNA Off-Target Risk
- `crrna_offtarget_mm_imp`: mismatch impact scores based on genome background scans  
- Penalizes guides likely to bind unintended loci.  

---

### 8. Primer Off-Target Risk
- Forward primer: `fp_offtarget_mm_imp`  
- Reverse primer: `rp_offtarget_mm_imp`  
- Ensures specific amplification.  

---

### 9. Guide Seed Region Stability
- Seed **GC%** (`seed_gc_pct`)  
- Seed **max run** (`seed_max_run`)  
- Seed **unpaired fraction** (`guide_seed_unpaired_frac`)  
- Ensures guide accessibility and prevents overly rigid binding.  

---

### 10. Guide RNA Folding
- Predicted minimum free energy: `guide_mfe_kcal`  
- Avoids crRNAs with highly stable hairpins that hinder Cas12a binding.  

---
## Scoring
CASPER’s scoring framework is built on weights derived from experimental RPA–CRISPR-Cas12a designs reported in prior research. Each feature is assigned an importance value based on how strongly it influenced successful amplification and detection in these studies.

Currently, CASPER uses these predetermined weights to evaluate candidate primer–crRNA pairs, ensuring that the scoring reflects patterns validated in published literature.
Our predetermined weights are as follows
```
    "crrna_offtarget_mm_imp": 0.1096,
    "fp_offtarget_mm_imp":    0.1005,
    "rp_offtarget_mm_imp":    0.1005,

    "fp_3p_self_run":         0.0593,
    "rp_3p_self_run":         0.0593,
    "fp_rp_3p_cross_run":     0.0593,

    "fp_self_dimer_pct":      0.0365,
    "rp_self_dimer_pct":      0.0365,
    "fp_rp_cross_dimer_pct":  0.0365,
    "fp_gc_pct":              0.0228,
    "rp_gc_pct":              0.0228,
    "amplicon_gc_pct":        0.0228,

    "seed_max_run":           0.0319,
    "seed_gc_pct":            0.0228,
    "guide_mfe_kcal":         0.0136,
    "guide_seed_unpaired_frac": 0.0274,

    "delta_tm_C":             0.0913,
    "fp_tm_C":                0.0274,
    "rp_tm_C":                0.0274,

    "overlap_protospacer":    0.0182,
    "overlap_pam":            0.0182,
```

We are also developing a feature that will allow users to customize or adjust weights based on their own experimental datasets—making CASPER adaptable to diverse targets, conditions, and research goals.
---
##  Implementation

```
git clone https://github.com/nishhc/CASPER.git
conda create --name CASPER python=3.12
conda activate CASPER
cd CASPER
pip install -r requirements.txt
```
To use the generator model to generate new RPA primers and crRNAs, add the fasta file of your target fasta into the main CASPER directory.
Then, run
```
python src/main.py
```
The script will run through multiple steps and end with all the ranked sequences with the scores in ranked.csv

To use the predictor model to predict the score of existing RPA primers and crRNAs, add the sequences to target.fasta. Then, run
```
python src/orderedsequences.csv
```
The resulting sequences will be in rankedsequences.csv.
---
