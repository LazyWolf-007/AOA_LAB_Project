#ifndef TSP_H
#define TSP_H

#include "algorithms.h"

// Function declarations
TSPResult tsp_dp(double dist[MAX_POINTS][MAX_POINTS], int n, int start_point);

#endif // TSP_H