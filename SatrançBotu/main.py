import chess
import chess.engine

def print_board_with_turkish_pieces(board):
    print("  a b c d e f g h")
    for rank in range(8, 0, -1):
        line = str(rank) + " "
        for file in range(1, 9):
            square = chess.square(file - 1, rank - 1)
            piece = board.piece_at(square)
            if piece is None:
                line += ". "
            else:
                symbol = piece.symbol().lower()
                piece_map = {
                    'p': 'P',
                    'n': 'A',
                    'b': 'F',
                    'r': 'K',
                    'q': 'V',
                    'k': 'Ş',
                }
                line += piece_map[symbol] + " "
        print(line)

def main():
    stockfish_path = r"C:\Users\Casper\Documents\PHYTON KODLARIM\stockfish\stockfish-windows-x86-64-avx2.exe"
    board = chess.Board()
    engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)

    print("Satranç botuna hoş geldin!")
    print("Hamleleri UCI formatında (örn: e2e4) yaz.")
    print("Oyunu bırakmak için 'exit' yaz.")

    while not board.is_game_over():
        print("\nTahta durumu:\n")
        print_board_with_turkish_pieces(board)

        user_move = input("\nHamleni gir: ").strip()
        if user_move.lower() == "exit":
            print("Oyundan çıkılıyor.")
            break

        try:
            move = chess.Move.from_uci(user_move)
            if move in board.legal_moves:
                board.push(move)
            else:
                print("Geçersiz hamle, tekrar dene.")
                continue
        except Exception:
            print("Hamle formatı yanlış, tekrar dene.")
            continue

        if board.is_game_over():
            break

        result = engine.play(board, chess.engine.Limit(time=0.1))
        print(f"Bot hamlesi: {result.move}")
        board.push(result.move)

    print("\nOyun bitti!")
    print(f"Sonuç: {board.result()}")
    print(f"Durum: {board.outcome().termination.name}")
    print_board_with_turkish_pieces(board)

    engine.quit()

    input("Çıkmak için Enter'a bas.")

if __name__ == "__main__":
    main()