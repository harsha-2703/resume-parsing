import json

file_path = "resume_dataset/Entity Recognition in Resumes.json"

try:
    with open(file_path, encoding="utf-8") as fj:
        content = fj.read()
        # Try to parse the content manually
        objects = []
        while content:
            try:
                obj, idx = json.JSONDecoder().raw_decode(content)
                objects.append(obj)
                content = content[idx:].lstrip()  # Continue from the remaining data
            except json.JSONDecodeError as e:
                print(f"Error decoding JSON: {e}")
                break
    
except FileNotFoundError:
    print(f"Error: The file at {file_path} was not found.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")


resume_data = []

for obj in objects:
    resume_data.append(obj['content'])

print(len(resume_data))
print(resume_data[0])