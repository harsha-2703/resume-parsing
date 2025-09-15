# for image resumes which are zoomed out
import cv2
from paddleocr import PaddleOCR
from PIL import Image
import numpy as np

file_path = "unstructured_data/image_resume1.jpg"
img = cv2.imread(file_path)
imgCpy = img.copy()
def getContours(img):
    contours, hierarchy = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cnt in contours:
        peri = cv2.arcLength(cnt, closed=True)
        approx = cv2.approxPolyDP(cnt, 0.02*peri, closed=True)
        if len(approx) == 4:
            x,y,w,h = cv2.boundingRect(approx)
            cropped_img = imgCpy[y:y + h, x:x + w]
            return cropped_img
        
imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
imgBlur = cv2.GaussianBlur(imgGray, (7,7), 0.5)
imgCanny = cv2.Canny(imgBlur, 50, 50)

final_img = getContours(imgCanny)
#output_path = file_path[:file_path.index(".jpg")]+"_cropped.jpg"
#cv2.imwrite(output_path,final_img)

def extractTextFromImage(image_path):
    ocr = PaddleOCR(use_angle_cls=False, lang='en', rec=True)
    #img = Image.open(image_path)
    #img = np.asarray(img)
    result = ocr.ocr(img, cls=False)

    extracted_text = []
    for output in result:
        for item in output:
            text = item[1][0]
            if text:
                extracted_text.append(text)

    return "\n".join(extracted_text)

print(extractTextFromImage(final_img))