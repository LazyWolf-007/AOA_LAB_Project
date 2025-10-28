# Delivery Route Optimizer

A hybrid delivery route optimization system combining C algorithms with a Python Flask web application. The system compares three algorithms - Dynamic Programming, Branch & Bound, and Greedy - for assigning delivery routes to multiple drivers.

## Features

- **Four Optimization Modes**: Greedy, Dynamic Programming, Branch & Bound, and TSP (Held-Karp)
- **Two Operating Modes**: Single Driver (Pure TSP) and Multi Driver (Assignment + TSP per driver)
- **Real-time Comparison**: Side-by-side performance metrics
- **Interactive Web Interface**: Modern, responsive UI
- **C-Python Integration**: High-performance C algorithms with Python web backend
- **SQLite Database**: Persistent storage for points and results
- **Fairness Scoring**: Load balancing metrics

## Tech Stack

- **Algorithms**: C (compiled to shared library)
- **Backend**: Python Flask
- **Database**: SQLite3
- **Frontend**: HTML, CSS, JavaScript
- **C-Python Integration**: ctypes (FFI)

## Project Structure

```
delivery_route_optimizer/
├── c_algorithms/
│   ├── algorithms.h          # Header declarations
│   ├── dp.c                  # Dynamic Programming implementation
│   ├── branch_bound.c        # Branch & Bound implementation
│   ├── greedy.c              # Greedy algorithm implementation
│   ├── Makefile              # Build script for shared library
│   └── README.md             # C compilation instructions
├── backend/
│   ├── app.py                # Flask application & API routes
│   ├── database.py           # SQLite helper functions
│   ├── algorithm_wrapper.py  # ctypes wrapper for C functions
│   └── config.py             # Configuration settings
├── templates/
│   └── index.html            # Main UI template
├── static/
│   ├── css/
│   │   └── style.css         # Styling
│   ├── js/
│   │   └── script.js         # API calls & dynamic updates
│   └── images/
├── data/
│   └── delivery_routes.db    # SQLite database
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

## Installation & Setup

### Prerequisites

- Python 3.8+ with pip
- GCC compiler (MinGW on Windows, gcc on Linux/macOS)

### Quick Start (Automated Setup)

**Windows:**
```cmd
run.bat
```

**Linux/macOS:**
```bash
chmod +x run.sh
./run.sh
```

### Manual Setup

#### Step 1: Compile C Algorithms

**Windows:**
```cmd
cd c_algorithms
gcc -fPIC -Wall -O2 -c utils.c -o utils.o
gcc -fPIC -Wall -O2 -c greedy.c -o greedy.o
gcc -fPIC -Wall -O2 -c dp.c -o dp.o
gcc -fPIC -Wall -O2 -c branch_bound.c -o branch_bound.o
gcc -shared -o algorithms.dll utils.o greedy.o dp.o branch_bound.o
```

**Linux/macOS:**
```bash
cd c_algorithms
make
```

This creates:
- `algorithms.dll` (Windows)
- `algorithms.so` (Linux/macOS)

#### Step 2: Test C Algorithms

```bash
gcc -o test_algorithms test.c -L. -lalgorithms
./test_algorithms
```

#### Step 3: Install Python Dependencies

```bash
pip install Flask Flask-CORS numpy
```

#### Step 4: Run the Application

```bash
cd backend
python app.py
```

The application will be available at `http://localhost:5000`

## Usage

### 1. Configure Delivery Points

- Enter the number of drivers
- Add delivery points with names and coordinates
- Click "Generate Distance Matrix" to calculate distances

### 2. Run Algorithms

- **Run Greedy**: Fastest execution, good for quick results
- **Run DP**: Balanced approach with better optimization
- **Run Branch & Bound**: Optimal solution, slower execution
- **Compare All**: Run all three algorithms and compare results

### 3. View Results

- Individual algorithm results show:
  - Total distance
  - Execution time
  - Fairness score
  - Driver assignments

- Comparison view highlights:
  - Best distance optimization
  - Fastest execution
  - Most fair distribution

## Algorithm Details

### Greedy Algorithm
- **Approach**: Nearest neighbor with round-robin driver assignment
- **Time Complexity**: O(n²)
- **Space Complexity**: O(n)
- **Best For**: Quick solutions, large datasets

### Dynamic Programming
- **Approach**: Balanced partition problem
- **Time Complexity**: O(n²k) where k is number of drivers
- **Space Complexity**: O(nk)
- **Best For**: Medium-sized problems, balanced solutions

### Branch & Bound
- **Approach**: State-space search with pruning
- **Time Complexity**: O(n!) worst case, much better with pruning
- **Space Complexity**: O(n)
- **Best For**: Small to medium problems, optimal solutions

### TSP (Held-Karp)
- **Approach**: Dynamic programming for exact TSP solution
- **Time Complexity**: O(n²2ⁿ)
- **Space Complexity**: O(n2ⁿ)
- **Best For**: Small problems (n ≤ 15) requiring optimal route
- **Modes**: Single driver (pure TSP) or Multi driver (TSP per driver subset)

## API Endpoints

- `GET /` - Main application page
- `POST /api/points` - Add delivery points
- `GET /api/points` - Retrieve all points
- `POST /api/run/greedy` - Execute greedy algorithm
- `POST /api/run/dp` - Execute DP algorithm
- `POST /api/run/bb` - Execute Branch & Bound
- `POST /api/run/all` - Run all three and compare
- `POST /api/run/tsp` - Run TSP mode (single or multi driver)
- `GET /api/results` - Get historical results

## Performance Metrics

- **Total Distance**: Sum of all driver route distances
- **Execution Time**: Algorithm runtime in milliseconds
- **Fairness Score**: Load balancing metric (1 - std_dev/mean)
- **Load Balance**: Ratio of max to min driver distance

## Testing

### C Algorithm Testing

```bash
cd c_algorithms
make test
```

### TSP Testing

The TSP implementation uses the Held-Karp algorithm with O(n²2ⁿ) time complexity, suitable for up to 15 points.

### Python Integration Testing

```bash
cd backend
python -c "from algorithm_wrapper import AlgorithmWrapper; print('Integration test passed')"
```

### End-to-End Testing

1. Start the Flask application
2. Open browser to `http://localhost:5000`
3. Load sample data
4. Run "Compare All" algorithms
5. Verify results display correctly

## Troubleshooting

### Common Issues

1. **Library not found**: Ensure C algorithms are compiled first
2. **Database errors**: Check SQLite file permissions
3. **Memory issues**: Reduce number of points for Branch & Bound
4. **Slow performance**: Use Greedy algorithm for large datasets

### Debug Mode

Set environment variable for detailed logging:
```bash
export FLASK_DEBUG=True
python app.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Future Enhancements

- [ ] Map visualization with route display
- [ ] CSV import/export functionality
- [ ] Real-time distance calculation using APIs
- [ ] Multi-objective optimization
- [ ] Genetic algorithm implementation
- [ ] Docker containerization
- [ ] Performance benchmarking tools
