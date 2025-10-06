"""
High-level API for CASPER package.

This module provides convenient functions and classes for users to integrate
CASPER functionality into their Python code.
"""

import os
import tempfile
from typing import Optional, List, Dict, Tuple, Union
import pandas as pd

from casper.utils.target_input_handler import SequenceData
from casper.set_generation.base_set_generator import PairGenerator
from casper.set_generation.base_filters import PrimerFilter
from casper.set_generation.complex_features import FeatureCalculator
from casper.ranking.ranker import Ranker


class CASPER:
    """
    High-level CASPER interface for primer design and ranking.
    
    This class provides a simple interface to the full CASPER pipeline
    and individual components.
    
    Examples:
        >>> casper = CASPER()
        >>> results = casper.design_primers("ATCGATCGATCG...")
        >>> print(results.head())
        
        >>> # Or use individual steps
        >>> casper = CASPER()
        >>> pairs = casper.generate("ATCGATCGATCG...")
        >>> filtered = casper.filter(pairs)
        >>> ranked = casper.rank(filtered)
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize CASPER with optional configuration.
        
        Args:
            config: Dictionary of configuration parameters
        """
        self.config = config or self._default_config()
        
    @staticmethod
    def _standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardize column names to ensure compatibility across the pipeline.
        
        The different components expect different column names:
        - PairGenerator outputs: forward_primer, backward_primer, amplicon, crrna
        - FeatureCalculator expects: forward_primer, backward_primer, amplicon, crrna  
        - For user convenience, we also map: fp->forward_primer, rp->backward_primer
        """
        # Handle None input
        if df is None:
            return pd.DataFrame(columns=['forward_primer', 'backward_primer', 'amplicon', 'crrna'])
        
        df = df.copy()
        
        # Map convenience names to standard names
        column_mapping = {
            'fp': 'forward_primer',
            'rp': 'backward_primer',
        }
        
        for old_name, new_name in column_mapping.items():
            if old_name in df.columns and new_name not in df.columns:
                df[new_name] = df[old_name]
        
        # Also add convenience columns for users
        if 'forward_primer' in df.columns and 'fp' not in df.columns:
            df['fp'] = df['forward_primer']
        if 'backward_primer' in df.columns and 'rp' not in df.columns:
            df['rp'] = df['backward_primer']
            
        return df
            
    def _default_config(self) -> Dict:
        """Get default configuration parameters."""
        return {
            "MIN_PRIMER_LENGTH": 18,
            "MAX_PRIMER_LENGTH": 25,
            "MIN_AMPLICON_LENGTH": 70,
            "MAX_AMPLICON_LENGTH": 200,
            "MIN_CRRNA_LENGTH": 17,
            "MAX_CRRNA_LENGTH": 24,
            "MIN_GC_CONTENT": 30,
            "MAX_GC_CONTENT": 70,
            "NUM_SETS": 10
        }
        """Get default configuration parameters."""
        return {
            "MIN_PRIMER_LENGTH": 18,
            "MAX_PRIMER_LENGTH": 25,
            "MIN_AMPLICON_LENGTH": 70,
            "MAX_AMPLICON_LENGTH": 200,
            "MIN_CRRNA_LENGTH": 17,
            "MAX_CRRNA_LENGTH": 24,
            "MIN_GC_CONTENT": 30,
            "MAX_GC_CONTENT": 70,
            "NUM_SETS": 10
        }
    
    def design_primers(self, 
                      sequence: str, 
                      sequence_name: Optional[str] = None,
                      num_results: int = 10) -> pd.DataFrame:
        """
        Complete primer design pipeline: generate -> filter -> features -> rank.
        
        Args:
            sequence: Target DNA sequence
            sequence_name: Optional name for the sequence
            num_results: Number of top results to return
            
        Returns:
            DataFrame with ranked primer pairs and their features
            
        Example:
            >>> casper = CASPER()
            >>> results = casper.design_primers("ATCGATCGATCG" * 20)
            >>> print(f"Top primer: {results.iloc[0]['fp']}")
        """
        # Generate primers
        pairs_df = self.generate(sequence, sequence_name)
        
        # Check if any primers were generated
        if len(pairs_df) == 0:
            print("⚠️ No primer pairs could be generated. This may be because:")
            print("   - Sequence is too short")
            print("   - No suitable PAM sites (TTTA, TTTC, TTTG, TTTT) found")
            print("   - Primer length requirements too strict")
            return pairs_df  # Return empty DataFrame
        
        print(f"✅ Generated {len(pairs_df)} primer pairs")
        
        # Filter primers
        filtered_df = self.filter(pairs_df)
        
        # Check if any primers passed filtering
        if len(filtered_df) == 0:
            print("⚠️ No primer pairs passed filtering. Try relaxing GC content requirements.")
            return filtered_df  # Return empty DataFrame
        
        print(f"✅ {len(filtered_df)} primer pairs passed filtering")
        
        # Calculate features
        features_df = self.calculate_features(filtered_df)
        print(f"✅ Calculated features for {len(features_df)} primer pairs")
        
        # Rank primers
        ranked_df = self.rank(features_df, num_results)
        print(f"✅ Ranked top {len(ranked_df)} primer pairs")
        
        return ranked_df
    
    def generate(self, 
                sequence: str, 
                sequence_name: Optional[str] = None) -> pd.DataFrame:
        """
        Generate primer pairs from a target sequence.
        
        Args:
            sequence: Target DNA sequence
            sequence_name: Optional name for the sequence
            
        Returns:
            DataFrame with generated primer pairs
            
        Example:
            >>> casper = CASPER()
            >>> pairs = casper.generate("ATCGATCGATCG" * 20)
            >>> print(f"Generated {len(pairs)} primer pairs")
        """
        # Create temporary FASTA file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.fasta', delete=False) as f:
            name = sequence_name or "target_sequence"
            f.write(f">{name}\n{sequence}\n")
            fasta_path = f.name
        
        try:
            # Process sequence
            seq_data = SequenceData(fasta_path)
            seq_data.preprocess()
            
            # Generate primer pairs
            generator = PairGenerator(seq_data)
            generator.generate_primers_pairs(
                seq_data.sequence,
                [self.config["MIN_PRIMER_LENGTH"], self.config["MAX_PRIMER_LENGTH"]],
                [self.config["MIN_AMPLICON_LENGTH"], self.config["MAX_AMPLICON_LENGTH"]],
                crrnalen=[self.config["MIN_CRRNA_LENGTH"], self.config["MAX_CRRNA_LENGTH"]]
            )
            
            # Convert Pair objects to DataFrame
            if not generator.primersPairs:
                # Return empty DataFrame with expected columns
                empty_df = pd.DataFrame(columns=['forward_primer', 'backward_primer', 'amplicon', 'crrna'])
                return self._standardize_column_names(empty_df)
            
            data = []
            for pair in generator.primersPairs:
                data.append({
                    'forward_primer': pair.fp,
                    'backward_primer': pair.bp,  # Note: bp in Pair class is the reverse primer
                    'amplicon': pair.amp,
                    'crrna': pair.crRNA
                })
            
            df = pd.DataFrame(data)
            return self._standardize_column_names(df)
            
        finally:
            # Clean up temporary file
            if os.path.exists(fasta_path):
                os.unlink(fasta_path)
    
    def filter(self, primers_df: pd.DataFrame) -> pd.DataFrame:
        """
        Filter primer pairs based on criteria.
        
        Args:
            primers_df: DataFrame with primer pairs
            
        Returns:
            Filtered DataFrame
            
        Example:
            >>> filtered = casper.filter(primer_pairs)
        """
        # Handle empty input
        if primers_df is None or len(primers_df) == 0:
            empty_df = pd.DataFrame(columns=['forward_primer', 'backward_primer', 'amplicon', 'crrna'])
            return self._standardize_column_names(empty_df)
        
        # Ensure standard column names
        primers_df = self._standardize_column_names(primers_df)
        
        # Create temporary CSV file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            primers_df.to_csv(f.name, index=False)
            csv_path = f.name
        
        try:
            # Apply filters
            primer_filter = PrimerFilter(csv_path)
            filtered_df = primer_filter.run([
                self.config["MIN_GC_CONTENT"], 
                self.config["MAX_GC_CONTENT"]
            ])
            
            return self._standardize_column_names(filtered_df)
            
        finally:
            # Clean up temporary file
            if os.path.exists(csv_path):
                os.unlink(csv_path)
    
    def calculate_features(self, primers_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate features for primer pairs.
        
        Args:
            primers_df: DataFrame with primer pairs
            
        Returns:
            DataFrame with calculated features
            
        Example:
            >>> features = casper.calculate_features(filtered_pairs)
        """
        # Handle empty input
        if primers_df is None or len(primers_df) == 0:
            empty_df = pd.DataFrame(columns=['forward_primer', 'backward_primer', 'amplicon', 'crrna'])
            return self._standardize_column_names(empty_df)
        
        # Ensure standard column names
        primers_df = self._standardize_column_names(primers_df)
        
        # Create temporary CSV file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            primers_df.to_csv(f.name, index=False)
            csv_path = f.name
        
        try:
            # Calculate features
            feature_calc = FeatureCalculator(csv_path)
            feature_calc.compute_all_features()
            
            return self._standardize_column_names(feature_calc.df)
            
        finally:
            # Clean up temporary file
            if os.path.exists(csv_path):
                os.unlink(csv_path)
    
    def rank(self, 
            features_df: pd.DataFrame, 
            num_results: Optional[int] = None) -> pd.DataFrame:
        """
        Rank primer pairs based on features.
        
        Args:
            features_df: DataFrame with calculated features
            num_results: Number of top results to return
            
        Returns:
            Ranked DataFrame
            
        Example:
            >>> ranked = casper.rank(features_df, num_results=5)
        """
        num_results = num_results or self.config["NUM_SETS"]
        
        # Handle empty input
        if features_df is None or len(features_df) == 0:
            empty_df = pd.DataFrame(columns=['forward_primer', 'backward_primer', 'amplicon', 'crrna'])
            return self._standardize_column_names(empty_df)
        
        # Ensure standard column names
        features_df = self._standardize_column_names(features_df)
        
        # Create temporary CSV file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            features_df.to_csv(f.name, index=False)
            csv_path = f.name
        
        try:
            # Rank primers
            ranker = Ranker(csv_path)
            ranker.rank()
            
            # Return top results
            result_df = ranker.df.head(num_results)
            return self._standardize_column_names(result_df)
            
        finally:
            # Clean up temporary file
            if os.path.exists(csv_path):
                os.unlink(csv_path)


