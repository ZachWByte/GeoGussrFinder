import tensorflow as tf
import cv2
import os
import numpy as np
#import matplotlib.pyplot as plt
#import sys

### THIS IS THE STUFF I HAVE
WIDTH, HEIGHT = 64, 64
MAINDATADIR = "data" # i want to change this name lol
LIST_DATA = ["SG", "TH", "JP", "UK", "EG"]
MODEL_LOCATION = "model.keras" # ensure this has a .keras at the back


# this is to obtain the loaded in data:
def ObtainData():
    images_data = {}

    i = 0
    for country in LIST_DATA:
        images_data[country] = []
        path = os.path.join(MAINDATADIR, country)
        for filename in os.listdir(path):
            if not filename.lower().endswith((".jpg", ".jpeg")):
                print(f"{filename} is not a jpeg or jpg file.")
                continue

            image_path = os.path.join(path, filename)
            image = cv2.imread(image_path)

            if image is None:
                print(f"{filename} is None.")
                continue

            image = cv2.resize(image, (WIDTH, HEIGHT))
            image = image.astype(np.float32) / 255.0
            images_data[country].append(image)
            i += 1


    print(f"All the images, {i} successfully loaded.")

    ## can you add it here

    images = []
    labels = []

    for label, country in enumerate(LIST_DATA):
        for image in images_data[country]:
            images.append(image)
            labels.append(label)

    # Convert lists into NumPy arrays
    images = np.array(images, dtype=np.float32)
    labels = np.array(labels, dtype=np.int32)

    # Create TensorFlow dataset
    dataset = tf.data.Dataset.from_tensor_slices(
        (images, labels)
    )

    dataset = dataset.shuffle(len(images), reshuffle_each_iteration=True)
    dataset = dataset.batch(32)

    return dataset

# create the model and returns
def CreateModel():
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(WIDTH, HEIGHT, 3)),

        # to mkae the data more random?
        tf.keras.layers.RandomRotation(0.05),
        tf.keras.layers.RandomZoom(0.05),

        tf.keras.layers.Conv2D(32, 3,activation="relu"),
        tf.keras.layers.MaxPooling2D(pool_size=(2, 2)),

        tf.keras.layers.Conv2D(32, (3, 3), activation="relu"),
        tf.keras.layers.MaxPooling2D(pool_size=(2, 2)),

        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(128, activation="relu"),
        tf.keras.layers.Dropout(0.3),


        tf.keras.layers.Dense(len(LIST_DATA), activation="softmax")
    ])

    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model

def TrainData(model, data):
    # then return the data
    print("The length of data is ", data)
    model.fit(data, epochs=25)

    return model

def TestModel(model, image_path):

    image = cv2.imread(image_path)

    if image is None:
        print("Could not load image.")
        return

    # Resize exactly like training
    image = cv2.resize(image, (WIDTH, HEIGHT))

    # Convert to 0-1
    image = image.astype(np.float32) / 255.0

    # Model expects a batch of images
    image = np.expand_dims(image, axis=0)

    # Predict
    prediction = model.predict(image, verbose=0)[0]

    # Get highest probability
    predicted_index = np.argmax(prediction)
    predicted_country = LIST_DATA[predicted_index]

    print("\n========================")
    print("Prediction:")
    print("========================")

    for country, probability in zip(LIST_DATA, prediction):
        print(f"{country}: {probability * 100:.2f}%")

    print("------------------------")
    print(f"Final prediction: {predicted_country}")
    print("========================")

if __name__ == "__main__":
    if not os.path.exists(MODEL_LOCATION):
        model = CreateModel()
        model = TrainData(model, ObtainData())
        model.save(MODEL_LOCATION)
    else:
        # train this with:
        model = tf.keras.models.load_model(MODEL_LOCATION)
        print("Model Loaded")

        TestModel(model, os.path.join("test","TH.jpeg"))