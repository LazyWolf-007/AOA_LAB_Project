#include "algorithms.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <math.h>

// Helper function to find nearest unassigned point
int find_nearest_unassigned(int current_point, int* assigned, int num_points, double* distance_matrix) {
    int nearest = -1;
    double min_distance = INFINITY;
    
    for (int i = 0; i < num_points; i++) {
        if (!assigned[i]) {
            double dist = calculate_distance(current_point, i, distance_matrix, num_points);
            if (dist < min_distance) {
                min_distance = dist;
                nearest = i;
            }
        }
    }
    return nearest;
}

AlgorithmResult* greedy_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids) {
    clock_t start_time = clock();
    
    // Allocate result structure
    AlgorithmResult* result = (AlgorithmResult*)malloc(sizeof(AlgorithmResult));
    result->num_drivers = num_drivers;
    result->routes = (DriverRoute*)malloc(num_drivers * sizeof(DriverRoute));
    result->total_distance = 0.0;
    
    // Initialize routes
    for (int i = 0; i < num_drivers; i++) {
        result->routes[i].driver_id = i + 1;
        result->routes[i].assigned_points = (int*)malloc(num_points * sizeof(int));
        result->routes[i].num_points = 0;
        result->routes[i].total_distance = 0.0;
    }
    
    // Track assigned points
    int* assigned = (int*)calloc(num_points, sizeof(int));
    int current_driver = 0;
    int total_assigned = 0;
    
    // Start from point 0 (depot)
    int current_point = 0;
    assigned[0] = 1;
    result->routes[current_driver].assigned_points[result->routes[current_driver].num_points++] = point_ids[0];
    
    // Assign remaining points using greedy approach
    while (total_assigned < num_points - 1) {
        int nearest = find_nearest_unassigned(current_point, assigned, num_points, distance_matrix);
        
        if (nearest == -1) break;
        
        // Assign to current driver
        assigned[nearest] = 1;
        result->routes[current_driver].assigned_points[result->routes[current_driver].num_points++] = point_ids[nearest];
        
        // Add distance to current driver's total
        double dist = calculate_distance(current_point, nearest, distance_matrix, num_points);
        result->routes[current_driver].total_distance += dist;
        
        // Switch to next driver for load balancing
        current_driver = (current_driver + 1) % num_drivers;
        current_point = nearest;
        total_assigned++;
    }
    
    // Calculate total distance
    for (int i = 0; i < num_drivers; i++) {
        result->total_distance += result->routes[i].total_distance;
    }
    
    // Calculate execution time
    clock_t end_time = clock();
    result->execution_time = ((double)(end_time - start_time)) / CLOCKS_PER_SEC * 1000.0; // Convert to milliseconds
    
    free(assigned);
    return result;
}

