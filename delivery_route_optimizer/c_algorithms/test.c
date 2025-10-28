#include "algorithms.h"
#include "tsp.h"
#include <stdio.h>
#include <stdlib.h>
#include <float.h>

int main() {
    printf("Testing C Algorithms Library\n");
    printf("============================\n");
    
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
    
    printf("Testing with %d points and %d drivers\n\n", num_points, num_drivers);
    
    // Test greedy algorithm
    printf("Running Greedy Algorithm...\n");
    AlgorithmResult* greedy_result = greedy_algorithm(num_points, distance_matrix, num_drivers, point_ids);
    if (greedy_result) {
        printf("Greedy - Total Distance: %.2f, Time: %.2f ms\n", 
               greedy_result->total_distance, greedy_result->execution_time);
        printf("Routes:\n");
        for (int i = 0; i < greedy_result->num_drivers; i++) {
            printf("  Driver %d: ", greedy_result->routes[i].driver_id);
            for (int j = 0; j < greedy_result->routes[i].num_points; j++) {
                printf("%d ", greedy_result->routes[i].assigned_points[j]);
            }
            printf("(Distance: %.2f)\n", greedy_result->routes[i].total_distance);
        }
        free_result(greedy_result);
    } else {
        printf("Greedy algorithm failed!\n");
    }
    
    printf("\n");
    
    // Test DP algorithm
    printf("Running Dynamic Programming Algorithm...\n");
    AlgorithmResult* dp_result = dp_algorithm(num_points, distance_matrix, num_drivers, point_ids);
    if (dp_result) {
        printf("DP - Total Distance: %.2f, Time: %.2f ms\n", 
               dp_result->total_distance, dp_result->execution_time);
        printf("Routes:\n");
        for (int i = 0; i < dp_result->num_drivers; i++) {
            printf("  Driver %d: ", dp_result->routes[i].driver_id);
            for (int j = 0; j < dp_result->routes[i].num_points; j++) {
                printf("%d ", dp_result->routes[i].assigned_points[j]);
            }
            printf("(Distance: %.2f)\n", dp_result->routes[i].total_distance);
        }
        free_result(dp_result);
    } else {
        printf("DP algorithm failed!\n");
    }
    
    printf("\n");
    
    // Test Branch & Bound algorithm
    printf("Running Branch & Bound Algorithm...\n");
    AlgorithmResult* bb_result = branch_bound_algorithm(num_points, distance_matrix, num_drivers, point_ids);
    if (bb_result) {
        printf("Branch & Bound - Total Distance: %.2f, Time: %.2f ms\n", 
               bb_result->total_distance, bb_result->execution_time);
        printf("Routes:\n");
        for (int i = 0; i < bb_result->num_drivers; i++) {
            printf("  Driver %d: ", bb_result->routes[i].driver_id);
            for (int j = 0; j < bb_result->routes[i].num_points; j++) {
                printf("%d ", bb_result->routes[i].assigned_points[j]);
            }
            printf("(Distance: %.2f)\n", bb_result->routes[i].total_distance);
        }
        free_result(bb_result);
    } else {
        printf("Branch & Bound algorithm failed!\n");
    }
    
    printf("\nTest completed successfully!\n");
    
    // Test TSP algorithm
    printf("\nRunning TSP Algorithm...\n");
    double tsp_matrix[MAX_POINTS][MAX_POINTS] = {
        {0, 10, 15, 20},
        {10, 0, 35, 25},
        {15, 35, 0, 30},
        {20, 25, 30, 0}
    };
    
    TSPResult tsp_result = tsp_dp(tsp_matrix, 4, 0);
    if (tsp_result.cost < DBL_MAX) {
        printf("TSP - Total Cost: %.2f\n", tsp_result.cost);
        printf("Optimal Path: ");
        for (int i = 0; i < tsp_result.n; i++) {
            printf("%d ", tsp_result.path[i]);
        }
        printf("(returning to 0)\n");
    } else {
        printf("TSP algorithm failed!\n");
    }
    
    return 0;
}
