import streamlit as st
import pandas as pd
import random

st.set_page_config(page_title="세계지리 게임", layout="wide")
st.title("🌍 세계지리 게임")


@st.cache_data
def load_data():
    return pd.read_csv("countries.csv")


countries = load_data()
board = countries["country"].tolist()


def get_start():
    result = countries[countries["country"] == "대한민국"]
    return result.index[0] if len(result) > 0 else 0


START = get_start()


def reset_game():
    st.session_state.game = {
        "p1_pos": START,
        "p2_pos": START,
        "turn": 1,
        "phase": "quiz",
        "quiz": None,
        "answer_result": None,
        "dice": None,
        "winner": None
    }


if "game" not in st.session_state:
    reset_game()


game = st.session_state.game


def create_quiz(country):
    data = countries[countries["country"] == country].iloc[0]

    kind = random.choice(
        [
            "capital",
            "climate",
            "population",
            "lifestyle"
        ]
    )

    if kind == "capital":
        question = f"{country}의 수도는?"
        answer = str(data["capital"])
        pool = countries["capital"].astype(str).tolist()

    elif kind == "climate":
        question = f"{country}의 기후 특징은?"
        answer = str(data["climate"])
        pool = countries["climate"].astype(str).tolist()

    elif kind == "population":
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


board_layout = {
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


def draw_board():
    grid = [
        [""] * 7
        for _ in range(5)
    ]

    for idx, pos in board_layout.items():
        r, c = pos

        name = board[idx]

        if game["p1_pos"] == idx:
            name = "🔴 " + name

        if game["p2_pos"] == idx:
            name = "🔵 " + name

        grid[r][c] = name


    st.markdown(
        """
        <style>
        .cell{
            border:2px solid #555;
            height:80px;
            display:flex;
            align-items:center;
            justify-content:center;
            text-align:center;
            font-size:13px;
            border-radius:10px;
            padding:5px;
        }
        .blank{
            height:80px;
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
                    f"<div class='cell'>{item}</div>",
                    unsafe_allow_html=True
                )

            else:
                col.markdown(
                    "<div class='blank'></div>",
                    unsafe_allow_html=True
                )


st.subheader("🗺️ 세계 여행 보드")

draw_board()


if game["turn"] == 1:
    st.info("🔴 플레이어 1 차례")
else:
    st.info("🔵 플레이어 2 차례")


if game["phase"] == "quiz" and game["quiz"] is None:

    if game["turn"] == 1:
        country = board[game["p1_pos"]]

    else:
        country = board[game["p2_pos"]]


    game["quiz"] = create_quiz(country)


if game["phase"] == "quiz" and game["quiz"]:


    q = game["quiz"]

    st.subheader("📚 국가 퀴즈")

    st.write(q["question"])


    answer = st.radio(
        "정답 선택",
        q["choices"],
        key=f"answer_{game['turn']}"
    )


    if st.button("제출"):


        if answer == q["answer"]:

            st.success("🎉 정답!")

            game["answer_result"] = "correct"

            game["phase"] = "dice"


        else:

            st.error("❌ 오답!")

            game["answer_result"] = "wrong"

            game["phase"] = "turn_end"


        game["quiz"] = None

        st.rerun()



if game["phase"] == "dice":

    st.subheader("🎲 주사위 굴리기")


    if st.button("🎲 주사위"):


        dice = random.randint(1,3)

        game["dice"] = dice


        if game["turn"] == 1:

            new_pos = game["p1_pos"] + dice

            if new_pos >= 20:

                game["winner"] = 1

            else:

                game["p1_pos"] = new_pos


        else:

            new_pos = game["p2_pos"] + dice


            if new_pos >= 20:

                game["winner"] = 2

            else:

                game["p2_pos"] = new_pos


        game["phase"] = "turn_end"

        st.rerun()



if game["phase"] == "turn_end":


    if game["winner"]:

        st.balloons()

        st.success(
            f"🎉 플레이어 {game['winner']} 승리!"
        )

        st.stop()



    if game["answer_result"] == "correct":

        st.info(
            f"🎲 {game['dice']}칸 이동했습니다."
        )


    else:

        st.info(
            "이동 없이 턴이 종료됩니다."
        )



    if st.button("➡️ 다음 플레이어"):


        if game["turn"] == 1:

            game["turn"] = 2

        else:

            game["turn"] = 1


        game["phase"] = "quiz"

        game["quiz"] = None

        game["answer_result"] = None

        game["dice"] = None


        st.rerun()



st.divider()


if st.button("🔄 게임 초기화"):

    reset_game()


    for key in list(st.session_state.keys()):

        if key.startswith("answer_"):

            del st.session_state[key]


    st.rerun()