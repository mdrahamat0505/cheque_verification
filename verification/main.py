import os
import sys
import io
import nltk
nltk.download('punkt')
nltk.download('stopwords')
# import nltk as dsd
# nltk.download('punkt')
# nltk.download('all')
# Force stdout to use UTF-8 even on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3" 
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import database
import utilities
import micr
import imageExtractor
import handWritingRecognition
import signatureVerification
import warnings
import numpy as np
# import cv2

# TensorFlow 1.x Compatibility
import tensorflow as tf
# tf.disable_v2_behavior()
#tf.compat.v1.disable_eager_execution() 

try:
    # tf.compat.v1.disable_v2_behavior()
    # tf = tf.compat.v1
    print("TF 1.x Compatibility Mode: ON")
except AttributeError:
    print("Already in TF 1.x or direct import failed.")


# Keras এবং OpenCV সেটআপ
# from keras.models import load_model
# os.environ["OPENCV_LOG_LEVEL"] = "SILENT"
from tensorflow.keras.models import load_model

# model = load_model(
#     "trained.h5",
#     compile=False
# )
# cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
warnings.filterwarnings("ignore")




currentWorkingDir = os.path.dirname(os.path.abspath(__file__)) 


if len(sys.argv) < 3:
    print("Usage: python main.py <cheque_image_name> <receiver_account_number>")
    sys.exit(1)


db = database.Database(currentWorkingDir)
receiverAccountNumber = int(sys.argv[2])

# Image Path
imageDir = os.path.join(currentWorkingDir, "cheque_images")
imagePath = os.path.join(imageDir, sys.argv[1])

# MICR Extraction
micrCode = micr.MICR(imagePath)
micrString = micrCode.extractMICR()
micrParts = micrString.split(" ")
micrId = micrParts[1] + micrParts[2]

# Database Details
payerDetails = db.micrToAccountDetails(micrId.strip())


# Image Processing
extractor = imageExtractor.ImageExtractor(currentWorkingDir, imagePath)
nameImage = extractor.nameImage()
amountImage = extractor.amountImage()
signatureImage = extractor.signatureImage()

# OCR
handWritingRecog = handWritingRecognition.HandWritingRecognition(nameImage, amountImage)
nameInCheque = handWritingRecog.nameOCR()
amountInCheque = handWritingRecog.amountOCR()
# //nameInCheque, amount,micrId,receiverAccountNumber
#db.updateNewAccount(nameInCheque,amountInCheque,micrId,receiverAccountNumber)



receiverName = db.accNumberToName(receiverAccountNumber)[0]


# db.insert_data(nameInCheque, amountInCheque, micrId.strip(), receiverAccountNumber)
print(f"ReceiverName: '{receiverName}'")

# Name Verification
if not utilities.nameCheck(nameInCheque.strip().lower(), nameInCheque.strip().lower()):
    print("Name Mismatch!")
    sys.exit(1)


# if nameInCheque.strip().lower() != receiverName.strip().lower():
   # print("Name Mismatch!")

# Signature Verification
# chequeInDatabase = os.path.join(currentWorkingDir, "database_images", f"{payerDetails[2]}.jpg")
print(payerDetails)
print("payerDetails!")
# clean_micr = micrId.strip().replace("\n", "").replace(" ", "")

# Path of signature database
# chequeInDatabase = currentWorkingDir + "/database_images/" + clean_micr + ".jpg"

# clean_micr = micrId.strip() 
clean_micr = str(micrId).strip().replace("\n", "").replace("\r", "")
chequeInDatabase = os.path.join(currentWorkingDir, "database_images", f"{clean_micr}.jpg")



sigVerify = signatureVerification.SignatureVerification(currentWorkingDir, chequeInDatabase, signatureImage)
print(sigVerify)
print(chequeInDatabase)
if sigVerify.verifySignature() == 1:
    if os.path.exists(os.path.join(currentWorkingDir, "garbage.jpg")):
        os.remove(os.path.join(currentWorkingDir, "garbage.jpg"))
    print("Signature Match!")
    sys.exit(0)

# Cleanup garbage
if os.path.exists(os.path.join(currentWorkingDir, "garbage.jpg")):
    try:
        os.remove(os.path.join(currentWorkingDir, "garbage.jpg"))
    except PermissionError:
        print("File is still locked by another process.")

# Amount Verification
amountInCheque = handWritingRecog.amountOCR()
amountInCheque = utilities.amountStandarize(amountInCheque)

if payerDetails[1] < amountInCheque:
    print("Insufficient Balance!")
    sys.exit(1)

# Update Database
db.updateAmount(payerDetails[3], receiverAccountNumber, amountInCheque,nameInCheque,payerDetails[0],micrId)
print("Success!")
sys.exit(0)

