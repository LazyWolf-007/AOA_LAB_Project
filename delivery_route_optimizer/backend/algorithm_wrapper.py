import ctypes
import numpy as np
from pathlib import Path
import os

class AlgorithmWrapper:
    def __init__(self, lib_path=None):
        if lib_path is None:
            # Try to find the library in different locations
            possible_paths = [
                'c_algorithms/algorithms.dll',  # Windows
                'c_algorithms/algorithms.so',   # Linux/macOS
                '../c_algorithms/algorithms.dll',
                '../c_algorithms/algorithms.so'
            ]
            
            lib_path = None
            for path in possible_paths:
                if os.path.exists(path):
                    lib_path = path
                    break
            
            if lib_path is None:
                raise FileNotFoundError("Could not find algorithms library. Please compile the C code first.")
        
        self.lib = ctypes.CDLL(lib_path)
        self._setup_function_signatures()
    
    def _setup_function_signatures(self):
        """Setup function signatures for ctypes"""
        
        # Define DriverRoute structure
        class DriverRoute(ctypes.Structure):
            _fields_ = [
                ("driver_id", ctypes.c_int),
                ("assigned_points", ctypes.POINTER(ctypes.c_int)),
                ("num_points", ctypes.c_int),
                ("total_distance", ctypes.c_double)
            ]
        
        # Define AlgorithmResult structure
        class AlgorithmResult(ctypes.Structure):
            _fields_ = [
                ("routes", ctypes.POINTER(DriverRoute)),
                ("num_drivers", ctypes.c_int),
                ("total_distance", ctypes.c_double),
                ("execution_time", ctypes.c_double)
            ]
        
        self.DriverRoute = DriverRoute
        self.AlgorithmResult = AlgorithmResult
        
        # Setup greedy algorithm
        self.lib.greedy_algorithm.argtypes = [
            ctypes.c_int,  # num_points
            ctypes.POINTER(ctypes.c_double),  # distance_matrix
            ctypes.c_int,  # num_drivers
            ctypes.POINTER(ctypes.c_int)  # point_ids
        ]
        self.lib.greedy_algorithm.restype = ctypes.POINTER(AlgorithmResult)
        
        # Setup DP algorithm
        self.lib.dp_algorithm.argtypes = [
            ctypes.c_int,  # num_points
            ctypes.POINTER(ctypes.c_double),  # distance_matrix
            ctypes.c_int,  # num_drivers
            ctypes.POINTER(ctypes.c_int)  # point_ids
        ]
        self.lib.dp_algorithm.restype = ctypes.POINTER(AlgorithmResult)
        
        # Setup branch and bound algorithm
        self.lib.branch_bound_algorithm.argtypes = [
            ctypes.c_int,  # num_points
            ctypes.POINTER(ctypes.c_double),  # distance_matrix
            ctypes.c_int,  # num_drivers
            ctypes.POINTER(ctypes.c_int)  # point_ids
        ]
        self.lib.branch_bound_algorithm.restype = ctypes.POINTER(AlgorithmResult)
        
        # Setup TSP function
        class TSPResult(ctypes.Structure):
            _fields_ = [
                ("path", ctypes.c_int * 15),  # MAX_POINTS = 15
                ("n", ctypes.c_int),
                ("cost", ctypes.c_double)
            ]
        
        self.TSPResult = TSPResult
        
        self.lib.tsp_dp.argtypes = [
            ctypes.POINTER(ctypes.c_double * (15 * 15)),  # dist[MAX_POINTS][MAX_POINTS]
            ctypes.c_int,  # n
            ctypes.c_int   # start_point
        ]
        self.lib.tsp_dp.restype = TSPResult
        
        # Setup free_result function
        self.lib.free_result.argtypes = [ctypes.POINTER(AlgorithmResult)]
        self.lib.free_result.restype = None
    
    def _convert_result_to_python(self, c_result):
        """Convert C AlgorithmResult to Python dictionary"""
        if not c_result:
            return None
        
        result = c_result.contents
        routes = []
        
        for i in range(result.num_drivers):
            route = result.routes[i]
            assigned_points = []
            
            for j in range(route.num_points):
                assigned_points.append(route.assigned_points[j])
            
            routes.append({
                'driver_id': route.driver_id,
                'assigned_points': assigned_points,
                'num_points': route.num_points,
                'total_distance': route.total_distance
            })
        
        return {
            'routes': routes,
            'num_drivers': result.num_drivers,
            'total_distance': result.total_distance,
            'execution_time': result.execution_time
        }
    
    def run_greedy(self, distance_matrix, num_drivers, point_ids):
        """Run greedy algorithm"""
        num_points = len(distance_matrix)
        
        # Convert Python data to C types
        c_distance_matrix = (ctypes.c_double * (num_points * num_points))()
        for i in range(num_points):
            for j in range(num_points):
                c_distance_matrix[i * num_points + j] = distance_matrix[i][j]
        
        c_point_ids = (ctypes.c_int * num_points)()
        for i in range(num_points):
            c_point_ids[i] = point_ids[i]
        
        # Call C function
        c_result = self.lib.greedy_algorithm(
            ctypes.c_int(num_points),
            c_distance_matrix,
            ctypes.c_int(num_drivers),
            c_point_ids
        )
        
        # Convert result to Python
        result = self._convert_result_to_python(c_result)
        
        # Free C memory
        self.lib.free_result(c_result)
        
        return result
    
    def run_dp(self, distance_matrix, num_drivers, point_ids):
        """Run dynamic programming algorithm"""
        num_points = len(distance_matrix)
        
        # Convert Python data to C types
        c_distance_matrix = (ctypes.c_double * (num_points * num_points))()
        for i in range(num_points):
            for j in range(num_points):
                c_distance_matrix[i * num_points + j] = distance_matrix[i][j]
        
        c_point_ids = (ctypes.c_int * num_points)()
        for i in range(num_points):
            c_point_ids[i] = point_ids[i]
        
        # Call C function
        c_result = self.lib.dp_algorithm(
            ctypes.c_int(num_points),
            c_distance_matrix,
            ctypes.c_int(num_drivers),
            c_point_ids
        )
        
        # Convert result to Python
        result = self._convert_result_to_python(c_result)
        
        # Free C memory
        self.lib.free_result(c_result)
        
        return result
    
    def run_branch_bound(self, distance_matrix, num_drivers, point_ids):
        """Run branch and bound algorithm"""
        num_points = len(distance_matrix)
        
        # Convert Python data to C types
        c_distance_matrix = (ctypes.c_double * (num_points * num_points))()
        for i in range(num_points):
            for j in range(num_points):
                c_distance_matrix[i * num_points + j] = distance_matrix[i][j]
        
        c_point_ids = (ctypes.c_int * num_points)()
        for i in range(num_points):
            c_point_ids[i] = point_ids[i]
        
        # Call C function
        c_result = self.lib.branch_bound_algorithm(
            ctypes.c_int(num_points),
            c_distance_matrix,
            ctypes.c_int(num_drivers),
            c_point_ids
        )
        
        # Convert result to Python
        result = self._convert_result_to_python(c_result)
        
        # Free C memory
        self.lib.free_result(c_result)
        
        return result
    
    def run_full_tsp(self, distance_matrix, num_points):
        """Single driver: TSP on ALL points"""
        if num_points > 15:
            raise ValueError("TSP can only handle up to 15 points")
        
        # Convert to 2D array format for C
        c_distance_matrix = (ctypes.c_double * (15 * 15))()
        for i in range(num_points):
            for j in range(num_points):
                c_distance_matrix[i * 15 + j] = distance_matrix[i][j] if i < len(distance_matrix) and j < len(distance_matrix[i]) else 0.0
        
        # Call C function
        c_result = self.lib.tsp_dp(
            ctypes.byref(c_distance_matrix),
            ctypes.c_int(num_points),
            ctypes.c_int(0)  # Start from point 0 (depot)
        )
        
        # Convert result to Python
        path = []
        for i in range(c_result.n):
            path.append(c_result.path[i])
        
        return {
            'path': path,
            'n': c_result.n,
            'cost': c_result.cost
        }
    
    def run_tsp_per_driver(self, distance_matrix, driver_points_list):
        """Multi driver: TSP on each driver's subset"""
        results = []
        
        for driver_id, point_indices in enumerate(driver_points_list):
            # Extract submatrix for this driver's points
            subset_size = len(point_indices)
            if subset_size == 0:
                continue
            
            if subset_size > 15:
                raise ValueError(f"TSP can only handle up to 15 points, got {subset_size}")
            
            # Create submatrix
            submatrix = [[0.0 for _ in range(subset_size)] for _ in range(subset_size)]
            for i in range(subset_size):
                for j in range(subset_size):
                    orig_i = point_indices[i]
                    orig_j = point_indices[j]
                    submatrix[i][j] = distance_matrix[orig_i][orig_j]
            
            # Convert to C format
            c_distance_matrix = (ctypes.c_double * (15 * 15))()
            for i in range(subset_size):
                for j in range(subset_size):
                    c_distance_matrix[i * 15 + j] = submatrix[i][j]
            
            # Call C function (start from point 0 in subset, which is depot)
            c_result = self.lib.tsp_dp(
                ctypes.byref(c_distance_matrix),
                ctypes.c_int(subset_size),
                ctypes.c_int(0)  # Start from first point (depot)
            )
            
            # Convert result to Python
            path = []
            for i in range(c_result.n):
                # Map back to original point indices
                path.append(point_indices[c_result.path[i]])
            
            results.append({
                'route': path,
                'distance': c_result.cost
            })
        
        return results
