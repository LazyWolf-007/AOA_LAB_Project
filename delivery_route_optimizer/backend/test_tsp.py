import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__)))

from algorithm_wrapper import AlgorithmWrapper
import numpy as np

def test_tsp_functionality():
    """Test TSP functionality"""
    print("Testing TSP functionality...")
    
    # Initialize wrapper
    wrapper = AlgorithmWrapper('../c_algorithms/algorithms.dll')
    
    # Test 1: Full TSP
    print("\n1. Testing Full TSP...")
    distance_matrix = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0]
    ]
    
    result = wrapper.run_full_tsp(distance_matrix, 4)
    print(f"   TSP Result: {result}")
    assert result['cost'] == 80.0, f"Expected cost 80.0, got {result['cost']}"
    assert len(result['path']) == 4, f"Expected path length 4, got {len(result['path'])}"
    print("   ✓ Full TSP test passed")
    
    # Test 2: TSP per driver
    print("\n2. Testing TSP per driver...")
    driver_points_list = [
        [0, 1, 2],  # Driver 1 subset
        [0, 3]      # Driver 2 subset (including depot)
    ]
    
    results = wrapper.run_tsp_per_driver(distance_matrix, driver_points_list)
    print(f"   TSP per driver results: {results}")
    assert len(results) == 2, f"Expected 2 driver results, got {len(results)}"
    assert 'route' in results[0], "Missing 'route' in driver 1 result"
    assert 'distance' in results[0], "Missing 'distance' in driver 1 result"
    print("   ✓ TSP per driver test passed")
    
    print("\n✓ All TSP tests passed!")

if __name__ == "__main__":
    test_tsp_functionality()