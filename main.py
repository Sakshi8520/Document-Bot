#tool to read images - PILLOW
from PIL import Image
import numpy as np

image = Image.open("input/test.jpeg")
print(image.size)
cropped = image.crop((50,600,600,900))
#cropped.save("output/cropped.jpeg")

#Resizing
#resized = cropped.resize((400,800))
#resized.save("output/resized.jpeg")

#Resize without stretching
width,height = cropped.size
new_width = width//3
new_height = height//3
resized = cropped.resize((new_width,new_height))
resized.save("output/resized.jpeg")

#Rotaton
rotated = image.rotate(90)
rotated.save("output/rotated.jpeg")
print(rotated.size)
rotated2 = image.rotate(15,expand=True)
rotated2.save("output/rotated2.jpeg")

#JPEG to PDF
image1 = Image.open("input/test.jpeg")
image1.save("" \
"output/test.pdf")

#Multiple files
img1 = Image.open("input/1.jpeg")
img2 = Image.open("input/2.jpeg")
img3 = Image.open("input/3.jpeg")
img4 = Image.open("input/4.jpeg")

img1.save("output/documents.pdf",save_all=True,append_images=[img2,img3,img4])

#Tool to read PDFs - PyMuPDF
import fitz
pdf = fitz.open("input/test.pdf")
page = pdf[0]
pix = page.get_pixmap()
pix.save("output/page1.jpg")
pdf.close()

#Batch Processing
pdf = fitz.open("input/documents.pdf")
for page_number,page in enumerate(pdf):
    pix = page.get_pixmap()
    filename = f"output/page{page_number+1}.jpg"
    pix.save(filename)
pdf.close()

#Automatically find files
from pathlib import Path
input_folder = Path("input")
for file in input_folder.iterdir():
    #print(file)
    #make it recognize JPG vs PDF
    #print(file.name, "->", file.suffix)
    if file.suffix.lower() in [".jpg",".jpeg"]:
        print(file.name, "-> IMAGE")
    elif file.suffix.lower() == ".pdf":
        print(file.name, "-> PDF")
    else:
        print(file.name, "-> UNKNOWN")

#OpenCV
import cv2
image = cv2.imread("input/test.jpeg")
print(image.shape)
#see edges through grayscale
gray = cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
edges = cv2.Canny(gray,100,200)
cv2.imwrite("output/edges.jpeg",edges)

#Morphological Operations-Closing(to close the small gaps in edges)
kernel = cv2.getStructuringElement(cv2.MORPH_RECT,(5,5))
closed = cv2.morphologyEx(edges,cv2.MORPH_CLOSE,kernel)
cv2.imwrite("output/closed.jpeg",closed)

#Contour detection
contours, _ = cv2.findContours(edges,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
print("Number of contours:", len(contours))
#Find biggest contour
contours = sorted(contours,key=cv2.contourArea,reverse=True)
for contour in contours[:10]:
    print(cv2.contourArea(contour))

#find how many corners a contour have
for contour in contours[:10]:
    perimeter = cv2.arcLength(contour,True)
    approx = cv2.approxPolyDP(contour,0.02*perimeter,True)
    print("Corners:",len(approx))

    #Get the 4 corners
    #if len(approx) == 4:
        #print("Found 4 corners")
        #print(approx)
        #cv2.drawContours(image,[approx],-1,(0,255,0),5)
        #break
cv2.imwrite("output/detected.jpeg",image)

#find 4 corners + large 4 corner shape
image_area = image.shape[0]*image.shape[1]
for contour in contours:
    perimeter = cv2.arcLength(contour,True)
    approx = cv2.approxPolyDP(contour,0.02*perimeter,True)
    #if True:
    area = cv2.contourArea(contour)
    x,y,w,h = cv2.boundingRect(contour)
    rect_area = w*h
        
    if rect_area > 50000:
        print("Corners:",len(approx))
        print("w:",w,"h:",h)
        #Instead of finding if its atleast more than 20% of img area find the area of bounding rectangle
        print("Rectangle:",x,y,w,h,"Rectangle Area:", rect_area)

#find aspect ratio
        aspect_ratio = w/h
        print("Aspect ratio:",aspect_ratio)
        if rect_area > 50000 and 1.3 < aspect_ratio < 2.0:
            print("W:",w,"H:",h)
            print("This might be the document")
            #Perspective correction-rotated rectangle
            ##Helper function to sort the corners in top left, top right, bottom right, bottom left
            def order_points(points):
                points = np.array(points)
                ordered = np.zeros((4,2),dtype="float32")
                s = points.sum(axis=1)
                diff = points[:,1] - points[:,0]
                ordered[0] = points[np.argmin(s)] #top left
                ordered[2] = points[np.argmax(s)] #bottom right
                ordered[1] = points[np.argmin(diff)] #top right
                ordered[3] = points[np.argmax(diff)] #bottom left
                return ordered
            rect = cv2.minAreaRect(contour)
            #Get 4 corners
            box = cv2.boxPoints(rect)
            box = np.intp(box)
            print("4 corners:",box)
            for point in box:
                x,y = point
                cv2.circle(image, (x,y), 8,(0,0,255),-1)
                cv2.imwrite("output/corners.jpg",image)
            box = sorted(box, key=lambda p:p[1])
            src = order_points(box)
            print("ORDERED SRC:", src)
            width = 595
            height = 381
            dst = np.float32([
                [0,0],
                [width,0],
                [width,height],
                [0,height]
            ])
            #Perspective transformation
            matrix = cv2.getPerspectiveTransform(src,dst)
            #straightened image
            warped = cv2.warpPerspective(image,matrix,(width, height))
            cv2.imwrite("output/pan_card.jpg",warped)
            break
cv2.rectangle(image,(x,y),(x+w,y+h),(0,255,0),3)
cv2.imwrite("output/rectangles.jpeg",image)

        
        #if area > image_area * 0.20:
            #print("Found the document!")
           # print("Area:", area)
            #print("Corners:",approx)
            #cv2.drawContours(image,[approx],-1,(0,255,0),5)
            #break
#cv2.imwrite("output/detected.jpeg",image)



