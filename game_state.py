import firebase_admin
from firebase_admin import credentials, firestore


if not firebase_admin._apps:

    cred = credentials.Certificate(
        "firebase_key.json"
    )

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