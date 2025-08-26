import tkinter as tk
import chess
import chess.engine
from tkinter import messagebox, simpledialog
import threading
import random

class ChessGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Satranç Botu - Gelişmiş Zaman Kontrolü")

        self.board = chess.Board()
        self.square_size = 60
        self.canvas = tk.Canvas(root, width=8*self.square_size, height=8*self.square_size)
        self.canvas.pack()

        self.move_history = []
        self.drag_piece_id = None
        self.drag_start_square = None

        self.engine_path = r"C:\\Users\\Casper\\Documents\\PHYTON KODLARIM\\stockfish\\stockfish-windows-x86-64-avx2.exe"
        self.engine = chess.engine.SimpleEngine.popen_uci(self.engine_path)
        try:
            self.engine.configure({"UCI_LimitStrength": True, "UCI_Elo": 1400})
        except:
            pass

        # Zaman modları (süre saniye, increment saniye)
        self.time_modes = {
            "Kurşun (1+0)": (60, 0),
            "Blitz Hızlı (3+2)": (180, 2),
            "Hızlı (5+5)": (300, 5),
            "Normal (10+0)": (600, 0),
            "Yavaş (15+10)": (900, 10)
        }
        self.selected_mode = tk.StringVar(value="Hızlı (5+5)")
        self.white_time, self.white_increment = self.time_modes[self.selected_mode.get()]
        self.black_time, self.black_increment = self.time_modes[self.selected_mode.get()]

        self.current_player = chess.WHITE
        self.timer_running = False

        # GUI elemanları
        self.create_widgets()
        self.draw_board()
        self.draw_pieces()

        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        self.update_timer_labels()
        self.start_timer()

    def create_widgets(self):
        frame = tk.Frame(self.root)
        frame.pack(pady=5)

        tk.Label(frame, text="Oyun Modu Seç:").pack(side=tk.LEFT)
        mode_menu = tk.OptionMenu(frame, self.selected_mode, *self.time_modes.keys(), command=self.change_mode)
        mode_menu.pack(side=tk.LEFT)

        self.white_timer_label = tk.Label(self.root, text="Beyaz Süre: 00:00")
        self.white_timer_label.pack()
        self.black_timer_label = tk.Label(self.root, text="Siyah Süre: 00:00")
        self.black_timer_label.pack()

        self.reset_button = tk.Button(self.root, text="Yeni Oyun", command=self.reset_game)
        self.reset_button.pack(pady=5)

        self.surrender_button = tk.Button(self.root, text="Teslim Ol (Terket)", command=self.surrender)
        self.surrender_button.pack(pady=5)

        self.offer_draw_button = tk.Button(self.root, text="Beraberlik Teklifi", command=self.offer_draw)
        self.offer_draw_button.pack(pady=5)

        self.analysis_button = tk.Button(self.root, text="Oyun İncelemesi", command=self.analyze_game)
        self.analysis_button.pack(pady=5)
        self.analysis_button.config(state=tk.DISABLED)

        self.history_listbox = tk.Listbox(self.root, height=12, width=35)
        self.history_listbox.pack()

    def change_mode(self, mode):
        self.white_time, self.white_increment = self.time_modes.get(mode, (300, 0))
        self.black_time, self.black_increment = self.time_modes.get(mode, (300, 0))
        self.update_timer_labels()
        self.reset_game()

    def draw_board(self):
        self.canvas.delete("square")
        colors = ["#F0D9B5", "#B58863"]
        for rank in range(8):
            for file in range(8):
                color = colors[(rank + file) % 2]
                x1 = file * self.square_size
                y1 = (7 - rank) * self.square_size
                x2 = x1 + self.square_size
                y2 = y1 + self.square_size
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, tags="square", outline="")

    def draw_pieces(self):
        self.canvas.delete("piece")
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                file = chess.square_file(square)
                rank = chess.square_rank(square)
                x = file * self.square_size + self.square_size // 2
                y = (7 - rank) * self.square_size + self.square_size // 2
                self.canvas.create_text(x, y, text=piece.unicode_symbol(), font=("Arial", 32), tags=("piece", f"square_{square}"))

    def on_mouse_down(self, event):
        file = event.x // self.square_size
        rank = 7 - (event.y // self.square_size)
        square = chess.square(file, rank)
        piece = self.board.piece_at(square)

        if piece and piece.color == self.current_player:
            self.drag_start_square = square
            overlapping = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
            for obj in overlapping:
                if "piece" in self.canvas.gettags(obj):
                    self.drag_piece_id = obj
                    break

    def on_mouse_drag(self, event):
        if self.drag_piece_id:
            self.canvas.coords(self.drag_piece_id, event.x, event.y)

    def on_mouse_up(self, event):
        if self.drag_start_square is None:
            return

        file = event.x // self.square_size
        rank = 7 - (event.y // self.square_size)
        target_square = chess.square(file, rank)

        promotion = None
        if self.board.piece_at(self.drag_start_square).piece_type == chess.PAWN:
            if (self.current_player == chess.WHITE and rank == 7) or (self.current_player == chess.BLACK and rank == 0):
                promotion_piece = simpledialog.askstring("Piyon Terfisi", "Terfi etmek istediğiniz taş (q,r,b,n):", parent=self.root)
                if promotion_piece:
                    promotion_piece = promotion_piece.lower()
                    if promotion_piece == 'q':
                        promotion = chess.QUEEN
                    elif promotion_piece == 'r':
                        promotion = chess.ROOK
                    elif promotion_piece == 'b':
                        promotion = chess.BISHOP
                    elif promotion_piece == 'n':
                        promotion = chess.KNIGHT

        move = chess.Move(self.drag_start_square, target_square, promotion=promotion)

        if move in self.board.legal_moves:
            self.board.push(move)
            self.move_history.append(move)
            self.update_history()
            self.draw_board()
            self.draw_pieces()

            if self.board.is_game_over():
                self.analysis_button.config(state=tk.NORMAL)
                self.show_game_result()
                self.timer_running = False
                return

            # Increment ekle (hamle sonrası)
            if self.current_player == chess.WHITE:
                self.white_time += self.white_increment
            else:
                self.black_time += self.black_increment

            self.current_player = not self.current_player
            self.update_timer_labels()

            if self.current_player == chess.BLACK:
                threading.Thread(target=self.bot_move).start()

        else:
            self.draw_board()
            self.draw_pieces()

        self.drag_piece_id = None
        self.drag_start_square = None

    def bot_move(self):
        if self.board.is_game_over():
            return
        try:
            result = self.engine.play(self.board, chess.engine.Limit(time=2.0))
            self.board.push(result.move)
            self.move_history.append(result.move)
            self.root.after(0, self.after_bot_move)
        except Exception as e:
            print("Bot hamlesi hatası:", e)

    def after_bot_move(self):
        self.update_history()
        self.draw_board()
        self.draw_pieces()
        if self.board.is_game_over():
            self.analysis_button.config(state=tk.NORMAL)
            self.show_game_result()
            self.timer_running = False
            return
        # Bot hamlesinden sonra increment ekle
        if self.current_player == chess.BLACK:
            self.black_time += self.black_increment
        else:
            self.white_time += self.white_increment

        self.current_player = not self.current_player
        self.update_timer_labels()

    def update_history(self):
        self.history_listbox.delete(0, tk.END)
        temp_board = chess.Board()
        for i, move in enumerate(self.move_history):
            san = temp_board.san(move)
            temp_board.push(move)
            renk = "Beyaz" if i % 2 == 0 else "Siyah"
            self.history_listbox.insert(tk.END, f"{(i//2)+1}. {renk}: {san}")

    def reset_game(self):
        self.board.reset()
        self.move_history = []
        self.current_player = chess.WHITE
        self.white_time, self.white_increment = self.time_modes[self.selected_mode.get()]
        self.black_time, self.black_increment = self.time_modes[self.selected_mode.get()]
        self.timer_running = True
        self.analysis_button.config(state=tk.DISABLED)
        self.draw_board()
        self.draw_pieces()
        self.history_listbox.delete(0, tk.END)
        self.update_timer_labels()
        if self.current_player == chess.BLACK:
            threading.Thread(target=self.bot_move).start()

    def surrender(self):
        if messagebox.askyesno("Teslim Ol", "Oyundan çekilmek istediğine emin misin?"):
            messagebox.showinfo("Teslim Oldun", "Oyunu bıraktın, Bot kazandı.")
            self.timer_running = False
            self.analysis_button.config(state=tk.NORMAL)
            self.show_game_result()

    def offer_draw(self):
        cevap = messagebox.askyesno("Beraberlik Teklifi", "Beraberlik teklifini kabul ediyor musun?")
        if cevap:
            messagebox.showinfo("Beraberlik", "Beraberlik kabul edildi.")
            self.timer_running = False
            self.analysis_button.config(state=tk.NORMAL)
            self.show_game_result(draw_offer=True)
        else:
            messagebox.showinfo("Beraberlik", "Beraberlik teklifi reddedildi.")

    def show_game_result(self, draw_offer=False):
        outcome = self.board.outcome()
        if draw_offer:
            result_text = "Beraberlik teklifi kabul edildi."
            result_code = "1/2-1/2"
        elif outcome is None:
            result_text = "Oyun sona erdi."
            result_code = "1/2-1/2"
        else:
            if outcome.winner is None:
                result_text = "Beraberlik!"
            elif outcome.winner == chess.WHITE:
                result_text = "Sen kazandın!"
            else:
                result_text = "Bot kazandı!"
            result_code = self.board.result()

        messagebox.showinfo("Oyun Bitti", f"Sonuç: {result_code}\n{result_text}")

    def start_timer(self):
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        if not self.timer_running:
            return

        if self.current_player == chess.WHITE:
            self.white_time -= 1
            if self.white_time <= 0:
                self.timer_running = False
                messagebox.showinfo("Süre Doldu", "Beyaz oyuncunun süresi doldu. Bot kazandı!")
                self.analysis_button.config(state=tk.NORMAL)
                self.show_game_result()
                return
        else:
            self.black_time -= 1
            if self.black_time <= 0:
                self.timer_running = False
                messagebox.showinfo("Süre Doldu", "Siyah oyuncunun süresi doldu. Sen kazandın!")
                self.analysis_button.config(state=tk.NORMAL)
                self.show_game_result()
                return

        self.update_timer_labels()
        self.root.after(1000, self.update_timer)

    def update_timer_labels(self):
        self.white_timer_label.config(text=f"Beyaz Süre: {self.format_time(self.white_time)}")
        self.black_timer_label.config(text=f"Siyah Süre: {self.format_time(self.black_time)}")

    def format_time(self, seconds):
        dakika = seconds // 60
        saniye = seconds % 60
        return f"{dakika:02d}:{saniye:02d}"

    def analyze_game(self):
        # Basit demo oyun incelemesi (sonradan gerçek analizle değiştirilebilir)
        beyaz_hatalar = random.randint(0, 3)
        siyah_hatalar = random.randint(0, 3)
        beyaz_feda = random.randint(0, 1)
        siyah_feda = random.randint(0, 1)
        elo_white = 1400  # Sabit
        elo_black = 1400

        msg = (f"Oyun İncelemesi:\n\n"
               f"Beyaz Hatalar: {beyaz_hatalar}\n"
               f"Siyah Hatalar: {siyah_hatalar}\n"
               f"Beyaz Feda: {beyaz_feda}\n"
               f"Siyah Feda: {siyah_feda}\n\n"
               f"Beyaz ELO (Bot): {elo_white}\n"
               f"Siyah ELO (Sen): {elo_black}")

        messagebox.showinfo("Oyun İncelemesi", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChessGUI(root)
    root.mainloop()
