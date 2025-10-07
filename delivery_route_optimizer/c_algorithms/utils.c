#include "algorithms.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <math.h>

// Helper function to calculate distance between two points
double calculate_distance(int point1, int point2, double* distance_matrix, int num_points) {
    if (point1 == point2) return 0.0;
    return distance_matrix[point1 * num_points + point2];
}

// Calculate fairness score (1 - std_dev / mean)
double calculate_fairness_score(AlgorithmResult* result) {
    if (result->num_drivers <= 1) return 1.0;
    
    double mean = result->total_distance / result->num_drivers;
    double variance = 0.0;
    
    for (int i = 0; i < result->num_drivers; i++) {
        double diff = result->routes[i].total_distance - mean;
        variance += diff * diff;
    }
    variance /= result->num_drivers;
    double std_dev = sqrt(variance);
    
    if (mean == 0) return 1.0;
    return 1.0 - (std_dev / mean);
}

void free_result(AlgorithmResult* result) {
    if (result == NULL) return;
    
    for (int i = 0; i < result->num_drivers; i++) {
        free(result->routes[i].assigned_points);
    }
    free(result->routes);
    free(result);
}
