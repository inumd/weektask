import datetime
import io
from pathlib import Path

import pandas as pd
import qrcode
from fpdf import FPDF

import l1

FONTS = [
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf",
     "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
]


class TaskPDF(FPDF):
    """Оформлення сторінок: шрифт, верхній і нижній колонтитули."""

    def __init__(self):
        super().__init__()
        for regular, bold in FONTS:
            if Path(regular).exists():
                self.add_font("Main", "", regular)
                self.add_font("Main", "B", bold)
                return
        raise OSError("не знайдено шрифт з кирилицею")

    def header(self):
        self.set_font("Main", "B", 16)
        self.cell(0, 10, "TaskHub - план на тиждень", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Main", "", 10)
        created = f"Створено: {datetime.datetime.now():%d.%m.%Y %H:%M}"
        self.cell(0, 6, created, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Main", "", 9)
        self.cell(0, 10, f"Сторінка {self.page_no()} з {{nb}}", align="C")


class Printer:
    def to_frame(self, week):
        rows = [
            (name, number, task["text"], "Виконано" if task["done"] else "Не виконано")
            for day, name in l1.DAYS.items()
            for number, task in enumerate(week[day], 1)
        ]
        return pd.DataFrame(rows, columns=["День", "№", "Завдання", "Статус"])

    def save(self, week, path=None):
        frame = self.to_frame(week)
        if frame.empty:
            raise ValueError("немає завдань для друку")
        path = Path(path or l1.DATA_FILE.with_name("tasks.pdf"))
        total = len(frame)
        done = int(frame["Статус"].eq("Виконано").sum())
        summary = (f"Виконано {done} з {total} ({round(done / total * 100)}%), "
                   f"не виконано {total - done}")

        pdf = TaskPDF()
        pdf.add_page()
        pdf.set_font("Main", "", 11)
        with pdf.table(col_widths=(28, 10, 90, 32),
                       text_align=("LEFT", "CENTER", "LEFT", "CENTER")) as table:
            for values in [list(frame.columns), *frame.values.tolist()]:
                row = table.row()
                for value in values:
                    row.cell(str(value))
        pdf.ln(6)
        pdf.cell(0, 8, summary, new_x="LMARGIN", new_y="NEXT")

        if pdf.will_page_break(45):
            pdf.add_page()
        image = io.BytesIO()
        qrcode.make(f"TaskHub: {summary}").save(image)
        image.seek(0)
        pdf.image(image, w=40)
        pdf.output(str(path))
        return path