# Convenience functions for quick usage
def generate_primers(sequence: str, 
                    config: Optional[Dict] = None,
                    sequence_name: Optional[str] = None) -> pd.DataFrame:
    """
    Quick function to generate primer pairs.
    
    Args:
        sequence: Target DNA sequence
        config: Optional configuration dictionary
        sequence_name: Optional sequence name
        
    Returns:
        DataFrame with primer pairs
        
    Example:
        >>> import casper
        >>> pairs = casper.generate_primers("ATCGATCGATCG" * 20)
    """
    casper_instance = CASPER(config)
    return casper_instance.generate(sequence, sequence_name)


def design_primers(sequence: str, 
                  config: Optional[Dict] = None,
                  sequence_name: Optional[str] = None,
                  num_results: int = 10) -> pd.DataFrame:
    """
    Quick function for complete primer design.
    
    Args:
        sequence: Target DNA sequence
        config: Optional configuration dictionary
        sequence_name: Optional sequence name
        num_results: Number of top results to return
        
    Returns:
        DataFrame with ranked primer pairs
        
    Example:
        >>> import casper
        >>> results = casper.design_primers("ATCGATCGATCG" * 20)
        >>> print(f"Best primer: {results.iloc[0]['fp']}")
    """
    casper_instance = CASPER(config)
    return casper_instance.design_primers(sequence, sequence_name, num_results)


