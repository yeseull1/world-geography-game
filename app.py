import streamlit as st
import pandas as pd
import random
import string

from streamlit_autorefresh import st_autorefresh

from game_state import get_game_state, save_game_state


# =========================
# 실시간 화면 갱신
# =========================

st_autorefresh(
    interval=1000,
    key="game_refresh"
)

# =========================
# 방 입장
# =========================

if "room_joined" not in st.session_state:


    st.session_state.room_joined = False

# =========================
# 방 입장
# =========================

if "room_joined" not in st.session_state:

    st.session_state.room_joined = False



if not st.session_state.room_joined:


    st.subheader("🎮 게임방 입장")


    room = st.text_input(
        "방 코드 입력"
    )


    if st.button("입장"):


        if room:


            st.session_state.room = room

            st.session_state.room_joined = True

            st.rerun()


    st.stop()



# =========================
# 플레이어 배정
# =========================

if "player" not in st.session_state:


    state = get_game_state(
        st.session_state.room
    )


    if state is None:


        st.session_state.player = 1


    else:


        if not state.get(
            "p1_connected",
            False
        ):

            st.session_state.player = 1


        else:

            st.session_state.player = 2



    state = state or {}


    state["p1_connected"] = (

        st.session_state.player == 1

        or state.get(
            "p1_connected",
            False
        )

    )


    state["p2_connected"] = (

        st.session_state.player == 2

        or state.get(
            "p2_connected",
            False
        )

    )


    save_game_state(

        st.session_state.room,

        state

    )



# 내 플레이어 표시

if st.session_state.player == 1:

    st.success("🔴 플레이어 1로 입장했습니다.")

else:

    st.success("🔵 플레이어 2로 입장했습니다.")
# =========================
# 설정
# =========================
st.set_page_config(
    page_title="세계지리 게임",
    layout="wide"
)


st_autorefresh(
    interval=1000,
    key="game_refresh"
)


st.title("🌍 세계지리 게임")

# =========================
# 데이터
# =========================

countries = pd.read_csv("countries.csv")

board = countries["country"].tolist()



# =========================
# Firebase 게임 상태 불러오기
# =========================

firebase_state = get_game_state(
    st.session_state.room
)


if firebase_state is None:

    firebase_state = {}


# =========================
# 플레이어 배정
# =========================

if "player" not in st.session_state:

    state = firebase_state


    if not state:

        st.session_state.player = 1


    else:

        if not state.get(
            "p1_connected",
            False
        ):

            st.session_state.player = 1


        else:

            st.session_state.player = 2



    state["p1_connected"] = (

        st.session_state.player == 1

        or state.get(
            "p1_connected",
            False
        )

    )


    state["p2_connected"] = (

        st.session_state.player == 2

        or state.get(
            "p2_connected",
            False
        )

    )


    save_game_state(

        st.session_state.room,

        state

    )

# =========================
# 기본 상태
# =========================

default_state = {

    "p1_pos": 0,
    "p2_pos": 0,

    "current_player": 1,

    "quiz": None,

    "quiz_country": None,

    "next_button": False,

    "extra_move": False,

    "need_quiz": False,

    "last_result": None,

    "p1_finished": False,

    "p2_finished": False,

    "room": "room1"

}



for key, value in default_state.items():

    if key not in st.session_state:

        st.session_state[key] = value



# =========================
# 상태 저장 함수
# =========================

def sync():

    data = {}

    for key in default_state.keys():

        data[key] = st.session_state[key]

    save_game_state(st.session_state.room, data)

    # =========================
# 퀴즈 생성
# =========================

def create_quiz(country):

    data = countries[
        countries["country"] == country
    ].iloc[0]


    q_type = random.choice(
        [
            "capital",
            "climate",
            "population",
            "lifestyle"
        ]
    )


    if q_type == "capital":

        question = f"{country}의 수도는?"

        answer = str(data["capital"])

        pool = countries["capital"].astype(str).tolist()


    elif q_type == "climate":

        question = f"{country}의 기후는?"

        answer = str(data["climate"])

        pool = countries["climate"].astype(str).tolist()


    elif q_type == "population":

        question = f"{country}의 인구 정보는?"

        answer = str(data["population"])

        pool = countries["population"].astype(str).tolist()


    else:

        question = f"{country}의 생활 모습은?"

        answer = str(data["lifestyle"])

        pool = countries["lifestyle"].astype(str).tolist()



    pool = list(set(pool))


    wrong = [
        x for x in pool
        if x != answer
    ]


    choices = random.sample(
        wrong,
        min(3, len(wrong))
    )

    choices.append(answer)

    random.shuffle(choices)


    return {

        "question": question,

        "choices": choices,

        "answer": answer

    }





# =========================
# 보드
# =========================

st.subheader("🗺️ 세계 여행 보드")


positions = {

0:(0,0),
1:(0,1),
2:(0,2),
3:(0,3),
4:(0,4),
5:(0,5),
6:(0,6),

7:(1,6),
8:(2,6),
9:(3,6),

10:(4,6),
11:(4,5),
12:(4,4),
13:(4,3),
14:(4,2),
15:(4,1),
16:(4,0),

17:(3,0),
18:(2,0),
19:(1,0)

}



grid = [

    [""] * 7

    for _ in range(5)

]



