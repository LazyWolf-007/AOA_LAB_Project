@echo off
echo ========================================
echo Delivery Route Optimizer Setup Script
echo ========================================
echo.

echo Step 1: Compiling C Algorithms...
cd c_algorithms
gcc -fPIC -Wall -O2 -c utils.c -o utils.o
gcc -fPIC -Wall -O2 -c greedy.c -o greedy.o
gcc -fPIC -Wall -O2 -c dp.c -o dp.o
gcc -fPIC -Wall -O2 -c branch_bound.c -o branch_bound.o
gcc -fPIC -Wall -O2 -c tsp.c -o tsp.o
gcc -shared -o algorithms.dll utils.o greedy.o dp.o branch_bound.o tsp.o -lm

if exist algorithms.dll (
    echo ✓ C algorithms compiled successfully
) else (
    echo ✗ Failed to compile C algorithms
    pause
    exit /b 1
)

echo.
echo Step 2: Testing C Algorithms...
gcc -o test_algorithms test.c -L. -lalgorithms
test_algorithms.exe
if %errorlevel% equ 0 (
    echo ✓ C algorithms test passed
) else (
    echo ✗ C algorithms test failed
    pause
    exit /b 1
)

echo.
echo Step 3: Installing Python Dependencies...
cd ..
python -m pip install Flask Flask-CORS numpy
if %errorlevel% equ 0 (
    echo ✓ Python dependencies installed
) else (
    echo ✗ Failed to install Python dependencies
    echo Please install Python and pip first
    pause
    exit /b 1
)

echo.
echo Step 4: Starting Flask Application...
cd backend
echo Starting server at http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py

pause
