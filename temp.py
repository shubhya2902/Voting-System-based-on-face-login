import cv2
import numpy as np
from PIL import Image
import os

def train_classifier(data_dir):
    path = [os.path.join(data_dir, f) for f in os.listdir(data_dir)]
    faces = []
    ids = []

    for image in path:
        img = Image.open(image).convert('L')  # Grayscale
        image_np = np.array(img, 'uint8')
        id = int(os.path.split(image)[1].split('.')[1])
        faces.append(image_np)
        ids.append(id)

    ids = np.array(ids)
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.train(faces, ids)
    clf.save("trainer/classifier.xml")
    print("Model trained successfully!")

train_classifier("media/dataset")
