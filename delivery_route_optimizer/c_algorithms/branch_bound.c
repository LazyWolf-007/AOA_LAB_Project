#include "algorithms.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <limits.h>


// Branch and bound state structure
typedef struct {
    int* assignment;  // Current assignment of points to drivers
    int* used;        // Which points have been assigned
    int current_point; // Next point to assign
    double current_cost; // Current total cost
    double lower_bound;   // Lower bound for this branch
} BBState;

// Global variables for branch and bound
static double best_cost = INFINITY;
static int* best_assignment = NULL;
static int bb_num_points, bb_num_drivers;
static double* bb_distance_matrix;
static int* bb_point_ids;

// Calculate lower bound for current state
double calculate_lower_bound(BBState* state) {
    double bound = state->current_cost;
    
    // Add minimum possible cost for remaining unassigned points
    for (int i = state->current_point; i < bb_num_points; i++) {
        if (!state->used[i]) {
            double min_cost = INFINITY;
            for (int j = 0; j < bb_num_drivers; j++) {
                // Calculate cost of assigning point i to driver j
                double cost = 0.0;
                for (int k = 0; k < bb_num_points; k++) {
                    if (state->assignment[k] == j) {
                        cost += calculate_distance(i, k, bb_distance_matrix, bb_num_points);
                    }
                }
                if (cost < min_cost) min_cost = cost;
            }
            bound += min_cost;
        }
    }
    
    return bound;
}

// Recursive branch and bound function
void branch_and_bound_recursive(BBState* state) {
    // If all points assigned, check if this is better
    if (state->current_point >= bb_num_points) {
        if (state->current_cost < best_cost) {
            best_cost = state->current_cost;
            memcpy(best_assignment, state->assignment, bb_num_points * sizeof(int));
        }
        return;
    }
    
    // Calculate lower bound
    state->lower_bound = calculate_lower_bound(state);
    
    // Prune if lower bound is worse than best known solution
    if (state->lower_bound >= best_cost) {
        return;
    }
    
    // Try assigning current point to each driver
    for (int driver = 0; driver < bb_num_drivers; driver++) {
        // Create new state
        BBState new_state;
        new_state.assignment = (int*)malloc(bb_num_points * sizeof(int));
        new_state.used = (int*)malloc(bb_num_points * sizeof(int));
        memcpy(new_state.assignment, state->assignment, bb_num_points * sizeof(int));
        memcpy(new_state.used, state->used, bb_num_points * sizeof(int));
        
        // Assign current point to this driver
        new_state.assignment[state->current_point] = driver;
        new_state.used[state->current_point] = 1;
        new_state.current_point = state->current_point + 1;
        
        // Calculate additional cost
        double additional_cost = 0.0;
        for (int i = 0; i < bb_num_points; i++) {
            if (new_state.assignment[i] == driver && i != state->current_point) {
                additional_cost += calculate_distance(state->current_point, i, bb_distance_matrix, bb_num_points);
            }
        }
        new_state.current_cost = state->current_cost + additional_cost;
        
        // Recursive call
        branch_and_bound_recursive(&new_state);
        
        // Cleanup
        free(new_state.assignment);
        free(new_state.used);
    }
}

AlgorithmResult* branch_bound_algorithm(int num_points, double* distance_matrix, int num_drivers, int* point_ids) {
    clock_t start_time = clock();
    
    // Set global variables
    bb_num_points = num_points;
    bb_num_drivers = num_drivers;
    bb_distance_matrix = distance_matrix;
    bb_point_ids = point_ids;
    best_cost = INFINITY;
    
    // Allocate best assignment
    best_assignment = (int*)malloc(num_points * sizeof(int));
    
    // Initialize root state
    BBState root_state;
    root_state.assignment = (int*)calloc(num_points, sizeof(int));
    root_state.used = (int*)calloc(num_points, sizeof(int));
    root_state.current_point = 0;
    root_state.current_cost = 0.0;
    
    // Start branch and bound
    branch_and_bound_recursive(&root_state);
    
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
    
    // Build result routes from best assignment
    for (int i = 0; i < num_points; i++) {
        int driver_idx = best_assignment[i];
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
    free(root_state.assignment);
    free(root_state.used);
    free(best_assignment);
    
    return result;
}

