import google.generativeai as genai
import os
import re
import shutil
import subprocess
import time

start_time = time.perf_counter()  # Track start time for the entire process

# Retrieve the API key from environment variables
api_key = os.environ.get("API_KEY")
if not api_key:
    raise ValueError("API_KEY environment variable not set")

# Configure the Generative AI with the API key
genai.configure(api_key=api_key)

# Directories
program_folder_name = "Programs"
testcase_folder_name = "TestCases"
report_dir = "Report"  # Directory for saving reports
os.makedirs(report_dir, exist_ok=True)  # Create Report directory if it doesn't exist

# Prompt the user to input the C program file name
file_name = input("Enter the C program file name (e.g., complex.c): ")

# Check if the file exists
if not os.path.isfile(os.path.join(program_folder_name, file_name)):
    raise FileNotFoundError(f"The file {file_name} does not exist in the {program_folder_name} directory.")

# Read the content of the C program
with open(os.path.join(program_folder_name, file_name), 'r') as file:
    c_program = file.read()

output_dir = os.path.join(testcase_folder_name, f"{os.path.splitext(file_name)[0]}_testcases")
os.makedirs(output_dir, exist_ok=True)

# Copy the C program file to the output directory
shutil.copy(os.path.join(program_folder_name, file_name), output_dir)

# Define the report file path using the C program name
report_file_path = os.path.join(report_dir, f"{os.path.splitext(file_name)[0]}report.txt")

# Initialize loop variables
k = 0
max_iterations = 10
cache = set()  # Cache as a set of tuples to store unique test cases

# Main loop for generating test cases and checking coverage
while k < max_iterations:
    iteration_start_time = time.perf_counter()  # Capture start time for iteration

    # Construct the prompt for the LLM to generate test cases
    prompt = f"""
    Generate test values for each input variable in the C program, including random values, edge cases, valid inputs and boundary values.
    
    Ouptut format(Sample):
    a: 3,-18,42, ...upto n terms
    b: 84,123000, 582, ...upto n terms
    c: 1257,1836,1458 ...upto n terms
    d:0,1,0,1,0,0,0,...upto n terms
    
    
    Above values are sample and variable name are also sample. Please provide your own set of diverse values.
    The values should be diverse to maximize  branch coverage, as well as line coverage. Please provide the output in desired format without any explanations or comments.
    
    Provide equal number of values for all variables to form a test case.
    Don't provide unnecessary comments and explanations just the output in the above format.
    Here is the C program:
    {c_program}
    
    Previously generated values:
    {cache}
    """

    try:
        # Generate the content using the LLM
        response = genai.GenerativeModel("gemini-1.5-flash").generate_content(prompt)
        
        # Print the response from the API in the desired format
        test_cases = response.text
        print(f"Response for iteration {k+1}:\n{test_cases}")

        # Process the test cases
        lines = test_cases.strip().split('\n')
        
        # Split the lines into lists of values and store them as tuples
        values_matrix = []
        for line in lines:
            if ':' in line:
                values = line.split(':')[1].strip()  # Extract the values
                values_list = values.split(',')  # Split by comma
                values_list = tuple(v.strip() for v in values_list)  # Convert to tuple for cache
                values_matrix.append(values_list)

        # Add new unique test case tuples to the cache
        for test_case_tuple in zip(*values_matrix):
            cache.add(test_case_tuple)

        # Write each unique tuple in the cache to a separate file as 'cachetest{m}.txt'
        for i, test_case in enumerate(cache, start=1):
            cache_file_path = os.path.join(output_dir, f"cachetest{i}.txt")
            with open(cache_file_path, 'w') as f:
                f.write(' '.join(test_case) + '\n')  # Write the test case tuple as space-separated values

        # Step 2 & 3: Run the try.sh file and pass the file_name as input
        os.chdir("TestCases")
        try:
            result = subprocess.run(f"./try.sh {file_name}", shell=True, capture_output=True, text=True, check=True)
            print(f"Executed try.sh with {file_name} as input for iteration {k+1}.")
            os.chdir("..")
            
            # Capture the output from try.sh
            output = result.stdout
            print(f"Output from try.sh for iteration {k+1}:\n", output)

            # Step 4: Extract the file-level line and branch coverage using regex
            file_coverage_pattern = re.search(f"File '{file_name}'\\s+Lines executed:([\\d.]+)% of \\d+", output)
            branch_coverage_pattern = re.search("Branches executed:([\\d.]+)% of \\d+", output)

            if file_coverage_pattern and branch_coverage_pattern:
                # Store the line and branch coverage percentages
                line_coverage = float(file_coverage_pattern.group(1))
                branch_coverage = float(branch_coverage_pattern.group(1))
                print(f"Iteration {k+1} - Line Coverage: {line_coverage}%, Branch Coverage: {branch_coverage}%")

                # Capture the time for this iteration
                iteration_end_time = time.perf_counter()
                iteration_time = iteration_end_time - iteration_start_time  # Time taken for this iteration

                # Calculate the total elapsed time from the start
                total_elapsed_time = iteration_end_time - start_time  # Time elapsed from the start of the program

                # Convert total_elapsed_time into minutes and seconds
                minutes, seconds = divmod(total_elapsed_time, 60)

                # Get the current timestamp for the report entry
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(iteration_end_time))

                # Write the report with timestamp, time taken for the iteration, and total elapsed time
                with open(report_file_path, 'a') as report_file:
                    report_file.write(f"[{timestamp}] Iteration {k+1} - Line Coverage = {line_coverage}%, Branch Coverage = {branch_coverage}% | Time Taken: {iteration_time:.6f} seconds | Elapsed Time: {int(minutes)} minutes {int(seconds)} seconds\n")

                if line_coverage > 90:
                    print("File-level line coverage exceeded 90%. Terminating further iterations.")
                    break
            else:
                print(f"Could not find the line or branch coverage in the output for iteration {k+1}.")
            
        except subprocess.CalledProcessError as e:
            print(f"Error executing try.sh in iteration {k+1}: {e}")

    except Exception as e:
        print(f"Error in iteration {k+1} while generating content: {e}")
    
    # Increment the loop counter
    k += 1

# Print all cached values at the end
print("All cached values:")
for test_case in cache:
    print(' '.join(test_case))

