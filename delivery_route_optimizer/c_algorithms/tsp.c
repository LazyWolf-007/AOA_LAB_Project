#include "tsp.h"
#include <stdio.h>
#include <stdlib.h>
#include <float.h>
#include <math.h>

// TSP using Held-Karp Dynamic Programming algorithm
// Time complexity: O(n^2 * 2^n)
// Space complexity: O(n * 2^n)
TSPResult tsp_dp(double dist[MAX_POINTS][MAX_POINTS], int n, int start_point) {
    TSPResult result = {0};
    
    // Handle edge cases
    if (n <= 0 || n > MAX_POINTS || start_point < 0 || start_point >= n) {
        result.cost = DBL_MAX;
        return result;
    }
    
    if (n == 1) {
        result.path[0] = start_point;
        result.n = 1;
        result.cost = 0.0;
        return result;
    }
    
    if (n == 2) {
        result.path[0] = start_point;
        result.path[1] = (start_point == 0) ? 1 : 0;
        result.n = 2;
        result.cost = dist[start_point][result.path[1]];
        return result;
    }
    
    // For n > 2, use Held-Karp algorithm
    int N = 1 << n;  // 2^n
    double **dp = (double**)malloc(N * sizeof(double*));
    int **parent = (int**)malloc(N * sizeof(int*));
    
    for (int i = 0; i < N; i++) {
        dp[i] = (double*)malloc(n * sizeof(double));
        parent[i] = (int*)malloc(n * sizeof(int));
        for (int j = 0; j < n; j++) {
            dp[i][j] = DBL_MAX;
            parent[i][j] = -1;
        }
    }
    
    // Base case: starting from start_point
    dp[1 << start_point][start_point] = 0;
    
    // Fill DP table
    for (int mask = 0; mask < N; mask++) {
        for (int u = 0; u < n; u++) {
            // Check if u is in the current subset (mask)
            if ((mask & (1 << u)) == 0) continue;
            
            // Try to extend the path by adding a new vertex v
            for (int v = 0; v < n; v++) {
                // Skip if v is already in the path
                if (mask & (1 << v)) continue;
                
                int new_mask = mask | (1 << v);
                double new_cost = dp[mask][u] + dist[u][v];
                
                if (new_cost < dp[new_mask][v]) {
                    dp[new_mask][v] = new_cost;
                    parent[new_mask][v] = u;
                }
            }
        }
    }
    
    // Find minimum cost to return to start_point
    int full_mask = (1 << n) - 1;
    result.cost = DBL_MAX;
    int last_vertex = -1;
    
    for (int i = 0; i < n; i++) {
        if (i == start_point) continue;
        double cost = dp[full_mask][i] + dist[i][start_point];
        if (cost < result.cost) {
            result.cost = cost;
            last_vertex = i;
        }
    }
    
    // Reconstruct path
    if (last_vertex != -1) {
        int mask = full_mask;
        int pos = n - 1;
        
        while (pos >= 0) {
            result.path[pos] = last_vertex;
            int prev = parent[mask][last_vertex];
            mask ^= (1 << last_vertex);
            last_vertex = prev;
            pos--;
        }
        
        result.n = n;
    } else {
        result.cost = DBL_MAX;
        // Fallback: create a simple path
        for (int i = 0; i < n; i++) {
            result.path[i] = i;
        }
        result.n = n;
    }
    
    // Free memory
    for (int i = 0; i < N; i++) {
        free(dp[i]);
        free(parent[i]);
    }
    free(dp);
    free(parent);
    
    return result;
}