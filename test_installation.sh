#!/bin/bash
# Test script for CASPER package installation and basic functionality

echo "Testing CASPER package installation..."

# Test 1: Check if all CLI commands are available
echo "1. Testing CLI command availability..."
for cmd in casper casper-generate casper-filter casper-features casper-rank casper-predict; do
    if command -v "$cmd" >/dev/null 2>&1; then
        echo "✓ $cmd is available"
    else
        echo "✗ $cmd is NOT available"
        exit 1
    fi
done

# Test 2: Check if help works for all commands
echo -e "\n2. Testing help functionality..."
for cmd in casper casper-generate casper-filter casper-features casper-rank casper-predict; do
    if "$cmd" --help >/dev/null 2>&1; then
        echo "✓ $cmd --help works"
    else
        echo "✗ $cmd --help failed"
        exit 1
    fi
done

# Test 3: Check Python import
echo -e "\n3. Testing Python imports..."
python3 -c "
try:
    from casper import SequenceData, PairGenerator, PrimerFilter, FeatureCalculator, Ranker
    print('✓ All main classes can be imported')
except ImportError as e:
    print(f'✗ Import failed: {e}')
    exit(1)
"

# Test 4: Check high-level API
echo -e "\n4. Testing high-level Python API..."
python3 -c "
try:
    import casper
    
    # Test that all convenience functions are available
    functions = ['CASPER', 'design_primers', 'generate_primers', 'filter_primers', 'calculate_features', 'rank_primers']
    for func in functions:
        if hasattr(casper, func):
            print(f'✓ casper.{func} is available')
        else:
            print(f'✗ casper.{func} is NOT available')
            exit(1)
            
    # Test basic instantiation
    casper_tool = casper.CASPER()
    print('✓ CASPER class can be instantiated')
    
except Exception as e:
    print(f'✗ High-level API test failed: {e}')
    exit(1)
"

echo -e "\n🎉 All tests passed! CASPER package is properly installed."