def filter_primers(primers_df: pd.DataFrame, 
                  config: Optional[Dict] = None) -> pd.DataFrame:
    """
    Quick function to filter primer pairs.
    
    Args:
        primers_df: DataFrame with primer pairs
        config: Optional configuration dictionary
        
    Returns:
        Filtered DataFrame
        
    Example:
        >>> import casper
        >>> filtered = casper.filter_primers(primer_pairs)
    """
    casper_instance = CASPER(config)
    return casper_instance.filter(primers_df)


def calculate_features(primers_df: pd.DataFrame) -> pd.DataFrame:
    """
    Quick function to calculate primer features.
    
    Args:
        primers_df: DataFrame with primer pairs
        
    Returns:
        DataFrame with features
        
    Example:
        >>> import casper
        >>> features = casper.calculate_features(primer_pairs)
    """
    casper_instance = CASPER()
    return casper_instance.calculate_features(primers_df)


def rank_primers(features_df: pd.DataFrame, 
                num_results: int = 10) -> pd.DataFrame:
    """
    Quick function to rank primer pairs.
    
    Args:
        features_df: DataFrame with features
        num_results: Number of top results
        
    Returns:
        Ranked DataFrame
        
    Example:
        >>> import casper
        >>> ranked = casper.rank_primers(features_df, num_results=5)
    """
    casper_instance = CASPER()
    return casper_instance.rank(features_df, num_results)