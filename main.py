import cv2
import imutils
import pytesseract
import winsound
import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="ownerdetails"
)
cursor = conn.cursor()

pytesseract.pytesseract.tesseract_cmd=r"C:\Program Files\Tesseract-OCR\tesseract.exe"

'''#Capturing number plate of vehicle.use quality camera more accurate
vid=cv2.VideoCapture(0)
while(True):
    ret,image=vid.read()
        cv2.imshow('image',image)
        if cv2.waitKey(1) & 0xFF == ord('q'):  # press 'q' to capturing photo
            break
        cv2.imwrite('CarPictures/new.jpg', image)  # it is save in this location
  
vid.release() 
cv2.destroyAllWindows()'''  
 
image=cv2.imread('CarPictures/car.jpg')
image=imutils.resize(image,width=500)

cv2.imshow("Original Image",image) # here original image is the name of window can give your suitable name
cv2.waitKey(0)


gray = cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
cv2.imshow("Gray Scale Image",gray)
cv2.waitKey(0)


gray = cv2.bilateralFilter(gray,11,17,17)
cv2.imshow("Smoother Image",gray)
cv2.waitKey(0)


edged=cv2.Canny(gray,170,200)
cv2.imshow("Canny edge",edged)
cv2.waitKey(0)


cnts,new=cv2.findContours(edged.copy(),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)

image1=image.copy()
cv2.drawContours(image1,cnts,-1,(0,255,0),3)
cv2.imshow("Canny After Contouring",image1)
cv2.waitKey(0)



cnts=sorted(cnts,key=cv2.contourArea,reverse=True)[:30]
NumberPlateCount=None


image2=image.copy()
cv2.drawContours(image2,cnts,-1,(0,255,0),3)
cv2.imshow("Top 30 Contours",image2)
cv2.waitKey(0)


count=0
name=1

for i in cnts:
    perimeter=cv2.arcLength(i,True)

    approx=cv2.approxPolyDP(i,0.02*perimeter,True)

    if(len(approx)==4):  # 4 means it has 4 corner which well be most probably our number plate as it also has 4 corners
        NumberPlateCount=approx
        #now we will crop that rectangle part
        x , y , w , h =cv2.boundingRect(i)
        crp_img=image[y:y+h,x:x+w]
        crp_img=image[y:y+h,x:x+w]
        cv2.imwrite(str(name)+'.png',crp_img)
        name+=1

        break


cv2.drawContours(image,[NumberPlateCount],-1,(0,255,0), 3)
cv2.imshow("Final Image",image)
cv2.waitKey(0)

# we will crop only the part of number plate
crop_img_loc = '1.png'
cv2.imshow("Cropped Image", cv2.imread(crop_img_loc))
#cv2.waitKey(0)


text=pytesseract.image_to_string(crop_img_loc,lang='eng')
text = ''.join(e for e in text if e.isalnum())
print("Number is : ",text)

query = "SELECT `NUMBERPLATE` FROM register_num WHERE NumberPlate = %s"
cursor.execute(query, (text,))
result = cursor.fetchone()

query = "SELECT `NUMBERPLATE` FROM missing_cars WHERE NumberPlate = %s"
cursor.execute(query, (text,))
missing= cursor.fetchone()

def check_if_string_in_file(file_name, string_to_search):
    with open(file_name, 'r') as read_obj:
        for line in read_obj:
            if string_to_search in line:
                return True
    return False


frequency = 2500
duration = 1200
if result:
    print('Registered')
    if missing:
        print("The missing car is found")
        winsound.Beep(frequency, duration)
    else:
        print("It is not a missing car")
else:
    print("The car is not registered so missing car cant be verified")

cursor.close()
conn.close()

cv2.waitKey(0)
