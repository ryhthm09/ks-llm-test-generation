#!/bin/bash

# Check if the C program file name is passed as an argument
if [ -z "$1" ]; then
    echo "No C program file name provided."
    exit 1
fi

c_program="$1"

# Construct the test cases folder name based on the user input
test_cases_folder="${c_program%.c}_testcases"

# Change to the specified test cases directory (assuming the script is run from PICTcases)
cd "$test_cases_folder" || { echo "Directory $test_cases_folder not found in TestCases."; exit 1; }

# Compile the C file with coverage flags
gcc --coverage "$c_program" -c
gcc --coverage "${c_program%.c}.o" 

# Count the number of test files and cache test files
num_tests=$(ls test*.txt 2>/dev/null | wc -l)
num_cache_tests=$(ls cachetest*.txt 2>/dev/null | wc -l)

# Check if any test files were found
if [ $num_tests -eq 0 ] && [ $num_cache_tests -eq 0 ]; then
    echo "No test files found in the directory."
    exit 1
fi

# Loop to execute the program based on the number of test files
for m in $(seq 1 $num_tests)
do
    echo "Running test case $m"
    
    # Construct the test file name
    test_file="test$m.txt"

    # Run the compiled program with input from test$m.txt
    if [ -f "$test_file" ]; then
        ./a.out < "$test_file"
    else
        echo "Test file $test_file not found."
    fi
done

# Loop to execute the program based on the number of cache test files
for m in $(seq 1 $num_cache_tests)
do
    echo "Running cache test case $m"
    
    # Construct the cache test file name
    cache_test_file="cachetest$m.txt"

    # Run the compiled program with input from cachetest$m.txt
    if [ -f "$cache_test_file" ]; then
        ./a.out < "$cache_test_file"
    else
        echo "Cache test file $cache_test_file not found."
    fi
done

# Generate the gcov report for the user-specified C program
gcov -abcfu "$c_program" 

# Process the gcov output to clean up unnecessary lines
sed '/\#\#\#\#\#/d' "${c_program}.gcov" > temp1.txt
sed '/-:/d' temp1.txt > temp2.txt

echo "Coverage and test executions complete."

