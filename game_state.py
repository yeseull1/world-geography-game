import json
import os
import tempfile

import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

if not firebase_admin._apps:

    if os.path.exists("firebase_key.json"):
        cred = credentials.Certificate("firebase_key.json")

    else:
        firebase_json = st.secrets["FIREBASE_CREDENTIALS"]

        with tempfile.NamedTemporaryFile(
            mode="w",
            delete=False,
            suffix=".json",
        ) as f:
            f.write(firebase_json)
            temp_path = f.name

        cred = credentials.Certificate(temp_path)

    firebase_admin.initialize_app(cred)

db = firestore.client()


def get_game_state(room):

    doc = (
        db.collection("games")
        .document(room)
        .get()
    )


    if doc.exists:

        return doc.to_dict()


    return None




def save_game_state(room, data):

    (
        db.collection("games")
        .document(room)
        .set(data)
    )