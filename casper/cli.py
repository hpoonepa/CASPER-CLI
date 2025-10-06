"""
Command-line interface for CASPER package.

This module provides CLI commands for:
- Full pipeline execution
- Individual component operations (generate, filter, features, rank, predict)
"""

import argparse
import os
import sys
import shutil
import configparser
from pathlib import Path
from typing import Optional, List

# Import CASPER modules
from casper.utils.target_input_handler import SequenceData
from casper.utils.casper_logger import clog
from casper.set_generation.base_set_generator import PairGenerator
from casper.set_generation.base_filters import PrimerFilter
from casper.set_generation.complex_features import FeatureCalculator
from casper.ranking.ranker import Ranker


def load_config(config_path: Optional[str] = None) -> dict:
    """Load configuration from config.ini file or use defaults."""
    config = configparser.ConfigParser()
    
    # Set defaults
    defaults = {
        "MIN_PRIMER_LENGTH": "18",
        "MAX_PRIMER_LENGTH": "25",
        "MIN_AMPLICON_LENGTH": "70",
        "MAX_AMPLICON_LENGTH": "200",
        "MIN_CRRNA_LENGTH": "17",
        "MAX_CRRNA_LENGTH": "24",
        "MIN_GC_CONTENT": "30",
        "MAX_GC_CONTENT": "70",
        "NUM_SETS": "10"
    }
    
    if config_path and os.path.exists(config_path):
        try:
            config.read(config_path)
            return {key: int(config["FEATURES"][key]) for key in defaults.keys()}
        except Exception as e:
            clog(f"Error reading config file: {e}. Using defaults.", "CONFIG")
    
    return {key: int(value) for key, value in defaults.items()}


