import sqlite3
import json
from datetime import datetime
from pathlib import Path

class Database:
    def __init__(self, db_path='data/delivery_routes.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with required tables"""
        # Ensure data directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create delivery_points table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS delivery_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create distance_matrix table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS distance_matrix (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                point1_id INTEGER NOT NULL,
                point2_id INTEGER NOT NULL,
                distance REAL NOT NULL,
                FOREIGN KEY (point1_id) REFERENCES delivery_points (id),
                FOREIGN KEY (point2_id) REFERENCES delivery_points (id),
                UNIQUE(point1_id, point2_id)
            )
        ''')
        
        # Create algorithm_results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS algorithm_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                algorithm_name TEXT NOT NULL,
                num_drivers INTEGER NOT NULL,
                total_distance REAL NOT NULL,
                execution_time REAL NOT NULL,
                routes_json TEXT NOT NULL,
                fairness_score REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_points(self, points):
        """Insert delivery points into database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Clear existing points
        cursor.execute('DELETE FROM delivery_points')
        cursor.execute('DELETE FROM distance_matrix')
        
        # Insert new points
        for point in points:
            cursor.execute('''
                INSERT INTO delivery_points (name, latitude, longitude)
                VALUES (?, ?, ?)
            ''', (point['name'], point['lat'], point['lng']))
        
        conn.commit()
        conn.close()
        return True
    
    def get_points(self):
        """Retrieve all delivery points"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, name, latitude, longitude FROM delivery_points ORDER BY id')
        points = []
        for row in cursor.fetchall():
            points.append({
                'id': row[0],
                'name': row[1],
                'lat': row[2],
                'lng': row[3]
            })
        
        conn.close()
        return points
    
    def calculate_distance_matrix(self):
        """Calculate and store distance matrix using Euclidean distance"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all points
        cursor.execute('SELECT id, latitude, longitude FROM delivery_points ORDER BY id')
        points = cursor.fetchall()
        
        # Calculate distances
        for i, (id1, lat1, lng1) in enumerate(points):
            for j, (id2, lat2, lng2) in enumerate(points):
                if i <= j:  # Only store upper triangle
                    # Calculate Euclidean distance
                    import math
                    distance = math.sqrt((lat2 - lat1)**2 + (lng2 - lng1)**2)
                    
                    cursor.execute('''
                        INSERT OR REPLACE INTO distance_matrix (point1_id, point2_id, distance)
                        VALUES (?, ?, ?)
                    ''', (id1, id2, distance))
        
        conn.commit()
        conn.close()
        return True
    
    def get_distance_matrix(self):
        """Retrieve distance matrix as 2D array with robust ID-index mapping"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Fetch ordered point IDs to build a contiguous index mapping
        cursor.execute('SELECT id FROM delivery_points ORDER BY id')
        point_ids = [row[0] for row in cursor.fetchall()]
        num_points = len(point_ids)
        id_to_index = {pid: idx for idx, pid in enumerate(point_ids)}
        
        # Initialize matrix
        matrix = [[0.0 for _ in range(num_points)] for _ in range(num_points)]
        
        # Fill matrix using mapping (handles non-contiguous/autoincrement gaps safely)
        cursor.execute('SELECT point1_id, point2_id, distance FROM distance_matrix')
        for point1_id, point2_id, distance in cursor.fetchall():
            if point1_id in id_to_index and point2_id in id_to_index:
                i = id_to_index[point1_id]
                j = id_to_index[point2_id]
                matrix[i][j] = distance
                matrix[j][i] = distance
        
        conn.close()
        return matrix
    
    def save_result(self, algorithm_name, result, num_drivers):
        """Save algorithm result to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calculate fairness score
        fairness_score = self.calculate_fairness_score(result)
        
        cursor.execute('''
            INSERT INTO algorithm_results 
            (algorithm_name, num_drivers, total_distance, execution_time, routes_json, fairness_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            algorithm_name,
            num_drivers,
            result['total_distance'],
            result['execution_time'],
            json.dumps(result['routes']),
            fairness_score
        ))
        
        conn.commit()
        conn.close()
        return True
    
    def get_all_results(self):
        """Retrieve all algorithm results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT algorithm_name, num_drivers, total_distance, execution_time, 
                   routes_json, fairness_score, timestamp
            FROM algorithm_results 
            ORDER BY timestamp DESC
        ''')
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'algorithm_name': row[0],
                'num_drivers': row[1],
                'total_distance': row[2],
                'execution_time': row[3],
                'routes': json.loads(row[4]),
                'fairness_score': row[5],
                'timestamp': row[6]
            })
        
        conn.close()
        return results
    
    def calculate_fairness_score(self, result):
        """Calculate fairness score (1 - std_dev / mean)"""
        routes = result['routes']
        if len(routes) <= 1:
            return 1.0
        
        distances = [route['total_distance'] for route in routes]
        mean = sum(distances) / len(distances)
        
        if mean == 0:
            return 1.0
        
        variance = sum((d - mean) ** 2 for d in distances) / len(distances)
        std_dev = variance ** 0.5
        
        return max(0.0, 1.0 - (std_dev / mean))
    
    def calculate_fairness_score_from_routes(self, driver_routes):
        """Calculate fairness score from driver routes (1 - std_dev / mean)"""
        if len(driver_routes) <= 1:
            return 1.0
        
        distances = [route['distance'] for route in driver_routes]
        mean = sum(distances) / len(distances)
        
        if mean == 0:
            return 1.0
        
        variance = sum((d - mean) ** 2 for d in distances) / len(distances)
        std_dev = variance ** 0.5
        
        return max(0.0, 1.0 - (std_dev / mean))
