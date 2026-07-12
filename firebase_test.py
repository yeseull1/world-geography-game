import firebase_admin
from firebase_admin import credentials, firestore

# Firebase 키 연결
cred = credentials.Certificate("firebase_key.json")

# Firebase 실행
firebase_admin.initialize_app(cred)

# Firestore 연결
db = firestore.client()

# 테스트 데이터 저장
doc_ref = db.collection("test").document("hello")

doc_ref.set({
    "message": "세계지리 게임 연결 성공!"
})

print("Firebase 연결 성공!")