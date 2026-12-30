from pathlib import Path


class TicTacToe:
    def __init__(self):
        self.board = [' '] * 9
        self.current_player = 'O'

    def make_move(self, position):
        if self.board[position] == ' ':
            self.board[position] = self.current_player
            if self.current_player == 'X':
                self.current_player = 'O'
            else:
                self.current_player = 'X'

    def check_winner(self):
        winning_combinations = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # rows
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # columns
            [0, 4, 8], [2, 4, 6]              # diagonals
        ]
        for combo in winning_combinations:
            if self.board[combo[0]] == self.board[combo[1]] == self.board[combo[2]] != ' ':
                return self.board[combo[0]]
        if ' ' not in self.board:
            return 'Draw'
        return None

    def display(self):
        for i in range(0, 9, 3):
            print(self.board[i] + '|' + self.board[i+1] + '|' + self.board[i+2])
            if i < 6:
                print('-+-+-')

    def available_moves(self):
        if self.check_winner():
            return []
        return [i for i, x in enumerate(self.board) if x == ' ']

    def undo_move(self, position):
        self.board[position] = ' '
        if self.current_player == 'X':
            self.current_player = 'O'
        else:
            self.current_player = 'X'

    def _board_image(self):
        from PIL import Image, ImageDraw

        img = Image.new('RGB', (300, 300), color=(255, 255, 255))
        d = ImageDraw.Draw(img)

        # 绘制棋盘
        for i in range(1, 3):
            d.line([i * 100, 0, i * 100, 300], fill=(0, 0, 0), width=2)
            d.line([0, i * 100, 300, i * 100], fill=(0, 0, 0), width=2)

        # 绘制棋子
        for i, cell in enumerate(self.board):
            x = (i % 3) * 100
            y = (i // 3) * 100
            if cell == 'O':
                # 画蓝色圆圈
                d.ellipse([x + 10, y + 10, x + 90, y + 90], outline="blue", width=5)
            elif cell == 'X':
                # 画红色叉号
                d.line([x + 10, y + 10, x + 90, y + 90], fill="red", width=5)
                d.line([x + 90, y + 10, x + 10, y + 90], fill="red", width=5)

        return img

    def display_to_image(self, file_name, directory="images"):
        path = Path(directory) / f"{file_name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        self._board_image().save(path)
        return path

    def display_to_image_title(self, file_name, title, directory="images"):
        from PIL import Image, ImageDraw

        board_img = self._board_image()
        img = Image.new("RGB", (board_img.width, board_img.height + 50), "white")
        draw = ImageDraw.Draw(img)
        draw.text((img.width // 2, 25), title, fill="black", anchor="mm")
        img.paste(board_img, (0, 50))
        path = Path(directory) / f"{file_name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path)
        return path
