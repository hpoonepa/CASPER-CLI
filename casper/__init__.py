"""
CASPER: A tool to generate, filter, and rank primer pairs for CRISPR and RPA workflows.

This package provides functionality for:
- Primer pair generation from target sequences
- Filtering based on various criteria
- Feature calculation for primer performance prediction
- Ranking and selection of optimal primer pairs
"""

__version__ = "0.1.0"
__author__ = "CASPER Team"
__email__ = "casper@example.com"

# Import main classes for direct access
from casper.utils.target_input_handler import SequenceData
from casper.set_generation.base_set_generator import PairGenerator
from casper.set_generation.base_filters import PrimerFilter
from casper.set_generation.complex_features import FeatureCalculator
from casper.ranking.ranker import Ranker

# Import high-level API
from casper.api import (
    CASPER,
    generate_primers,
    design_primers,
    filter_primers,
    calculate_features,
    rank_primers
)

__all__ = [
    # Core classes
    "SequenceData",
    "PairGenerator", 
    "PrimerFilter",
    "FeatureCalculator",
    "Ranker",
    
    # High-level API
    "CASPER",
    "generate_primers",
    "design_primers", 
    "filter_primers",
    "calculate_features",
    "rank_primers"
]