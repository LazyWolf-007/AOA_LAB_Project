import os
from pathlib import Path

class Config:
    # Database configuration
    DATABASE_PATH = 'data/delivery_routes.db'
    
    # C library configuration
    C_LIBRARY_PATHS = [
        'c_algorithms/algorithms.dll',  # Windows
        'c_algorithms/algorithms.so',   # Linux/macOS
        '../c_algorithms/algorithms.dll',
        '../c_algorithms/algorithms.so'
    ]
    
    # Flask configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Algorithm configuration
    MAX_POINTS = 50
    MAX_DRIVERS = 10
    MIN_POINTS = 2
    MIN_DRIVERS = 1
    
    # Distance calculation
    DISTANCE_SCALE = 100  # Scale factor for distance calculations
    
    @staticmethod
    def get_c_library_path():
        """Find the correct C library path"""
        for path in Config.C_LIBRARY_PATHS:
            if os.path.exists(path):
                return path
        return None
    
    @staticmethod
    def validate_input(num_points, num_drivers):
        """Validate input parameters"""
        if num_points < Config.MIN_POINTS:
            raise ValueError(f"Minimum {Config.MIN_POINTS} points required")
        if num_points > Config.MAX_POINTS:
            raise ValueError(f"Maximum {Config.MAX_POINTS} points allowed")
        if num_drivers < Config.MIN_DRIVERS:
            raise ValueError(f"Minimum {Config.MIN_DRIVERS} driver required")
        if num_drivers > Config.MAX_DRIVERS:
            raise ValueError(f"Maximum {Config.MAX_DRIVERS} drivers allowed")
        if num_drivers >= num_points:
            raise ValueError("Number of drivers must be less than number of points")
