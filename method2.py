import fitz
import os 
from paddleocr import PaddleOCR
from PIL import Image
import numpy as np
from ollama import chat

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

file_path = "unstructured_data/pdf_resume2.pdf"

# OCR
ocr = PaddleOCR(use_angle_cls=False, lang='en', rec=True)

# extracting text from pdf
def extractTextFromPDF(images_folder_path):
  extracted_texts = []
  for image_file in sorted(os.listdir(images_folder_path)):
      if image_file.endswith('.png'):
          img = Image.open(os.path.join(images_folder_path, image_file))
          img = np.asarray(img)
          result = ocr.ocr(img, cls=False)
          
          page_text = []
          for output in result:
              for item in output:
                  text = item[1][0]
                  if text:
                      page_text.append(text)
          
          extracted_texts.append("\n".join(page_text))
  
  return ''.join(extracted_texts)

# extracting text from images
def extractTextFromImage(image_path):
  img = Image.open(image_path)
  img = np.asarray(img)
  result = ocr.ocr(img, cls=False)

  extracted_text = []
  for output in result:
      for item in output:
          text = item[1][0]
          if text:
              extracted_text.append(text)

  return "\n".join(extracted_text)

def validatingSelection(file_path):
  pdf = fitz.open(file_path)
  selectable = True
  for i in range(len(pdf)):
    page = pdf[i]
    page_text = page.get_text()
    if page_text == "":
      selectable = False

  return selectable

if file_path.endswith(".pdf"):
  count = 0
  doc = fitz.open(file_path)
  dpi = 300
  zoom = dpi/72
  magnify = fitz.Matrix(zoom, zoom)

  # converting each page to image
  for page in doc:
    count += 1
    pix = page.get_pixmap(matrix=magnify)
    pix.save(f"{file_path[:file_path.index('.pdf')]}_page{count}.png")

  images_folder_path = "unstructured_data/"

  extractLinksImages(file_path)
  text_results = extractTextFromPDF(images_folder_path)
  print(text_results)

elif file_path.endswith(".png") or file_path.endswith(".jpg"):
  text_results = extractTextFromImage(file_path)
  print(text_results)
  print("\n")
   

text_results = ""


extractionFormat = '''Summary (2-4 sentences)

Personal Information
	Candidate name
		First Name:
		Middle Name:
		Last Name:
	Date of Birth:
	Headshot:
	Nationality:
	Gender:
	
Contact and location
	Primary email:
	Secondary email:
	Phone number:
	LinkedIn Profile:
	Github:
	Website:
	Portfolio:
	Location:

Skills
	Techical skills:
	Soft skills:
	Analytical & Research skills:
	Project Management skills:
	
Education and certifications
	Degree/Certification name:
	Level : Bachelors/Masters/PhD/Certification
	Institution:
	Location:
	Year of Completion:
	Grade
		Score:
		Unit: Percentage/GPA/Grade
		
Work Experience (for each job role)
	Job title:
	Organization:
	Location:
	Dates: Start Date - End Date (or Present) (Month,Year)
	Job Type: Full time/part time/intern/contract
	Job Description:
	Tools & Technologies used:
	Key Responsibilities & Achievements: 
	Total years of experience:

Projects (for each project)
	Title:
	Description: (2-3 lines about the project)
	Role: (Individual/Team Lead/Contributor)
	Technologies used:
	Outcome: (Results, impact, achievements)
	Link: (Github, website, research paper etc)

Achievements
	Awards & Honors:
	Patents:
	Publications:
	Contributions: (Open-source contributions, speaking engagements, community involvement)
	
Hackathons
	Project name:
	Key skills:
	Outcome:

Online Courses
	Course name:
	Course Certificate (if any):
	Issued by:

Hobbies & Interests
	Hobbies:
	Interests:

Languages Known
	Proficiency Level: (Elementary/Limited working/Professional Working/Full Professional/Native)
	Certificate (if any):

Others (if any field is left out):
'''

if text_results:
  query = f"Extract all possible information from the text in the given format if any of the field is not specified, mention it as NONE:\n{extractionFormat}\nTHIS IS THE GIVEN TEXT : \n" + text_results

  print(responseFromLLM(prompt=query))