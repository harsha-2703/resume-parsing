import fitz
import os 
from paddleocr import PaddleOCR
from PIL import Image
import numpy as np
from ollama import chat
from docx2pdf import convert

# file path for unstructured data
file_path = "unstructured_data/pdf_resume1.pdf"
#file_path = "unstructured_data/word_resume1.docx"
#file_path = "unstructured_data/image_resume1.jpg"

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
    extracted_images = []
    for img in page.get_images():
      img_count += 1
      xref = img[0]
      extracted_image = pdf.extract_image(xref)
      image_bytes = extracted_image["image"]
      image_extension = extracted_image["ext"]
      image_name = f"{file_path[:file_path.index('.pdf')]}_image{img_count}.{image_extension}"
      extracted_images.append(image_name)
      with open(image_name, "wb") as image_file:
        image_file.write(image_bytes)
        print(f"\tExtracted image {img_count}")

  return extracted_images,links

# extracting text from pdf
def extractTextFromPDF(images_folder_path):
  ocr = None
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
  ocr = PaddleOCR(use_angle_cls=False, lang='en', rec=True)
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

# checking whether the pdf is having selectable text or not
def validateSelectText(file_path):
  pdf = fitz.open(file_path)
  selectable = True
  for i in range(len(pdf)):
    page = pdf[i]
    page_text = page.get_text()
    if page_text == "":
      selectable = False
  return selectable

def validatePDF(file_path):
  # if text is selectable
  if validateSelectText(file_path):
    pdf = fitz.open(file_path)
    extracted_images_list,extracted_links_list = extractLinksImages(file_path)
    page_text = ""
    for i in range(len(pdf)):
        page = pdf[i]
        page_text += page.get_text()
    return page_text
    
  # if text is non-selectable  
  else:
    extracted_images_list,extracted_links_list = extractLinksImages(file_path)
    page_text = ""
    for image_path in extracted_images_list:
      page_text += extractTextFromImage(image_path)
    return page_text

# extracting text from docx
def extractTextFromDOCX(file_path):    
  word_path = "unstructured_data/pdf_" + file_path[file_path.index("/")+1:file_path.index(".docx")] + ".pdf"
  convert(file_path,word_path)
  return validatePDF(word_path)

# main code
if file_path.endswith(".pdf"):
  text_results = validatePDF(file_path)
  print(text_results)

elif file_path.endswith(".docx"):
  text_results = extractTextFromDOCX(file_path)
  print(text_results)
  
elif file_path.endswith(".png") or file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
   text_results = extractTextFromImage(file_path)
   print(text_results)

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
  #query = f"Extract all possible information from the text in the given format if any of the field is not specified, mention it as NONE:\n{extractionFormat}\nTHIS IS THE GIVEN TEXT : \n" + text_results

  #query = "Extract only the skills from the given text. Provide a comma-separated list without additional explanations. This is the given text :\n" + text_results

  #query = "extract only the name from the given text and GIVE ME ONLY THE FULL NAME AS OUTPUT I DON'T NEED ADDITIONAL TEXT. This is the given text :\n" + text_results

  query = "FOR THE EXTRACTED TEXT ADD THIS '==========' BEFORE AND AFTER FOR THESE FIELDS LIKE NAME, SKILLS, EXPERIENCE, EDUCATION, PROJECTS, CERTIFICATIONS, ACHIEVEMENTS, HOBBIES, AWARDS/HONORS ETC AND GIVE ME THE RESULTANT TEXT AFTER THESE CHANGES. THIS IS THE GIVEN TEXT :\n" + text_results 

  print(responseFromLLM(prompt=query))