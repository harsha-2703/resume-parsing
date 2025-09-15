from ollama import chat
import fitz

def responseFromLLM(prompt):
    response = chat(model="deepseek-r1:1.5b",messages=[
        {
            "role":"user",
            "content":prompt
        }
    ])
    return response.message.content

def extractLinksImages(file_path):
  pdf = fitz.open(file_path)
  img_count = 0
  links = []
  for i in range(len(pdf)):
    page = pdf[i]
    print("Page number",i+1)

    # extracting links
    if pdf.has_links():
      for i in page.get_links():
        if i["uri"] not in links:
          links.append(i["uri"])
    
    # extracting images
    for img in page.get_images():
      img_count += 1
      xref = img[0]
      extracted_image = pdf.extract_image(xref)
      image_bytes = extracted_image["image"]
      image_extension = extracted_image["ext"]
      image_name = f"{file_path[:file_path.index('.pdf')]}_image{img_count}.{image_extension}"
      with open(image_name, "wb") as image_file:
        image_file.write(image_bytes)
        print(f"\tExtracted image {img_count}")

  print("Links :",links)


def extractText(file_path):
    pdf = fitz.open(file_path)
    extracted_text = ""
    for i in range(len(pdf)):
        page = pdf[i]
        extracted_text += page.get_text()
    #print(len(extracted_text))
    return extracted_text

# main code
file_path = "unstructured_data/pdf_resume2.pdf"
extractLinksImages(file_path)
print(extractText(file_path))

#query = f"Extract all possible information from the text (e.g., name, contact details, experience, education, skills, certifications, etc.). THIS IS THE GIVEN TEXT : \n" + extractText(file_path)

#print(responseFromLLM(prompt=query))