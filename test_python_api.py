#!/usr/bin/env python3
"""
Quick test of CASPER Python API functionality.
This script demonstrates how users can integrate CASPER into their Python code.
"""

import casper

def test_casper_api():
    """Test the CASPER Python API with a simple example."""
    
    print("🧬 Testing CASPER Python API...")
    
    # Create a test sequence (longer than usual for better results)
    test_sequence = "ATCGATCGATCGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTATCGATCGATCGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTATCGATCGATCGTAGCTACGTAGCTACGTAGCTACGTAGCTACGTAGCTACG"
    
    print(f"📝 Test sequence length: {len(test_sequence)} bp")
    
    try:
        # Test 1: Quick design_primers function
        print("\n1️⃣ Testing quick design_primers function...")
        results = casper.design_primers(
            sequence=test_sequence,
            sequence_name="test_sequence",
            num_results=3
        )
        
        if len(results) > 0:
            print(f"✅ Successfully designed {len(results)} primer pairs!")
            print(f"   Best primer pair:")
            print(f"   Forward:  {results.iloc[0]['fp']}")
            print(f"   Reverse:  {results.iloc[0]['rp']}")
            print(f"   crRNA:    {results.iloc[0]['crrna']}")
            if 'composite_score' in results.columns:
                print(f"   Score:    {results.iloc[0]['composite_score']:.3f}")
        else:
            print("⚠️ No primer pairs found")
            
    except Exception as e:
        print(f"❌ design_primers failed: {e}")
        return False
    
    try:
        # Test 2: Step-by-step with CASPER class
        print("\n2️⃣ Testing step-by-step CASPER class...")
        
        # Custom configuration
        config = {
            "MIN_PRIMER_LENGTH": 18,
            "MAX_PRIMER_LENGTH": 25,
            "NUM_SETS": 2
        }
        
        casper_tool = casper.CASPER(config)
        
        # Generate primers
        pairs = casper_tool.generate(test_sequence, "step_by_step_test")
        print(f"   Generated {len(pairs)} primer pairs")
        
        if len(pairs) > 0:
            # Filter primers
            filtered = casper_tool.filter(pairs)
            print(f"   After filtering: {len(filtered)} primer pairs")
            
            # Calculate features
            features = casper_tool.calculate_features(filtered)
            print(f"   Calculated features for {len(features)} primer pairs")
            
            # Rank primers
            ranked = casper_tool.rank(features, num_results=2)
            print(f"   Top {len(ranked)} ranked primer pairs")
            
            print("✅ Step-by-step pipeline completed successfully!")
        else:
            print("⚠️ No primer pairs generated in step-by-step test")
            
    except Exception as e:
        print(f"❌ Step-by-step test failed: {e}")
        return False
    
    try:
        # Test 3: Individual functions
        print("\n3️⃣ Testing individual convenience functions...")
        
        # Just generate
        pairs = casper.generate_primers(test_sequence)
        print(f"   generate_primers: {len(pairs)} pairs")
        
        if len(pairs) > 0:
            # Just filter
            filtered = casper.filter_primers(pairs)
            print(f"   filter_primers: {len(filtered)} pairs")
            
            # Just calculate features
            features = casper.calculate_features(filtered)
            print(f"   calculate_features: {len(features)} pairs")
            
            # Just rank
            ranked = casper.rank_primers(features, num_results=1)
            print(f"   rank_primers: {len(ranked)} pairs")
            
            print("✅ Individual functions work correctly!")
        else:
            print("⚠️ No primer pairs for individual function tests")
            
    except Exception as e:
        print(f"❌ Individual functions test failed: {e}")
        return False
    
    print("\n🎉 All CASPER API tests passed!")
    return True

def usage_examples():
    """Show usage examples for other developers."""
    
    print("\n" + "="*60)
    print("📚 USAGE EXAMPLES FOR DEVELOPERS")
    print("="*60)
    
    examples = [
        {
            "title": "Basic Usage",
            "code": '''import casper

# Simple primer design
sequence = "ATCGATCGATCG" * 20
results = casper.design_primers(sequence)
print(f"Found {len(results)} primer pairs")
'''
        },
        {
            "title": "Custom Configuration",
            "code": '''import casper

config = {
    "MIN_PRIMER_LENGTH": 20,
    "MAX_PRIMER_LENGTH": 30,
    "NUM_SETS": 5
}

results = casper.design_primers(sequence, config=config)
'''
        },
        {
            "title": "Step-by-Step Control",
            "code": '''import casper

casper_tool = casper.CASPER()
pairs = casper_tool.generate(sequence)
filtered = casper_tool.filter(pairs)
features = casper_tool.calculate_features(filtered)
ranked = casper_tool.rank(features)
'''
        },
        {
            "title": "Working with Results",
            "code": '''# Access primer sequences
for i, row in results.head(3).iterrows():
    print(f"Primer {i+1}:")
    print(f"  Forward: {row['fp']}")
    print(f"  Reverse: {row['rp']}")
    print(f"  crRNA: {row['crrna']}")
'''
        }
    ]
    
    for example in examples:
        print(f"\n📝 {example['title']}:")
        print("```python")
        print(example['code'])
        print("```")
    
    print(f"\n📖 For complete examples, see: PYTHON_API_EXAMPLES.md")

if __name__ == "__main__":
    # Run the tests
    success = test_casper_api()
    
    if success:
        usage_examples()
        
        print("\n" + "="*60)
        print("✅ CASPER is ready for use in Python code!")
        print("   Users can now run: import casper")
        print("   And use: casper.design_primers(sequence)")
        print("="*60)
    else:
        print("\n❌ API tests failed. Please check the installation.")
        exit(1)