for idx, (r,c) in positions.items():

    name = board[idx]


    if st.session_state.p1_pos == idx:

        name = "🔴 " + name


    if st.session_state.p2_pos == idx:

        name = "🔵 " + name


    grid[r][c] = name





st.markdown(
"""
<style>

.cell{

border:2px solid #444;

height:90px;

display:flex;

align-items:center;

justify-content:center;

text-align:center;

font-size:13px;

padding:5px;

border-radius:10px;

word-break:keep-word;

}

.blank{

height:90px;

}

</style>
""",
unsafe_allow_html=True
)



for row in grid:

    cols = st.columns(7)


    for col, item in zip(cols, row):

        if item:

            col.markdown(
                f"""
                <div class="cell">
                {item}
                </div>
                """,
                unsafe_allow_html=True
            )

        else:

            col.markdown(
                """
                <div class="blank"></div>
                """,
                unsafe_allow_html=True
            )



st.divider()


if st.session_state.current_player == 1:

    st.info("🔴 플레이어 1 차례")

else:

    st.info("🔵 플레이어 2 차례")

    # =========================
# 현재 위치 퀴즈 생성
# =========================

if (
    st.session_state.need_quiz
    and st.session_state.quiz is None
):

    if st.session_state.current_player == 1:

        country = board[
            st.session_state.p1_pos
        ]

    else:

        country = board[
            st.session_state.p2_pos
        ]


    st.session_state.quiz_country = country

    st.session_state.quiz = create_quiz(country)

    st.session_state.need_quiz = False

    sync()

    st.rerun()


# =========================
# 주사위
# =========================

if (
    st.session_state.quiz is None
    and not st.session_state.next_button
    and not st.session_state.p1_finished
    and not st.session_state.p2_finished
    and st.session_state.player == st.session_state.current_player
):


    if st.button("🎲 주사위 굴리기"):


        dice = random.randint(1,3)


        st.write(
            f"🎲 {dice}칸 이동!"
        )



        # =========================
        # 플레이어 이동
        # =========================

        if st.session_state.player == 1:


            new_pos = (
                st.session_state.p1_pos + dice
            )


            if new_pos >= 20:

                st.session_state.p1_finished = True

                st.session_state.p1_pos = new_pos % 20


            else:

                st.session_state.p1_pos = new_pos



            country = board[
                st.session_state.p1_pos
            ]



        else:


            new_pos = (
                st.session_state.p2_pos + dice
            )


            if new_pos >= 20:

                st.session_state.p2_finished = True

                st.session_state.p2_pos = new_pos % 20


            else:

                st.session_state.p2_pos = new_pos



            country = board[
                st.session_state.p2_pos
            ]



        # =========================
        # 승리 처리
        # =========================

        if st.session_state.p1_finished:

            sync()

            st.balloons()

            st.success(
                "🎉 플레이어 1 승리!"
            )

            st.stop()



        if st.session_state.p2_finished:

            sync()

            st.balloons()

            st.success(
                "🎉 플레이어 2 승리!"
            )

            st.stop()



        st.session_state.quiz_country = country



        # =========================
        # 추가 이동 처리
        # =========================

        if st.session_state.extra_move:


            st.success(
                f"{country} 이동 완료!"
            )


            st.session_state.extra_move = False



            # 턴 변경

            if st.session_state.current_player == 1:

                st.session_state.current_player = 2


            else:

                st.session_state.current_player = 1



            st.session_state.need_quiz = True



        else:


            # 이동 후 국가 퀴즈

            st.session_state.quiz = create_quiz(country)



        sync()

        st.rerun()


# =========================
# 퀴즈
# =========================

if st.session_state.quiz:


    q = st.session_state.quiz


    st.subheader("📚 국가 퀴즈")


    st.write(
        q["question"]
    )


    answer = st.radio(

        "정답 선택",

        q["choices"]

    )



    if st.button("제출"):


        if answer == q["answer"]:


            st.success(
                "🎉 정답!"
            )


            st.session_state.last_result = "correct"


        else:


            st.error(
                "❌ 오답!"
            )


            st.session_state.last_result = "wrong"



        st.session_state.next_button = True

        sync()

        st.rerun()





# =========================
# 다음으로
# =========================

if st.session_state.next_button:


    if st.button("➡️ 다음으로"):


        st.session_state.quiz = None

        st.session_state.next_button = False



        # 정답

        if st.session_state.last_result == "correct":


            st.session_state.extra_move = True



        # 오답

        elif st.session_state.last_result == "wrong":


            if st.session_state.current_player == 1:

                st.session_state.current_player = 2

            else:

                st.session_state.current_player = 1



            st.session_state.need_quiz = True



        st.session_state.last_result = None


        sync()

        st.rerun()





# =========================
# 초기화
# =========================

st.divider()


if st.button("🔄 게임 초기화"):


    reset = {

        "p1_pos":0,

        "p2_pos":0,

        "current_player":1,

        "quiz":None,

        "quiz_country":None,

        "next_button":False,

        "extra_move":False,

        "need_quiz":False,

        "last_result":None,

        "p1_finished":False,

        "p2_finished":False,

        "room":"room1"

    }


    save_game_state(reset)


    st.session_state.clear()


    st.rerun()