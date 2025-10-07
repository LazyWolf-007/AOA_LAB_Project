#include "algorithms.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <limits.h>


// DP algorithm for balanced partition problem
AlgorithmResult* dp_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids) {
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
    
    // Calculate total distance for all points
    double total_dist = 0.0;
    for (int i = 0; i < num_points; i++) {
        for (int j = i + 1; j < num_points; j++) {
            total_dist += calculate_distance(i, j, distance_matrix, num_points);
        }
    }
    
    // Target distance per driver
    double target_per_driver = total_dist / num_drivers;
    
    // DP table: dp[i][j] = minimum imbalance for first i points assigned to j drivers
    double** dp = (double**)malloc((num_points + 1) * sizeof(double*));
    for (int i = 0; i <= num_points; i++) {
        dp[i] = (double*)malloc((num_drivers + 1) * sizeof(double));
        for (int j = 0; j <= num_drivers; j++) {
            dp[i][j] = INFINITY;
        }
    }
    
    // Base case: 0 points assigned to any number of drivers has 0 imbalance
    for (int j = 0; j <= num_drivers; j++) {
        dp[0][j] = 0.0;
    }
    
    // Fill DP table
    for (int i = 1; i <= num_points; i++) {
        for (int j = 1; j <= num_drivers; j++) {
            // Try assigning point i-1 to driver j
            for (int k = 0; k < i; k++) {
                // Calculate distance for points k to i-1
                double segment_dist = 0.0;
                for (int p = k; p < i; p++) {
                    for (int q = k; q < p; q++) {
                        segment_dist += calculate_distance(p, q, distance_matrix, num_points);
                    }
                }
                
                double imbalance = fabs(segment_dist - target_per_driver);
                double total_cost = dp[k][j-1] + imbalance;
                
                if (total_cost < dp[i][j]) {
                    dp[i][j] = total_cost;
                }
            }
        }
    }
    
    // Backtrack to find actual assignment
    int* assignment = (int*)malloc(num_points * sizeof(int));
    int current_point = num_points;
    int current_driver = num_drivers;
    
    while (current_point > 0 && current_driver > 0) {
        int best_k = -1;
        double best_cost = INFINITY;
        
        for (int k = 0; k < current_point; k++) {
            double segment_dist = 0.0;
            for (int p = k; p < current_point; p++) {
                for (int q = k; q < p; q++) {
                    segment_dist += calculate_distance(p, q, distance_matrix, num_points);
                }
            }
            
            double imbalance = fabs(segment_dist - target_per_driver);
            double total_cost = dp[k][current_driver-1] + imbalance;
            
            if (total_cost < best_cost) {
                best_cost = total_cost;
                best_k = k;
            }
        }
        
        // Assign points best_k to current_point-1 to current_driver
        for (int p = best_k; p < current_point; p++) {
            assignment[p] = current_driver - 1;
        }
        
        current_point = best_k;
        current_driver--;
    }
    
    // Build result routes
    for (int i = 0; i < num_points; i++) {
        int driver_idx = assignment[i];
        result->routes[driver_idx].assigned_points[result->routes[driver_idx].num_points++] = point_ids[i];
    }
    
    // Calculate distances for each route
    for (int i = 0; i < num_drivers; i++) {
        if (result->routes[i].num_points > 0) {
            // Calculate total distance for this driver's route
            for (int j = 0; j < result->routes[i].num_points; j++) {
                for (int k = j + 1; k < result->routes[i].num_points; k++) {
                    int p1 = result->routes[i].assigned_points[j];
                    int p2 = result->routes[i].assigned_points[k];
                    // Find indices in original point_ids array
                    int idx1 = -1, idx2 = -1;
                    for (int l = 0; l < num_points; l++) {
                        if (point_ids[l] == p1) idx1 = l;
                        if (point_ids[l] == p2) idx2 = l;
                    }
                    if (idx1 != -1 && idx2 != -1) {
                        result->routes[i].total_distance += calculate_distance(idx1, idx2, distance_matrix, num_points);
                    }
                }
            }
            result->total_distance += result->routes[i].total_distance;
        }
    }
    
    // Calculate execution time
    clock_t end_time = clock();
    result->execution_time = ((double)(end_time - start_time)) / CLOCKS_PER_SEC * 1000.0;
    
    // Cleanup
    for (int i = 0; i <= num_points; i++) {
        free(dp[i]);
    }
    free(dp);
    free(assignment);
    
    return result;
}