def ensure_output_dir(output_dir: str) -> None:
    """Create and clean output directory."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    else:
        # Clean existing files
        for filename in os.listdir(output_dir):
            file_path = os.path.join(output_dir, filename)
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.remove(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)


def main():
    """Main CLI entry point for full CASPER pipeline."""
    parser = argparse.ArgumentParser(
        description="CASPER: Generate, filter, and rank primer pairs for CRISPR and RPA workflows.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  casper --target-fasta target.fasta                    # Full pipeline with generation
  casper --target-fasta target.fasta --input-csv primers.csv  # Use existing primers
  casper --target-fasta target.fasta --output-dir results/    # Custom output directory
        """
    )

    parser.add_argument(
        "--target-fasta",
        required=True,
        help="Path to the target FASTA file."
    )

    parser.add_argument(
        "--input-csv",
        help="Path to an existing primer CSV file. If not provided, primers will be generated."
    )

    parser.add_argument(
        "--output-dir",
        default="output/",
        help="Output directory for results (default: output/)"
    )

    parser.add_argument(
        "--config",
        help="Path to configuration file (default: config.ini)"
    )

    parser.add_argument(
        "--num-sets",
        type=int,
        help="Number of primer sets to output in final ranking"
    )

    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)
    if args.num_sets:
        config["NUM_SETS"] = args.num_sets

    # Setup output directory
    ensure_output_dir(args.output_dir)

    try:
        run_full_pipeline(
            target_fasta=args.target_fasta,
            input_csv=args.input_csv,
            output_dir=args.output_dir,
            config=config
        )
        print(f"Pipeline completed successfully! Results saved to {args.output_dir}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def run_full_pipeline(target_fasta: str, input_csv: Optional[str], output_dir: str, config: dict):
    """Run the complete CASPER pipeline."""
    print("Starting CASPER pipeline...")
    
    # Step 1: Process target sequence
    print("1. Processing target sequence...")
    sequence_data = SequenceData(target_fasta)
    sequence_data.preprocess()
    
    # Step 2: Generate or use existing primers
    if input_csv is None:
        print("2. Generating primer pairs...")
        primer_generator = PairGenerator(sequence_data)
        primer_generator.generate_primers_pairs(
            sequence_data.sequence,
            [config["MIN_PRIMER_LENGTH"], config["MAX_PRIMER_LENGTH"]],
            [config["MIN_AMPLICON_LENGTH"], config["MAX_AMPLICON_LENGTH"]],
            crrnalen=[config["MIN_CRRNA_LENGTH"], config["MAX_CRRNA_LENGTH"]]
        )
        pairs_file = os.path.join(output_dir, "pairs.csv")
        primer_generator.to_csv(pairs_file)
        print(f"Generated primer pairs saved to {pairs_file}")
    else:
        print("2. Using provided primer pairs...")
        pairs_file = input_csv

    # Step 3: Filter primers
    print("3. Filtering primer pairs...")
    primer_filter = PrimerFilter(pairs_file)
    filtered = primer_filter.run([config["MIN_GC_CONTENT"], config["MAX_GC_CONTENT"]])
    filtered_file = os.path.join(output_dir, "filtered_sequences.csv")
    filtered.to_csv(filtered_file, index=False)
    print(f"Filtered sequences saved to {filtered_file}")

    # Step 4: Calculate features
    print("4. Calculating features...")
    primer_features = FeatureCalculator(filtered_file)
    primer_features.compute_all_features()
    features_file = os.path.join(output_dir, "output_with_features.csv")
    primer_features.to_csv(features_file)
    print(f"Features calculated and saved to {features_file}")
    
    # Step 5: Rank primers
    print("5. Ranking primer pairs...")
    ranking = Ranker(features_file)
    ranking.rank()
    ranked_file = os.path.join(output_dir, "ranked.csv")
    ranking.to_csv(ranked_file, config["NUM_SETS"])
    print(f"Ranked results saved to {ranked_file}")


def generate_command():
    """CLI command for primer generation only."""
    parser = argparse.ArgumentParser(
        description="Generate primer pairs from target sequence."
    )
    
    parser.add_argument("--target-fasta", required=True, help="Target FASTA file")
    parser.add_argument("--output", default="pairs.csv", help="Output CSV file")
    parser.add_argument("--min-primer-length", type=int, default=18, help="Minimum primer length")
    parser.add_argument("--max-primer-length", type=int, default=25, help="Maximum primer length")
    parser.add_argument("--min-amplicon-length", type=int, default=70, help="Minimum amplicon length")
    parser.add_argument("--max-amplicon-length", type=int, default=200, help="Maximum amplicon length")
    parser.add_argument("--min-crrna-length", type=int, default=17, help="Minimum crRNA length")
    parser.add_argument("--max-crrna-length", type=int, default=24, help="Maximum crRNA length")
    
    args = parser.parse_args()
    
    try:
        sequence_data = SequenceData(args.target_fasta)
        sequence_data.preprocess()
        
        primer_generator = PairGenerator(sequence_data)
        primer_generator.generate_primers_pairs(
            sequence_data.sequence,
            [args.min_primer_length, args.max_primer_length],
            [args.min_amplicon_length, args.max_amplicon_length],
            crrnalen=[args.min_crrna_length, args.max_crrna_length]
        )
        primer_generator.to_csv(args.output)
        print(f"Primer pairs generated and saved to {args.output}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def filter_command():
    """CLI command for primer filtering only."""
    parser = argparse.ArgumentParser(
        description="Filter primer pairs based on GC content and other criteria."
    )
    
    parser.add_argument("--input", required=True, help="Input CSV file with primer pairs")
    parser.add_argument("--output", default="filtered_sequences.csv", help="Output CSV file")
    parser.add_argument("--min-gc", type=int, default=30, help="Minimum GC content")
    parser.add_argument("--max-gc", type=int, default=70, help="Maximum GC content")
    
    args = parser.parse_args()
    
    try:
        primer_filter = PrimerFilter(args.input)
        filtered = primer_filter.run([args.min_gc, args.max_gc])
        filtered.to_csv(args.output, index=False)
        print(f"Filtered sequences saved to {args.output}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def features_command():
    """CLI command for feature calculation only."""
    parser = argparse.ArgumentParser(
        description="Calculate features for primer pairs."
    )
    
    parser.add_argument("--input", required=True, help="Input CSV file with primer pairs")
    parser.add_argument("--output", default="output_with_features.csv", help="Output CSV file")
    parser.add_argument("--features", nargs="*", help="Specific features to calculate (default: all)")
    
    args = parser.parse_args()
    
    try:
        feature_calc = FeatureCalculator(args.input)
        
        if args.features:
            # Calculate specific features
            for feature in args.features:
                if hasattr(feature_calc, f"compute_{feature}"):
                    getattr(feature_calc, f"compute_{feature}")()
                else:
                    print(f"Warning: Unknown feature '{feature}'", file=sys.stderr)
        else:
            # Calculate all features
            feature_calc.compute_all_features()
        
        feature_calc.to_csv(args.output)
        print(f"Features calculated and saved to {args.output}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def rank_command():
    """CLI command for primer ranking only."""
    parser = argparse.ArgumentParser(
        description="Rank primer pairs based on calculated features."
    )
    
    parser.add_argument("--input", required=True, help="Input CSV file with features")
    parser.add_argument("--output", default="ranked.csv", help="Output CSV file")
    parser.add_argument("--num-sets", type=int, default=10, help="Number of top sets to output")
    
    args = parser.parse_args()
    
    try:
        ranker = Ranker(args.input)
        ranker.rank()
        ranker.to_csv(args.output, args.num_sets)
        print(f"Ranked results saved to {args.output}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def predict_command():
    """CLI command for predicting primer performance."""
    parser = argparse.ArgumentParser(
        description="Predict primer pair performance and provide recommendations."
    )
    
    parser.add_argument("--input", required=True, help="Input CSV file with features")
    parser.add_argument("--output", help="Output file for predictions (default: print to stdout)")
    parser.add_argument("--threshold", type=float, default=0.5, help="Score threshold for recommendations")
    
    args = parser.parse_args()
    
    try:
        ranker = Ranker(args.input)
        ranker.rank()
        
        # Get top predictions
        df = ranker.df
        top_primers = df.head(10)
        
        predictions = []
        for _, row in top_primers.iterrows():
            score = row.get('composite_score', 0)
            prediction = {
                'primer_id': row.get('primer_id', 'unknown'),
                'score': score,
                'recommendation': 'Good' if score >= args.threshold else 'Poor',
                'forward_primer': row.get('fp', ''),
                'reverse_primer': row.get('rp', ''),
                'crrna': row.get('crrna', '')
            }
            predictions.append(prediction)
        
        if args.output:
            import json
            with open(args.output, 'w') as f:
                json.dump(predictions, f, indent=2)
            print(f"Predictions saved to {args.output}")
        else:
            import json
            print(json.dumps(predictions, indent=2))
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()