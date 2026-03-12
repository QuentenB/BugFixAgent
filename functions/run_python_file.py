import os 
import subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target = os.path.abspath(os.path.join(working_dir_abs, file_path))

    if os.path.commonpath([working_dir_abs, target]) != working_dir_abs:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if not target.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file'
    
    command = ["python", target]
    if args is not None:
        command.extend(args)

    try:
        result = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)
        parts = []
        if result.returncode != 0:
            parts.append(f"Process exited with code {result.returncode}")
        if result.stderr == "" and result.stdout == "":
            parts.append("No output produced")
        if result.stdout != "":
            parts.append("STDOUT: " + result.stdout)
        if result.stderr != "":
            parts.append("STDERR: " + result.stderr)
        
        return "\n".join(parts)
    except Exception as e:
        return f"Error: executing Python file: {e}"
    

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="run a python file given the path to the file relative to the working directory, with possible arguments",
    parameters= types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to python file to run, relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="List of arguments",
                items=types.Schema(type=types.Type.STRING),
            )
        },
        required=["file_path"]
    )
)