#ifndef ALGORITHMS_H
#define ALGORITHMS_H

// Export functions for shared library
#ifdef _WIN32
    #define EXPORT __declspec(dllexport)
#else
    #define EXPORT
#endif

#define MAX_POINTS 15

typedef struct {
    int driver_id;
    int* assigned_points;
    int num_points;
    double total_distance;
} DriverRoute;

typedef struct {
    DriverRoute* routes;
    int num_drivers;
    double total_distance;
    double execution_time;
} AlgorithmResult;

typedef struct {
    int path[MAX_POINTS];  // Optimal path indices (0-based)
    int n;                 // Number of points
    double cost;           // Total distance
} TSPResult;

// Function signatures
EXPORT AlgorithmResult* greedy_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids);
EXPORT AlgorithmResult* dp_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids);
EXPORT AlgorithmResult* branch_bound_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids);
EXPORT void free_result(AlgorithmResult* result);

// TSP function
EXPORT TSPResult tsp_dp(double dist[MAX_POINTS][MAX_POINTS], int n, int start_point);

// Helper functions
double calculate_distance(int point1, int point2, double* distance_matrix, int num_points);
int find_nearest_unassigned(int current_point, int* assigned, int num_points, double* distance_matrix);
double calculate_fairness_score(AlgorithmResult* result);

#endif // ALGORITHMS_H
