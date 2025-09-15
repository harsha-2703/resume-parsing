import fitz
import os
import cv2
import numpy as np
from paddleocr import PaddleOCR
from PIL import Image

dpi = 300
zoom = dpi / 72
magnify = fitz.Matrix(zoom, zoom)
path = "unstructured_data/pdf_resume2.pdf"

# Convert PDF pages to images
count = 0
doc = fitz.open(path)
for page in doc:
    count += 1
    pix = page.get_pixmap(matrix=magnify)
    pix.save(f"unstructured_data/image_resume{count}.png")

# Initialize PaddleOCR
ocr = PaddleOCR(use_angle_cls=False, lang='en', rec=False)

# Image folder path
images_folder_path = "unstructured_data/"

def draw_boxes_on_image(image_path, results):
    img = cv2.imread(image_path)
    extracted_text = ""
    for output in results:
        for item in output:
            co_ord = item[0]  # Bounding box coordinates
            text = item[1][0]  # Extracted text
            
            # Convert coordinates to integers
            x1, y1 = int(co_ord[0][0]), int(co_ord[0][1])
            x2, y2 = int(co_ord[2][0]), int(co_ord[2][1])
            
            # Draw bounding box
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Add text above the box
            cv2.putText(img, text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2, cv2.LINE_AA)

    return img

def resumeParsing(images_folder_path):
    for image_file in os.listdir(images_folder_path):
        if image_file.endswith('.png'):
            image_path = os.path.join(images_folder_path, image_file)
            print(f"Processing: {image_file}")

            # Load image for OCR
            img = Image.open(image_path)
            img = np.asarray(img)

            # Perform OCR
            results = ocr.ocr(img, cls=False)

            # Draw bounding boxes on image
            image_with_boxes = draw_boxes_on_image(image_path, results)

            # Resize the image for display (reduce by 50%)
            display_size = (image_with_boxes.shape[1] // 4, image_with_boxes.shape[0] // 4)
            resized_img = cv2.resize(image_with_boxes, display_size)
            print(resized_img.shape)

            # Show image with bounding boxes
            cv2.imshow(f"Processed: {image_file}", resized_img)
            cv2.waitKey(0)  # Press any key to proceed

    cv2.destroyAllWindows()

resumeParsing(images_folder_path)