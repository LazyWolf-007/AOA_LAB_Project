from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sys
import os
from pathlib import Path

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import Database
from algorithm_wrapper import AlgorithmWrapper

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# Configure Flask to look for templates and static files in the project-level folders
app = Flask(
    __name__,
    template_folder=str(PROJECT_ROOT / 'templates'),
    static_folder=str(PROJECT_ROOT / 'static')
)
CORS(app)

# Initialize components
db = Database()
algorithm_wrapper = AlgorithmWrapper()

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/api/points', methods=['POST'])
def add_points():
    """Add delivery points"""
    try:
        data = request.get_json()
        points = data.get('points', [])
        
        if not points:
            return jsonify({'error': 'No points provided'}), 400
        
        # Insert points into database
        db.insert_points(points)
        
        # Calculate distance matrix
        db.calculate_distance_matrix()
        
        return jsonify({'message': 'Points added successfully', 'count': len(points)})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/points', methods=['GET'])
def get_points():
    """Get all delivery points"""
    try:
        points = db.get_points()
        return jsonify({'points': points})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run/greedy', methods=['POST'])
def run_greedy():
    """Run greedy algorithm"""
    try:
        data = request.get_json()
        num_drivers = data.get('num_drivers', 2)
        
        # Get points and distance matrix
        points = db.get_points()
        if not points:
            return jsonify({'error': 'No points available'}), 400
        
        distance_matrix = db.get_distance_matrix()
        point_ids = [point['id'] for point in points]
        
        # Run algorithm
        import time
        start = time.perf_counter()
        result = algorithm_wrapper.run_greedy(distance_matrix, num_drivers, point_ids)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        
        if result is None:
            return jsonify({'error': 'Algorithm failed to execute'}), 500
        
        # Fallback timing if C reported zero or negative
        if result.get('execution_time', 0) <= 0:
            result['execution_time'] = elapsed_ms

        # Save result
        db.save_result('greedy', result, num_drivers)
        
        # Calculate fairness score
        fairness_score = db.calculate_fairness_score(result)
        result['fairness_score'] = fairness_score
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run/dp', methods=['POST'])
def run_dp():
    """Run dynamic programming algorithm"""
    try:
        data = request.get_json()
        num_drivers = data.get('num_drivers', 2)
        
        # Get points and distance matrix
        points = db.get_points()
        if not points:
            return jsonify({'error': 'No points available'}), 400
        
        distance_matrix = db.get_distance_matrix()
        point_ids = [point['id'] for point in points]
        
        # Run algorithm
        import time
        start = time.perf_counter()
        result = algorithm_wrapper.run_dp(distance_matrix, num_drivers, point_ids)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        
        if result is None:
            return jsonify({'error': 'Algorithm failed to execute'}), 500
        
        if result.get('execution_time', 0) <= 0:
            result['execution_time'] = elapsed_ms

        # Save result
        db.save_result('dp', result, num_drivers)
        
        # Calculate fairness score
        fairness_score = db.calculate_fairness_score(result)
        result['fairness_score'] = fairness_score
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run/bb', methods=['POST'])
def run_branch_bound():
    """Run branch and bound algorithm"""
    try:
        data = request.get_json()
        num_drivers = data.get('num_drivers', 2)
        
        # Get points and distance matrix
        points = db.get_points()
        if not points:
            return jsonify({'error': 'No points available'}), 400
        
        distance_matrix = db.get_distance_matrix()
        point_ids = [point['id'] for point in points]
        
        # Run algorithm
        import time
        start = time.perf_counter()
        result = algorithm_wrapper.run_branch_bound(distance_matrix, num_drivers, point_ids)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        
        if result is None:
            return jsonify({'error': 'Algorithm failed to execute'}), 500
        
        if result.get('execution_time', 0) <= 0:
            result['execution_time'] = elapsed_ms

        # Save result
        db.save_result('branch_bound', result, num_drivers)
        
        # Calculate fairness score
        fairness_score = db.calculate_fairness_score(result)
        result['fairness_score'] = fairness_score
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run/all', methods=['POST'])
def run_all_algorithms():
    """Run all three algorithms and compare results"""
    try:
        data = request.get_json()
        num_drivers = data.get('num_drivers', 2)
        
        # Get points and distance matrix
        points = db.get_points()
        if not points:
            return jsonify({'error': 'No points available'}), 400
        
        distance_matrix = db.get_distance_matrix()
        point_ids = [point['id'] for point in points]
        
        results = {}
        
        # Run all algorithms
        algorithms = [
            ('greedy', algorithm_wrapper.run_greedy),
            ('dp', algorithm_wrapper.run_dp),
            ('branch_bound', algorithm_wrapper.run_branch_bound)
        ]
        
        import time
        for algo_name, algo_func in algorithms:
            try:
                start = time.perf_counter()
                result = algo_func(distance_matrix, num_drivers, point_ids)
                elapsed_ms = (time.perf_counter() - start) * 1000.0
                if result:
                    fairness_score = db.calculate_fairness_score(result)
                    result['fairness_score'] = fairness_score
                    result['algorithm'] = algo_name
                    if result.get('execution_time', 0) <= 0:
                        result['execution_time'] = elapsed_ms
                    results[algo_name] = result
                    db.save_result(algo_name, result, num_drivers)
            except Exception as e:
                results[algo_name] = {'error': str(e)}
        
        return jsonify({
            'results': results,
            'comparison': {
                'best_distance': min(results.values(), key=lambda x: x.get('total_distance', float('inf'))).get('algorithm', 'none'),
                'fastest': min(results.values(), key=lambda x: x.get('execution_time', float('inf'))).get('algorithm', 'none'),
                'fairest': max(results.values(), key=lambda x: x.get('fairness_score', 0)).get('algorithm', 'none')
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/results', methods=['GET'])
def get_results():
    """Get historical results"""
    try:
        results = db.get_all_results()
        return jsonify({'results': results})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
