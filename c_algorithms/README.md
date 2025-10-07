# C Algorithms for Delivery Route Optimization

This directory contains the C implementations of three algorithms for delivery route optimization:

## Algorithms

1. **Greedy Algorithm** (`greedy.c`)
   - Uses nearest neighbor approach
   - Fastest execution time
   - May not find optimal solution

2. **Dynamic Programming** (`dp.c`)
   - Treats problem as balanced partition
   - Good balance between speed and optimality
   - Uses 2D DP table approach

3. **Branch & Bound** (`branch_bound.c`)
   - Explores solution space with pruning
   - Finds optimal solution
   - Slower but most accurate

## Compilation

### Windows (MinGW/MSYS2)
```bash
make
```

### Linux/macOS
```bash
make
```

This will create:
- `algorithms.dll` (Windows)
- `algorithms.so` (Linux/macOS)

## Testing

Create a test file `test.c` to verify the algorithms work correctly:

```c
#include "algorithms.h"
#include <stdio.h>

int main() {
    // Test data
    int num_points = 5;
    int num_drivers = 2;
    int point_ids[] = {1, 2, 3, 4, 5};
    double distance_matrix[] = {
        0, 10, 15, 20, 25,
        10, 0, 12, 18, 22,
        15, 12, 0, 8, 14,
        20, 18, 8, 0, 6,
        25, 22, 14, 6, 0
    };
    
    // Test greedy algorithm
    AlgorithmResult* result = greedy_algorithm(num_points, distance_matrix, num_drivers, point_ids);
    printf("Greedy - Total Distance: %.2f, Time: %.2f ms\n", 
           result->total_distance, result->execution_time);
    free_result(result);
    
    return 0;
}
```

Then compile and run:
```bash
make test
```

## Data Structures

### DriverRoute
```c
typedef struct {
    int driver_id;
    int* assigned_points;
    int num_points;
    double total_distance;
} DriverRoute;
```

### AlgorithmResult
```c
typedef struct {
    DriverRoute* routes;
    int num_drivers;
    double total_distance;
    double execution_time;
} AlgorithmResult;
```

## Function Signatures

- `AlgorithmResult* greedy_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids)`
- `AlgorithmResult* dp_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids)`
- `AlgorithmResult* branch_bound_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids)`
- `void free_result(AlgorithmResult* result)`

## Memory Management

Always call `free_result()` after using any algorithm result to prevent memory leaks.
