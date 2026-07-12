from game_state import get_game_state, save_game_state


game = get_game_state()

print(game)


game["player1_position"] = 5

save_game_state(game)

print("저장 완료")